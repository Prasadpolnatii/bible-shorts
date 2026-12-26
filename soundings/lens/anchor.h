#pragma once
#include "world.h"
// A weighted sounding line gives way to four wooden anchors with transverse stocks.
void tackle(Scene& s,float t){
 float p=smooth(M['J']-.5f,M['J']+.48f,t);
 if(p<1){
  s.obj=Tr(.14f*sinf(4*t),.4f-1.2f*sinf((t-M['I'])*2)-p*8,0)*Rz(.13f*sinf(3*t));
  s.rod({0,-.65f,0},{0,.55f,0},.28f,brass,.42f);
  s.rod({0,.55f,0},{0,16,0},.022f,rope);
  for(int i=0;i<15;i++)s.rod(up*(.57f+i*.5f),up*(.67f+i*.5f),.057f,brass);
 }
 for(int i=0;i<4;i++){
  float j=i-1.5f,k=t-M['J']-abs(j)*.41f-.15f*i;
  float y=6.5f-7*smooth(-1.25f, .83f,k)+.62f*j+.12f*sinf(t*3+i);
  s.obj=Tr(j*1.69f,y,-abs(j)*1.22f)*Rz(.14f*sinf(t*2+i))*Ry(.44f*cosf(t*1.6f+i));
  s.rod(-up,up*1.37f,.137f,timber);
  s.rod(up*1.22f,up*20,.027f,rope);
  for(int h=0;h<7;h++)s.rod(up*(1.04f+.05f*h),up*(1.08f+.05f*h),.12f,rope);
  s.rod({0,.85f,-.87f},{0,.85f,.87f},.118f,brass);
  for(float d:{-1.f,1.f}){
   s.rod({0,-.99f,0},{d*.78f,-.46f,0},.135f,timber);
   s.rod({d*.72f,-.52f,0},{d*.84f,-.16f,0},.126f,brass,.05f);
  }
 }
 s.obj={};
}
