#include <cstdio>
#include <vector>
#include <cstdlib>
#include "draco/compression/decode.h"
// usage: dec in.drc outprefix id:ncomp ...   (float attributes)
int main(int c,char**v){
  FILE*f=fopen(v[1],"rb");std::vector<char>b;int ch;while((ch=fgetc(f))!=EOF)b.push_back(ch);fclose(f);
  draco::DecoderBuffer db;db.Init(b.data(),b.size());draco::Decoder d;
  auto r=d.DecodeMeshFromBuffer(&db);if(!r.ok()){puts(r.status().error_msg());return 1;}
  auto m=std::move(r).value();
  std::string p=v[2];FILE*o=fopen((p+".idx").c_str(),"wb");
  for(draco::FaceIndex i(0);i<m->num_faces();++i){auto&fc=m->face(i);for(int k=0;k<3;k++){unsigned x=fc[k].value();fwrite(&x,4,1,o);}}
  fclose(o);
  for(int a=3;a<c;a++){int id,n;sscanf(v[a],"%d:%d",&id,&n);auto at=m->GetAttributeByUniqueId(id);
    FILE*q=fopen((p+"."+std::to_string(id)).c_str(),"wb");
    for(draco::PointIndex i(0);i<m->num_points();++i){float x[4];at->ConvertValue<float>(at->mapped_index(i),n,x);fwrite(x,4,n,q);}
    fclose(q);}
}
