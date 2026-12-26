#pragma once
#include "img.h"
#include <embree4/rtcore.h>
#include <fstream>
#include <sstream>
using std::abs;
using C=V3;
const C gold{1,.775,.36},ice{.55,.94,1},navy{.012,.046,.103},up{0,1,0};
float sq(float a){return a*a;}
float gauss(float a){return expf(-a*a);}
float line(float x,float width){return smooth(width,0,abs(x));}
float periodic(float x){return abs(fract(x+.5f)-.5f);}
float M[256],duration;
void clockIn(){
 std::ifstream f("src/score.json");std::stringstream s;s<<f.rdbuf();auto a=s.str();
 auto val=[&](string name){return atof(a.c_str()+a.find(':',a.find("\""+name+"\""))+1);};
 duration=val("duration");for(char k='A';k<='T';k++)M[int(k)]=val(string(1,k));
}
struct Face{unsigned a,b,c;};
enum Finish{WOOD,SAIL,METAL,CORD,WATER};
struct Paint{C base; Finish kind;};
struct Vertex{V3 p,n,local;};
struct Scene{
 vector<Vertex> v;vector<Face> f;vector<Paint> paint;
 Xf obj; RTCScene world=nullptr;
 ~Scene(){if(world)rtcReleaseScene(world);}
 template<class F>void patch(int w,int h,Paint m,F p){
  unsigned base=v.size();
  for(int i=0;i<=h;i++)for(int j=0;j<=w;j++){
   auto q=p(float(j)/w,float(i)/h);
   v.push_back({obj.pt(q),{},q});
  }
  auto tri=[&](unsigned a,unsigned b,unsigned c){
   V3 n=cross(v[b].p-v[a].p,v[c].p-v[a].p);
   for(auto i:{a,b,c})v[i].n+=n;
   f.push_back({a,b,c});paint.push_back(m);
  };
  for(int i=0;i<h;i++)for(int j=0;j<w;j++){
   unsigned a=base+i*(w+1)+j;tri(a,a+1,a+w+1);tri(a+1,a+w+2,a+w+1);
  }
  for(unsigned i=base;i<v.size();i++)v[i].n=norm(v[i].n);
 }
 void rod(V3 a,V3 b,float r,Paint m,float taper=1){
  V3 z=norm(b-a),x=norm(cross(z,abs(z.y)<.98?up:V3{1,0,0})),y=cross(z,x);
  patch(r>.06?16:6,3,m,[&](float u,float t){
   return mix(a,b,sat(3*t-1))+(x*cosf(TAU*u)+y*sinf(TAU*u))*(r*(t==1||t==0?.0001f:mix(1,taper,sat(3*t-1))));
  });
 }
 void bake(){
  static auto device=rtcNewDevice(nullptr);world=rtcNewScene(device);
  auto g=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,v.data(),0,sizeof(Vertex),v.size());
  rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,f.data(),0,sizeof(Face),f.size());
  rtcCommitGeometry(g);rtcAttachGeometry(world,g);rtcReleaseGeometry(g);rtcCommitScene(world);
 }
};
Paint timber{{.49,.32,.17},WOOD}, brass{gold,METAL},rope{{.55,.45,.29},CORD},oak{{.25,.16,.11},WOOD};
