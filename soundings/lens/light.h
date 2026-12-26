#pragma once
#include "world.h"
struct Lens:Scene{
 V3 eye,forward,right,vertical,sun;
 float t,dawn=0,storm=0,shine=0,focal=1;
 bool under=false;
 void point(V3 origin,V3 target,float roll){
  eye=origin;forward=norm(target-eye);right=Turn(forward,roll).vec(norm(cross(forward,up)));
  vertical=cross(right,forward);
 }
 C sky(V3 d,bool reflected=false)const{
  float alt=abs(d.y),a=len(d-sun);
  float cloud=fbm({3*d.x+t*.119f,d.y*5+.07f*t,4*d.z},reflected?2:6);
  C horizon=mix(C{.51,.72,.80},C{1,.84,.49},dawn);
  C top=mix(C{.025,.057,.13},C{.11,.46,.59},dawn);
  C c=mix(horizon,top,sat(alt*1.62f));
  float veil=smooth(-.42f,.34f,cloud-.2f*dawn);
  c*=1.14f-veil*.85f;
  c+=mix(ice,gold,dawn)*((.38f+shine*.62f)*gauss(a*3)+shine*(1.4f*gauss(a*22)+2*line(a,.036f)))*(1-.82f*veil);
  return c+ice*(storm*.32f*sq(sat(3*cloud+.4f)));
 }
 C waterSky(float x,float y)const{
  float h=1.23f+y;
  float beam=(.53f+.11f*sinf((x+.29f)/h*31+t)+.11f*sinf((x+.29f)/h*74-t));
  float w=fbm({x*5,y*2,t*.38f},4);
  return navy+C{.06,.59,.69}*(.25f+.75f*beam+.31f*w)*expf(-1.37f*(y+.45f))+ice*.5f*gauss((x+.26f)*3)*gauss((y+.76f)*6);
 }
 C ray(float x,float y)const{
  V3 d=norm(forward*focal+right*x-vertical*y);
  RTCRayHit hit{};auto &r=hit.ray;
  r.org_x=eye.x;r.org_y=eye.y;r.org_z=eye.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;
  r.tfar=1000;r.tnear=.01f;r.mask=-1;hit.hit.geomID=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(world,&hit);
  if(hit.hit.geomID==RTC_INVALID_GEOMETRY_ID)return under?waterSky(x,y):sky(d);
  auto id=hit.hit.primID;auto [a,b,c]=f[id];auto [base,kind]=paint[id];
  float u=hit.hit.u,w=hit.hit.v;
  auto interp=[&](V3 Vertex::*m){return v[a].*m*(1-u-w)+v[b].*m*u+v[c].*m*w;};
  V3 n=norm(interp(&Vertex::n)),q=interp(&Vertex::local),p=eye+d*r.tfar;
  if(dot(n,d)>0)n=-n;
  if(kind==WATER){
   V3 z=p*1.6f+V3{t,0,t*.85f};
   float noise=fbm(z,4);
   n=norm(n+V3{noise*.48f,0,.41f*fbm(z+up*3,3)});
   V3 rd=d-n*(2*dot(n,d));
   float fresnel=powf(sat(1+dot(d,n)),4);
   C col=mix(C{.018,.14,.19},C{.025,.31,.33},dawn)*(.48f+.52f*n.y+.34f*p.y);
   col+=sky(rd,true)*(.24f+.71f*fresnel);
   float foam=smooth(.89f,1.41f,p.y+noise*.71f+.53f*gauss(p.x/6)*gauss(p.z/3));
   col=mix(col,ice*(.73f+.37f*noise),foam);
   col+=mix(ice,gold,dawn)*gauss(len(rd-sun)*9)*1.35f;
   return mix(col,C{.41,.59,.65},smooth(32,170,r.tfar)*.75f);
  }
  float edge=powf(1+dot(n,d),3);
  float light=dot(n,sun),front=sat(dot(n,norm(up+right*.62f-d*.83f)));
  C col=base*(C{.32,.46,.57}*(.52f+.46f*front)+mix(ice,gold,dawn)*(.74f*sat(light)+.18f*shine));
  if(kind==SAIL){
   float weave=.78f+.14f*fbm(q*4,4)+.095f*sinf(q.z*19+q.y);
   col=base*(.24f+.3f*front+(.22f+.7f*shine)*abs(light))*weave;
   col+=gold*shine*.42f*gauss(len(d-sun)*3);
  }
  if(kind==WOOD)col*=.83f+.31f*fbm(q*V3{1,26,16},3);
  if(kind==METAL)col=gold*(.26f+front*.63f+.36f*light+gauss((front-.85f)*13)*.73f+edge);
  col+=mix(ice,gold,dawn)*edge*.39f;
  if(under)return mix(col,waterSky(x,y),.55f*smooth(4,15,r.tfar));
  return mix(col,sky(d,true),.19f*smooth(8,37,r.tfar));
 }
};
