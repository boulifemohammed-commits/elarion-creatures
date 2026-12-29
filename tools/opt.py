import json,struct,glob,subprocess,io,sys,tempfile,os
import numpy as np
from PIL import Image
T=os.path.abspath('.')
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0]
    return json.loads(b[20:20+n]),b[28+n:]
def view(j,bin_,i):
    v=j['bufferViews'][i];o=v.get('byteOffset',0);return bin_[o:o+v['byteLength']]
def acc(j,bin_,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t=CT[a['componentType']];n=NC[a['type']]
    o=v.get('byteOffset',0)+a.get('byteOffset',0);sz=t().itemsize*n;st=v.get('byteStride',sz)
    raw=np.frombuffer(bin_,np.uint8,(a['count']-1)*st+sz,o)
    return np.stack([raw[k*st:k*st+sz] for k in range(a['count'])]).view(t).reshape(a['count'],n) if st!=sz else raw.view(t).reshape(a['count'],n)
def process(path,target=20000):
    j,bin_=load(path);data={};views=[];out=bytearray()
    def addview(b,tgt=None):
        while len(out)%4: out.append(0)
        v={'buffer':0,'byteOffset':len(out),'byteLength':len(b)}
        if tgt:v['target']=tgt
        out.extend(b);views.append(v);return len(views)-1
    before=after=0
    total=sum(j['accessors'][pr['indices']]['count']//3 for m in j['meshes'] for pr in m['primitives'])
    for m in j['meshes']:
        for pr in m['primitives']:
            at=pr['attributes'];ext=pr.get('extensions',{}).pop('KHR_draco_mesh_compression',None)
            with tempfile.TemporaryDirectory() as d:
                if ext:
                    open(d+'/a.drc','wb').write(view(j,bin_,ext['bufferView']))
                    spec=[f"{uid}:{NC[j['accessors'][at[k]]['type']]}" for k,uid in ext['attributes'].items()]
                    subprocess.run([T+'/dec',d+'/a.drc',d+'/x',*spec],check=True)
                    idx=np.fromfile(d+'/x.idx',np.uint32)
                    arr={}
                    for k,uid in ext['attributes'].items():
                        a=j['accessors'][at[k]];assert a['componentType']==5126,(k,a['componentType'])
                        arr[k]=np.fromfile(d+f'/x.{uid}',np.float32).reshape(-1,NC[a['type']])
                else:
                    idx=acc(j,bin_,pr['indices']).astype(np.uint32).ravel();arr={k:acc(j,bin_,i).copy() for k,i in at.items()}
                arr['POSITION'].astype(np.float32).tofile(d+'/p');idx.tofile(d+'/i')
                subprocess.run([T+'/simp',d+'/p',d+'/i',d+'/o',str(max(600,target*(len(idx)//3)//total))],check=True)
                new=np.fromfile(d+'/o',np.uint32)
            before+=len(idx)//3;after+=len(new)//3
            used,new=np.unique(new,return_inverse=True);new=new.astype(np.uint32)
            for k,i in at.items():
                a=j['accessors'][i];x=arr[k][used]
                a.update(bufferView=addview(x.tobytes(),34962),count=len(x));a.pop('byteOffset',None)
                if k=='POSITION':a['min']=x.min(0).tolist();a['max']=x.max(0).tolist()
                else:a.pop('min',None);a.pop('max',None)
                data[i]=True
            if 'indices' not in pr: raise SystemExit('no indices')
            a=j['accessors'][pr['indices']];a.update(bufferView=addview(new.tobytes(),34963),count=len(new),componentType=5125);a.pop('byteOffset',None);a.pop('min',None);a.pop('max',None);data[pr['indices']]=True
    for i,a in enumerate(j['accessors']):
        if i in data: continue
        x=np.ascontiguousarray(acc(j,bin_,i));a['bufferView']=addview(x.tobytes());a.pop('byteOffset',None)
    for im in j.get('images',[]):
        raw=view(j,bin_,im['bufferView']);p=Image.open(io.BytesIO(raw));fmt=p.format
        if max(p.size)>1024:
            p.thumbnail((1024,1024),Image.LANCZOS);o=io.BytesIO();p.save(o,fmt,**({'quality':92} if fmt!='PNG' else {}));raw=o.getvalue()
        im['bufferView']=addview(raw)
    for k in ('extensionsUsed','extensionsRequired'):
        if k in j:
            j[k]=[e for e in j[k] if e!='KHR_draco_mesh_compression']
            if not j[k]:del j[k]
    j['bufferViews']=views;j['buffers']=[{'byteLength':len(out)}]
    js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);out+=b'\0'*(-len(out)%4)
    size=os.path.getsize(path)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(out))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(out),0x004E4942)+out)
    print(os.path.basename(path),f'{before}->{after} tri, {size/1e6:.1f}->{os.path.getsize(path)/1e6:.1f} MB')
for p in sys.argv[1:]: process(p)
