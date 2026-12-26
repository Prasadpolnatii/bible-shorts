#pragma once
#include "light.h"
#include "chart.h"
#include "ship.h"
#include "anchor.h"
enum Set {DIAL,MAP,SEA,DEEP,DAWN,WRECK,ISLE,LOOP};
struct Shot:Lens{
 int set;
 void make(int k,float time,bool full){
  set=k;t=time;
  if(set==DIAL||set==MAP||set>=ISLE)return;
  if(set==DEEP){
   under=true;tackle(*this,t);
   float a=smooth(M['I'],M['J']+1.2f,t);
   point({1.2f*sinf(t),.3f,3.4f+3.7f*a},{0,-.08f,0},.07f*cosf(t));
   sun=norm(V3{-.5,1,.16f});
  }else{
   float p=smooth(M['G']-.4f,M['I']+.3f,t);
   float l=smooth(M['K']-.3f,M['O'],t);
   float b=smooth(M['O']-.35f,M['P']+.36f,t);
   float e=smooth(M['P']-.38f,M['Q']+.22f,t);
   dawn=smooth(M['L'],M['O']+.42f,t);
   storm=gauss((t-M['H']-.28f)*7)+gauss((t-M['H']-.69f)*14);
   shine=smooth(M['L'],M['M']+.57f,t);
   if(set==SEA){
    float ang=mix(-.17f,1.06f,p);
    point({sinf(ang)*(23-10*p),8-5.6f*p,cosf(ang)*(23-10*p)},{0,4.05f,0},-.1f*cosf(1.48f*t));
   }else if(set==DAWN){
    float a=mix(-1.22f,.26f,l);
    point({(13+10*l)*sinf(a),3.4f+1.7f*sinf(l*PI),cosf(a)*(13+10*l)},{0,4.8f+l,0},.06f*sinf(1.31f*t));
   }else{
    point({-11+6*b+2*e,5+2*b+3*e,11+1.8f*e},{-1-b*2,4-4*b,11*e},.13f*b-.05f);
   }
   sun=norm(forward+up*(.55f-.22f*dawn)+right*(.25f-.54f*l));
   ocean(*this,t,full);vessel(*this,t,b);
   if(set==WRECK)flotsam(*this,t,b);
  }
  bake();
 }
 C draw(float x,float y)const{
  if(set==DIAL||set==LOOP)return dial(x,y,set==LOOP?t-duration:t);
  if(set==MAP||set==ISLE)return bathy(x,y,t,set==ISLE);
  C col=ray(x,y);
  if(under){
   for(int i=0;i<3;i++){
    float z=21+i*8,u=(x+.017f*t)*z,v=(y+.14f*t*(1+i*.52f))*z;
    V3 h=hv(floorf(u)+1000,floorf(v)+1000);
    float r=sqrtf(sq(fract(u)-.18f-.64f*h.x)+sq(fract(v)-.18f-.64f*h.y));
    col+=ice*((.39f*line(r-.092f,.035f)+.38f*gauss(r*11))*smooth(.82f,1,h.z));
   }
  }else{
   float rain=1-smooth(M['K'],M['M'],t);
   for(int i=0;i<2&&rain>0;i++){
    float u=(x+y*.36f)*(124+71*i),v=y*14-t*(18+7*i);
    float noise=hf(floorf(u)+999,floorf(v)+9999);
    col+=ice*(.21f*rain*line(fract(u)-.5f,.13f)*line(fract(v)-.5f,.46f)*smooth(.8f,1,noise));
   }
   float beam=sq(sinf((x-.15f)*23/(1.3f+y)+t*.34f));
   col+=gold*(shine*(.035f+.108f*beam)*gauss(y+.24f));
  }
  return col;
 }
};
