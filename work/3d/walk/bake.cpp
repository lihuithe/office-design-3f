// 仅离线构建使用。以原图的米制 XYZ、展平的盒面和原灯位生成漫反射光照图。
// macOS 用 Accelerate 以外的标准 C++17 编译即可。玻璃、灯具和门扇不投遮挡。
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <algorithm>
#include <array>
#include <cstdio>
using namespace std;
struct V {
 float x,y,z;
 float operator[](int k) const {return k==0?x:k==1?y:z;}
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(float f)const{return {x*f,y*f,z*f};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V unit()const{return *this*(1/sqrtf(dot(*this)+1e-10f));}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
V low(V a,V b){return {min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}
V high(V a,V b){return {max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
struct Box{ V a,b; int end; };
vector<Box> walls,bvh;
void build(int p,int q){
 int i=bvh.size();Box b=walls[p];
 for(int j=p+1;j<q;j++){b.a=low(b.a,walls[j].a);b.b=high(b.b,walls[j].b);}
 b.end=0;bvh.push_back(b);
 if(q-p<=1)return;
 V s=b.b-b.a; int k=s.x>s.y?0:1;if(s.z>s[k])k=2;
 int m=(p+q)/2;
 nth_element(walls.begin()+p,walls.begin()+m,walls.begin()+q,[=](Box a,Box b){return a.a[k]+a.b[k]<b.a[k]+b.b[k];});
 build(p,m);build(m,q);bvh[i].end=bvh.size();
}
bool hit(V p,V r,float t){
 V inv={1.f/(r.x+1e-9f),1.f/(r.y+1e-9f),1.f/(r.z+1e-9f)};
 for(int j=0;j<bvh.size();){
  const auto &b=bvh[j];
  V x=(b.a-p)*inv,y=(b.b-p)*inv,a=low(x,y),c=high(x,y);
  if(min(min(c.x,c.y),min(t,c.z))>=max(max(a.x,a.y),max(.001f,a.z))){
   if(!b.end)return true;
   ++j;
  } else j=b.end?b.end:j+1;
 }
 return false;
}
struct Lamp {V p,u,v,aim,rgb;};
vector<Lamp> lamps;
vector<int> local[16][24];
struct Face {int x,y,w,h; V p,u,v,n;};
vector<Face> faces;
int width,height;
vector<unsigned char> atlas;
atomic<int> nextRow{0};
struct Strip{int face,j;};
vector<Strip> strips;
float rand01(unsigned &s){s=s*1664525u+1013904223u;return (s>>8)*(1.f/16777216.f);}
V indirect[32];
V shade(const Face& f,V p,unsigned seed){
 V n=f.n;
 p=p+n*.006f;
 V u=n.cross(fabs(n.z)>.7f?V{1,0,0}:V{0,0,1}),v=n.cross(u);
 float ao=0;
 for(int i=0;i<16;i++){
  V h=indirect[2*i+(rand01(seed)>.5f)];
  V ray=u*h.x+v*h.y+n*h.z;
  ao+=hit(p,ray,.08f+1.52f*powf(rand01(seed),2))?0.f:.0625f;
 }
 V ambient={.63f,.615f,.59f};
 ambient=ambient*((.19f+ao*.81f)*(.93f+.20f*n.z+.055f*n.x-.05f*n.y));
 V direct={0,0,0};
 for(int id:local[clamp(int(p.x/4),0,15)][clamp(int(p.y/4),0,23)]){
  const auto &l=lamps[id]; V delta=l.p-p;
  float dist=delta.dot(delta);
  if(dist>85.f||delta.dot(n)<-2.6f)continue;
  int samples=dist>38?1:dist>15?3:6;
  float lum=0;
  for(int s=0;s<samples;s++){
   V ray=delta+l.u*((s+rand01(seed))/samples-.5f)+l.v*(rand01(seed)-.5f);
   float d2=ray.dot(ray),norm=ray.dot(n),aim=-ray.dot(l.aim);
   if(norm<0||aim<0)continue;
   float fall=norm*aim/((d2+.55f)*(d2+.45f));
   if(fall>.0008f&&!hit(p,ray,.98f))lum+=fall;
  }
  direct=direct+l.rgb*(lum/samples);
 }
 V total=ambient+direct*(.60f+.40f*ao);
 return {sqrtf(total.x),sqrtf(total.y),sqrtf(total.z)};
}
void run(){
 for(;;){
  int i=nextRow++;
  if(i>=strips.size())return;
  auto [k,j]=strips[i];const auto &f=faces[k];
  for(int x=0;x<f.w;x++){
   V p=f.p+f.u*((x+.5f)/f.w-.5f)+f.v*((j+.5f)/f.h-.5f);
   int pos=(f.y+j)*width+f.x+x;
   V c=shade(f,p,pos*2654435761u);
   for(int d=0;d<3;d++)atlas[3*pos+d]=(unsigned char)min(255.f,126*c[d]);
  }
 }
}
V readV(){V a;scanf("%f%f%f",&a.x,&a.y,&a.z);return a;}
int main(){
 int count;scanf("%d%d%d",&width,&height,&count);
 atlas.resize(width*height*3);
 while(count--)walls.push_back({readV(),readV(),0});
 build(0,walls.size());
 scanf("%d",&count);
 while(count--){
  Lamp a={readV(),readV(),readV(),readV(),readV()};
  for(int x=0;x<16;x++)for(int y=0;y<24;y++)
   if(fabs(4*x+2-a.p.x)<11.5&&fabs(4*y+2-a.p.y)<11.5)local[x][y].push_back(lamps.size());
  lamps.push_back(a);
 }
 for(int i=0;i<32;i++){
  float a=i*2.39996f,r=sqrtf((i+.5f)/32);
  indirect[i]={r*cosf(a),r*sinf(a),sqrtf(1-r*r)};
 }
 scanf("%d",&count);
 while(count--){
  Face f;scanf("%d%d%d%d",&f.x,&f.y,&f.w,&f.h);
  f.p=readV();f.u=readV();f.v=readV();f.n=readV();
  for(int i=0;i<f.h;i++)strips.push_back({int(faces.size()),i});
  faces.push_back(f);
 }
 vector<thread> pool;
 for(int i=0;i<min(thread::hardware_concurrency(),8u);i++)pool.emplace_back(run);
 for(auto &t:pool)t.join();
 // 各面独立轻微去噪，外扩一像素以免双线性采样串色。
 vector<unsigned char> out=atlas;
 for(auto &f:faces)for(int y=-1;y<=f.h;y++)for(int x=-1;x<=f.w;x++){
  int ix=clamp(x,0,f.w-1),iy=clamp(y,0,f.h-1);
  for(int d=0;d<3;d++){
   int sum=0;
   for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)
    sum+=atlas[3*((f.y+clamp(iy+j,0,f.h-1))*width+f.x+clamp(ix+i,0,f.w-1))+d]*(i?1:2)*(j?1:2);
   out[3*((f.y+y)*width+f.x+x)+d]=sum/16;
  }
 }
 fwrite(out.data(),1,out.size(),stdout);
}
