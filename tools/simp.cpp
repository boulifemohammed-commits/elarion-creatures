// QEM half-edge collapse; keeps original vertices (UV/joints untouched), preserves seams.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <map>
#include <array>
#include <queue>
#include <algorithm>
using namespace std;
struct V3{double x,y,z;V3 operator-(V3 o)const{return{x-o.x,y-o.y,z-o.z};}};
static V3 cr(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static double dt(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
struct Q{double m[10]={0};void add(V3 n,double d,double w){double p[4]={n.x,n.y,n.z,d};int k=0;for(int i=0;i<4;i++)for(int j=i;j<4;j++)m[k++]+=w*p[i]*p[j];}
 double eval(V3 v)const{double p[4]={v.x,v.y,v.z,1},s=0;int k=0;for(int i=0;i<4;i++)for(int j=i;j<4;j++)s+=(i==j?1:2)*m[k++]*p[i]*p[j];return s;}};
int main(int c,char**v){ // pos.f32 idx.u32 out.u32 target
  auto rd=[](const char*p){FILE*f=fopen(p,"rb");fseek(f,0,SEEK_END);long n=ftell(f);rewind(f);vector<char>b(n);fread(b.data(),1,n,f);fclose(f);return b;};
  auto pb=rd(v[1]),ib=rd(v[2]);float*P=(float*)pb.data();unsigned*I=(unsigned*)ib.data();
  int na=pb.size()/12,nf=ib.size()/12,target=atoi(v[4]);
  map<array<float,3>,int>w;vector<int>pid(na);vector<V3>X;
  for(int i=0;i<na;i++){array<float,3>k={P[3*i],P[3*i+1],P[3*i+2]};auto r=w.emplace(k,(int)X.size());if(r.second)X.push_back({k[0],k[1],k[2]});pid[i]=r.first->second;}
  int n=X.size();vector<array<int,3>>F(nf);vector<char>dead(nf,0);vector<vector<int>>VF(n);vector<Q>q(n);map<pair<int,int>,int>ec;int live=0;
  for(int f=0;f<nf;f++){F[f]={(int)I[3*f],(int)I[3*f+1],(int)I[3*f+2]};int a=pid[F[f][0]],b=pid[F[f][1]],d=pid[F[f][2]];
    if(a==b||b==d||a==d){dead[f]=1;continue;}live++;
    V3 nn=cr(X[b]-X[a],X[d]-X[a]);double l=sqrt(dt(nn,nn));if(l>0){V3 u={nn.x/l,nn.y/l,nn.z/l};for(int x:{a,b,d})q[x].add(u,-dt(u,X[a]),l);}
    for(int x:{a,b,d})VF[x].push_back(f);
    for(auto e:{make_pair(a,b),make_pair(b,d),make_pair(d,a)}){if(e.first>e.second)swap(e.first,e.second);ec[e]++;}}
  // open borders and UV seams get extra constraint planes
  map<pair<int,int>,pair<int,int>>seam;
  for(int f=0;f<nf;f++){if(dead[f])continue;for(int k=0;k<3;k++){int s=F[f][k],t=F[f][(k+1)%3],o=F[f][(k+2)%3];int a=pid[s],b=pid[t];
      if(a>b){swap(a,b);swap(s,t);}auto r=seam.emplace(make_pair(a,b),make_pair(s,t));
      bool hard=ec[{a,b}]==1||(!r.second&&r.first->second!=make_pair(s,t));
      if(hard){V3 e=X[b]-X[a],fn=cr(e,X[pid[o]]-X[a]),pn=cr(e,fn);double l=sqrt(dt(pn,pn));if(l>0){V3 u={pn.x/l,pn.y/l,pn.z/l};double wt=dt(e,e)*4;q[a].add(u,-dt(u,X[a]),wt);q[b].add(u,-dt(u,X[a]),wt);}}}}
  struct E{double c;int u,v,su,sv;bool operator<(const E&o)const{return c>o.c;}};
  priority_queue<E>h;vector<int>st(n,0);
  auto push=[&](int u,int t){Q s=q[u];for(int i=0;i<10;i++)s.m[i]+=q[t].m[i];V3 d=X[t]-X[u];h.push({s.eval(X[t])+1e-9*dt(d,d),u,t,st[u],st[t]});};
  for(auto&e:ec){push(e.first.first,e.first.second);push(e.first.second,e.first.first);}
  while(live>target&&!h.empty()){E e=h.top();h.pop();int u=e.u,t=e.v;if(st[u]!=e.su||st[t]!=e.sv||st[u]<0||st[t]<0)continue;
    map<int,int>am;int shared=0;bool ok=true;
    for(int f:VF[u]){if(dead[f])continue;int au=-1,av=-1;for(int k=0;k<3;k++){if(pid[F[f][k]]==u)au=F[f][k];if(pid[F[f][k]]==t)av=F[f][k];}
      if(au>=0&&av>=0){shared++;auto r=am.emplace(au,av);if(!r.second&&r.first->second!=av)ok=false;}}
    if(!ok||!shared||shared>2)continue;
    for(int f:VF[u]){if(dead[f])continue;int ku=-1;bool hv=false;for(int k=0;k<3;k++){if(pid[F[f][k]]==u)ku=k;if(pid[F[f][k]]==t)hv=true;}
      if(hv)continue;if(!am.count(F[f][ku])){ok=false;break;}
      V3 a=X[pid[F[f][(ku+1)%3]]],b=X[pid[F[f][(ku+2)%3]]];V3 n0=cr(a-X[u],b-X[u]),n1=cr(a-X[t],b-X[t]);
      if(dt(n0,n1)<0.2*sqrt(dt(n0,n0)*dt(n1,n1))){ok=false;break;}}
    if(!ok)continue;
    for(int f:VF[u]){if(dead[f])continue;bool hv=false;for(int k=0;k<3;k++)if(pid[F[f][k]]==t)hv=true;
      if(hv){dead[f]=1;live--;continue;}for(int k=0;k<3;k++)if(pid[F[f][k]]==u)F[f][k]=am[F[f][k]];VF[t].push_back(f);}
    for(int i=0;i<10;i++)q[t].m[i]+=q[u].m[i];st[u]=-1;st[t]++;VF[u].clear();
    vector<int>nb;vector<int>keep;for(int f:VF[t])if(!dead[f]){keep.push_back(f);for(int k=0;k<3;k++)if(pid[F[f][k]]!=t)nb.push_back(pid[F[f][k]]);}
    VF[t]=keep;sort(nb.begin(),nb.end());nb.erase(unique(nb.begin(),nb.end()),nb.end());for(int x:nb){push(x,t);push(t,x);}}
  FILE*o=fopen(v[3],"wb");for(int f=0;f<nf;f++)if(!dead[f])fwrite(F[f].data(),4,3,o);fclose(o);
  printf("%d->%d\n",nf,live);
}
