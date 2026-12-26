#pragma once
#include "world.h"
Tex chart;
float pulse(float d){return .027f/(.027f+abs(d))*expf(-abs(d)*7);}
C dial(float x,float y,float t){
 float p=smooth(M['C']-.6f,M['C']+.6f,t),zoom=smooth(M['D']-.4f,M['E']+.7f,t);
 float size=.425f+.012f*sinf(1.4f*t)+zoom*.74f;
 x/=size;y=(y-.025f)/size; y+=x*.065f*sinf(1.9f*t);
 float a=atan2f(x,-y),r=sqrtf(x*x+y*y);
 float shine=sq(sinf(2.7f*a+.3f*t))*.28f+gauss(sinf(a+.68f+.28f*sinf(t))*5)+.17f;
 C metal=gold*(shine*(.67f+.12f*sinf(680*r))+.11f);
 if(r>1){
  C back=navy*(.55f+gauss((r-1.17f)*3)*1.2f);
  if(r>1.17f)return back+ice*(.026f*line(periodic(8*r-t),.05f));
  if(r>1.13f)return metal*(.5f+.22f*cosf(a*180));
  if(r>1.047f)return mix(navy*1.6f,metal,.17f+.8f*line(periodic(40*a/TAU),.043f));
  return metal;
 }
 C c=navy*(1.15f+.55f*(1-r))+ice*(.08f*line(periodic(x*5),.013f)+.07f*line(periodic(y*5),.013f));
 float s=x+.32f*t;
 float bed=.43f-.35f*smooth(.32f*M['C']-.34f,.32f*M['C']+.14f,s)+.048f*sinf(s*8)+.02f*cosf(s*15)+.045f*fbm({s*8,3,0},5);
 float h=y-bed;
 if(h>0)c+=mix(C{.015,.12,.16},gold,.5f*expf(-8*h))*(.75f+.32f*sinf(130*h+3*sinf(43*x+t*13))+.22f*sinf(360*s));
 c+=gold*(pulse(h)*1.2f+.35f*gauss(h*12));
 float q=fract(.76f*t)*1.65f;
 float dist=sqrtf(x*x+sq(y+.59f));
 if(y<bed&&y>-.59f&&abs(x)<(y+.59f)*.76f)c+=ice*(.11f+.65f*pulse(dist-q)+.18f*pulse(dist-q+.106f));
 c+=ice*(.5f*pulse(dist)+.58f*line(periodic(a*100/TAU),.085f)*smooth(.92f,.95f,r)+.5f*line(r-.91f,.004f));
 float turn=mix(1.78f,.98f,p)+.012f*sinf(10*t);
 c+=gold*(smooth(.83f,.91f,r)*gauss((a-turn)*18)*2+.14f*line(r-.88f,.008f));
 return c+ice*(.055f*gauss((x+.38f+.32f*y)*5)+.012f*sinf(320*y));
}
C bathy(float x,float y,float t,bool end){
 float u=end?smooth(M['Q']-.2f,M['S']+.35f,t):smooth(M['E']-.2f,M['G']+.1f,t);
 float p=end?1:smooth(M['F']-.33f,M['G']+.4f,t);
 float scale=end?9.65f*expf(-2.11f*(1-sq(1-u))):mix(5.7f,9.9f,u);
 float angle=end?1.11f*(1-u):1.12f+.18f*(1-u);
 float cs=cosf(angle),sn=sinf(angle),w=scale/(1-.125f*y);
 float cx=end?mix(.52f,1,1-powf(1-u,6)):.55f*u;
 float lon=mix(24.8f,14.43f,cx)+(x*cs-y*sn)*w/.813f;
 float lat=mix(34.95f,35.9f,cx)-(x*sn+y*cs)*w;
 float m[3];chart.read((lon-8)/24,(44-lat)/17.33333f,0,0,m);
 float east=(lon-24.8f)*.813f,north=lat-34.95f;
 float along=east/(-10.37f*.813f),crossTrack=north-.95f*along+1.06f*sinf(PI*along);
 float d=sqrtf(sq(east+8.4308f*p)+sq(north-.95f*p+1.06f*sinf(PI*p)))/scale;
 float wave=fract(t*.71f)*.64f;
 float grid=line(periodic(lon*2),.014f)+line(periodic(lat*2),.014f);
 float scan=.5f+.5f*sinf(lat*120+lon*31+10*m[1]);
 C c=mix(navy*.83f+C{.038,.37,.49}*(m[1]*(.8f+scan)),C{.16,.39,.41}+C{.81,.63,.32}*(sq(m[1])*1.23f),m[0]);
 c+=ice*(grid*.058f+m[2]*.67f+.48f*pulse((wave-d)*4)+.17f*line(periodic(10*d),.018f));
 if(along>0&&along<p)c+=gold*(.25f*gauss(crossTrack/scale*82)+1.1f*line(crossTrack/scale,.005f)*smooth(.49f,.32f,periodic(along*39)));
 c+=gold*(1.8f*pulse(d*3)+line(d-.026f,.004f)+.48f*gauss(22*d));
 // 276 points of light spiral into safe water around Malta.
 if(end){
  float r=d*scale,theta=atan2f(east+8.4308f,north-.95f);
  float ring=clampf(roundf((r-.26f)/.068f),0,5);
  float k=periodic(theta*46/TAU+.29f*ring+.13f*t);
  float l=sqrtf(sq(r-.26f-.068f*ring)+sq(k*.055f));
  c+=gold*(1.53f*gauss(128*l)+.38f*gauss(51*l))*smooth(.08f,.62f,u);
 }
 float fade=smooth(26.7f,28,lat)*smooth(44,43,lat)*smooth(8,9,lon)*smooth(32,31,lon);
 return mix(navy,c,fade);
}
