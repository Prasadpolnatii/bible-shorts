// Bow at +x, square yard across z. Planks separate at the stern in the surf.
#pragma once
#include "world.h"
float swell(float x,float z,float t){
 return .58f*sinf(.49f*x+.37f*z+t*1.67f)+.38f*sinf(.34f*x-.65f*z+t*1.45f)+.23f*sinf(1.13f*x+.74f*z+t*2.4f);
}
void ocean(Scene& s,float t,int detail){
 int n=detail?380:120;
 s.patch(n,n,{ice,WATER},[&](float u,float v){
  auto scale=[](float a){a=a*2-1;return 18*a+195*a*a*a*a*a;};
  float x=scale(u),z=scale(v),y=swell(x,z,t);
  return V3{x,y+.22f*y*y+.09f*sinf(2.8f*x+z*1.7f+3*t),z};
 });
}
void vessel(Scene& s,float t,float wreck){
 Xf boat=Tr(0,swell(0,0,t)*.8f-.45f*wreck,0)*Rz(.09f*sinf(1.67f*t)+wreck*.18f)*Rx(.15f*sinf(1.4f*t)+wreck*.43f);
 s.obj=boat;
 auto hull=[](float u,float y,int side){
  float r=u*2-1;
  return V3{r*(5.7f+y*1.9f),-1.36f+3.02f*y+sq(sq(r))*(1.3f-.43f*r),side*(.03f+1.98f*sqrtf(y)*(1-sq(r)*(.78f+.21f*sq(r))))};
 };
 for(int side:{-1,1}){
  for(int j=0;j<15;j++){
   float gap=hf(j,1)*.12f+.21f;
   for(int k=0;k<2;k++){
    s.obj=boat;
    if(!k)s.obj=boat*Tr(-wreck*hf(j)*3,-wreck*hf(j,2)*1.5f,side*wreck*hf(j,4)*2)*Ry(side*wreck*.18f);
    s.patch(k?72:36,2,{timber.base*(.73f+.38f*hf(j)),WOOD},[&](float u,float v){return hull(k?mix(gap,1,u):u*gap,(j+v*.99f)/15,side);});
   }
  }
  s.obj=boat;
  for(int j=0;j<4;j++){
   float y=.60f+.13f*j;
   for(int i=0;i<52;i++){
    if(i<14&&wreck*15>i)continue;
    s.rod(hull(i/52.f,y,side),hull((i+1)/52.f,y,side),j==2?.042f:.075f,j==2?brass:oak);
   }
  }
  for(int i=0;i<22;i++){
   float u=.04f+i*.043f;
   s.rod(hull(u,.965f,side),hull(u,1,side)+up*.33f,.04f,oak);
   if(i)s.rod(hull(u-.043f,1,side)+up*.33f,hull(u,1,side)+up*.33f,.043f,brass);
  }
  for(int i=-4;i<=4;i++)s.rod(hull(.46f+.042f*i,1,side),{-.3f,10.3f,0},.019f,rope);
  for(float x:{-6.f,6.f})s.rod({x,2.55f,side*.8f},{-.3f,10.3f,0},.022f,rope);
 }
 s.patch(60,2,oak,[&](float u,float v){return mix(hull(u,.94f,1),hull(u,.94f,-1),v);});
 s.rod({-.3f,1,0},{-.3f,10.6f,0},.18f,timber,.5f);
 s.rod({-.3f,10.5f,0},{-.3f,10.85f,0},.12f,brass);
 s.rod({-7.45f,3.27f,0},{-7.92f,4.6f,0},.15f,timber);
 s.rod({-7.92f,4.6f,0},{-7.37f,5,0},.155f,brass,.34f);
 for(int j=0;j<2;j++){
  float w=j?2.18f:5.25f,h=j?3.1f:5.9f;
  s.obj=boat*Tr(j?5.63f:0,j?6:9.65f,0)*Ry(-.21f);
  if(j)s.rod({-1.5f,-4.6f,0},{0,.15f,0},.1f,timber);
  s.rod({0,0,-w-.38f},{0,0,w+.38f},.1f,timber);
  auto silk=[&](float u,float v){
   float r=u*2-1;
   float fold=.072f*sinf(61*u+v+2*t)+.035f*sinf(103*u-t+v*4);
   return V3{.07f+h*.28f*sinf(PI*v)*(.94f-.27f*r*r)+fold+.34f*v,-h*v+.51f*v*(1-r*r)+.1f*sinf(t*4+r*5)*v,r*w*(1-.1f*v)};
  };
  s.patch(148,38,{{1,.906,.70},SAIL},silk);
  for(int i=0;i<=10;i++)
   for(int k=0;k<16;k++)s.rod(silk(i*.1f,k/16.f)+V3{.025f,0,0},silk(i*.1f,(k+1)/16.f)+V3{.025f,0,0},.013f,rope);
  for(float u:{0.f,1.f})s.rod(silk(u,1),{j?-2.f:-4.f,1.95f-(j?6:9.65f),u*3-1.5f},.023f,rope);
 }
 s.obj={};
}
void flotsam(Scene& s,float t,float p){
 for(int i=0;i<38;i++){
  float x=(hf(i,5)-.5f)*18-3,z=(hf(i,9)*11+3)*p;
  s.obj=Tr(x-.4f*p,swell(x,z,t)+.19f-3*(1-smooth(0,.25f+hf(i,6)*.43f,p)),z)*Ry(hf(i)*6+.17f*t)*Rz(.2f*sinf(t*2+i))*Rx(.2f*cosf(t*2+i));
  float length=1+hf(i,8)*2.4f;
  s.patch(2,8,i%4?timber:oak,[&](float u,float v){
   int a=int(v*8)%8;
   return V3{u*length-1+(u==0?.16f*hf(a,i):0),.084f*(a<4?-1:1),.24f*(a>=2&&a<6?1:-1)};
  });
 }
 s.obj={};
}
