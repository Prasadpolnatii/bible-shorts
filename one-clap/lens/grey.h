#pragma once
#include "fort_detail.h"
#include "jewel.h"
#include "beasts.h"
#include "city.h"

// Review material on the existing Embree meshes. A single key and a soft
// hemispherical fill keep the blocking readable without indirect samples.
struct Grey : FortDetail {
  V3 key, eye;
  float power, fill, sky, clockTime;
  #include "colour.h"
  void build() override {
    if(colour){colourPass();return;}
    w.sky=[this](V3 d,bool){return v3(sky*(1-.76f*sat(d.y))+.7f*sky*powf(sat(dot(d,key)),20));};
    w.paint=[this](const World& world,const Hit& h,float px,Skin& s) {
      float a=.34f, spec=0;
      switch(h.mat){
        case M_BLACK: case M_STRAND: a=.026f; break;
        case M_DARKSTONE: case M_WOOD: case M_BARK: case M_BRONZE:a=.12f;break;
        case M_CAMEL:case M_LEAF:case M_VELVET:a=.09f; break;
        case M_HAND:case M_SKIN:case M_FACE:a=.52f;break;
        case M_HAIR:a=.62f;break;
        case M_METAL: case M_STEEL:a=.105f;spec=.65f;break;
        case M_SILVER:case M_GOLD:a=.76f;spec=1.4f;break;
        case M_GLASS:a=.45f+1.2f*powf(fabsf(sinf(dot(h.n,{9,15,12}))),4);spec=2;break;
        case M_LINEN:case M_PLASTER:case M_CLOTH:a=.77f;break;
        case M_WATER:a=.055f;spec=.7f;break;
        case M_FLAME:s.glow=v3(6);return;
        case M_SNOW:s.glow=v3(.82f);return;
        case M_EYE:a=.24f;spec=1;break;
      }
      if(h.mat==M_ROCK||h.mat==M_SOIL||h.mat==M_STONE||h.mat==M_PLASTER)
        a*=.9f+.32f*gnoise(h.p*1.8f)+.23f*gnoise(h.p*.21f);
      if(h.mat==M_SOIL && h.p.z < -25 && fabsf(h.p.x-lane(h.p.z))<halfRoad(h.p.z)) a*=1.85f;
      const V3 v=norm(eye-h.p);
      const float n=sat(dot(h.n,key)),rim=powf(1-sat(dot(h.n,v)),3);
      float light=0;
      if(n>0 && !world.blocked(h.p+h.ng*(.00015f+.00006f*h.t),key,2000,.5f))
        light=power*(a*n+spec*powf(sat(dot(h.n,norm(key+v))),29));
      float l=light+fill*(a*(.69f+.31f*h.n.y)+rim*.31f);
      for(auto& lamp:world.lamps){
        V3 d=lamp.p-h.p;
        l+=lamp.col.x*a*sat(dot(norm(d),h.n))/(dot(d,d)+lamp.r*lamp.r);
      }
      s.col=v3(a);s.glow=v3(l);
    };
  }
  void light(V3 dir,float strength,float ambient,float horizon) {
    key=norm(dir);power=strength;fill=ambient;sky=horizon;
  }
  void look(Shot& s,V3 e,V3 target,float angle,V3 up={0,1,0}) {
    s.cam.look(e,target,angle,0,up);s.cam.focus=len(target-e);
  }
  void cube(Xf x,V3 size,int mat=M_STONE) {
    put(model("box"+std::to_string(mat),[=]{Mesh m;boxInto(m,{},v3(1),mat);return m;}),x*Sc(size.x,size.y,size.z));
  }
  void oval(Xf x,V3 r,int mat) {
    put(model("oval"+std::to_string(mat),[=]{return ball(24,16,[](V3){return 1.f;},mat);}),x*Sc(r.x,r.y,r.z));
  }
  void rod(V3 a,V3 b,float r,int mat=M_WOOD) {
    Xf x;x.Y=norm(b-a);x.X=norm(cross(x.Y,fabsf(x.Y.x)<.9f?V3{1,0,0}:V3{0,0,1}));x.Z=cross(x.X,x.Y);x.T=a;
    put(model("rod"+std::to_string(mat),[=]{return turned({{0,0,1},{1,0,1},{1,1,1},{0,1,1}},12,mat);}),x*Sc(r,len(b-a),r));
  }
  void gem(Xf x,float r) {put(model("gem",[]{return mughalCut(5,1.1f,128);}),x*Sc(r));}
  void floor(float y,int mat=M_SOIL) {cube(Tr(0,y-.2f,0),{1200,.2f,1200},mat);}
  void spark(Shot& s,V3 p,float r,float k=2){s.sparks.push_back({p,p,colour?V3{1.55f,.71f,.14f}*k:v3(k),r});}
  void castle(bool inside=true){
    if(colour&&inside) put(model("stone-trim",surrounds),{});
    if(inside) put(model("gatehall",[&]{return hall(.09f);}),{});
    put(model("summit",[&]{return pavilion(.085f);}),Tr(0,TOP,HZ));
    put(model("land",[]{return sheet(190,300,[](float u,float v){
      float x=(u-.5f)*1200,z=-1410+v*1530;return V3{x,hill(x,z)-.14f,z};
    },[](V3,V3){return M_SOIL;});}),{});
    put(model("rings",[]{Mesh m=wall(contour(38,-1.6f,1.6f,110),8,1.7f,52);
      m.join(wall(contour(84,-1.7f,1.7f,80),7,1.5f,44));
      for(int i:{-1,1})m.join(wall({{11.f*i,0,-8},{250.f*i,0,-8}},13,2,50));
      return m;}),{});
    put(model("town",[]{Mesh m;for(int i=0;i<380;i++){
      V3 q=hv(i,18);float x=(q.x-.5f)*440,z=-40-455*q.y;
      if(fabsf(x-road(z))>13)boxInto(m,Tr(x,hill(x,z),z)*Ry(.4f*q.z),{4,3+4*q.z,4},i%3?M_STONE:M_PLASTER);}
      return m;}),{});
    for(int i=0;i<1100;i++){
      V3 q=hv(i,11);float x=(q.x-.5f)*600,z=-60-990*q.y;
      if(fabsf(x-road(z))<7||hypotf(x,z-HZ)<36)continue;
      put(model("boulder",[]{return rock(3);}),Tr(x,hill(x,z),z)*Ry(i)*Sc(.9f+7*q.z*q.z));
    }
    put(model("steps",ascent),{});
  }
  void flight(Shot& s,float t,bool reverse){
    float u=reverse?mix(at("guard"),0,sat((t-at("today"))/6)):t;
    s.cam=rideCam(u);
    castle(u<1.2f);
    pennants(u);
    if(u<.72f){
      float rise=reverse?1-go(t,at("end")-2,at("end")-.25f):0;
      clapping(*this,u,clap()-V3{0,rise*.55f,0});
      w.lamps.push_back({{0,2,-8.4f},v3(.26f),.35f});
    }
    if(!reverse){
      for(int i=0;i<170;i++){
        V3 q=hv(i,61); float a=max(0.f,u-CLAPS);
        spark(s,clap()+(q-v3(.5f))*(.66f+a*5)+V3{0,.33f,-a*40},.001f,.36f);
      }
      if(u>1.4f&&u<2.5f)for(int i=0;i<17;i++){
        V3 q=hv(i,8);float a=max(0.f,u-1.67f-q.y*.18f);
        V3 p={(q.x-.5f)*(33+a*86),47+q.y*6+a*47,-525+q.z*18-a*28};
        for(int j:{-1,1})cube(Tr(p)*Rz(j*.82f*sinf(35*a+i))*Tr(j*.43f,0,0),{.44f,.05f,.16f},M_BLACK);
      }
      if(u>2.3f){
        float turn=go(t,at("guard"),at("guard")+.35f);
        Folk f; f.id=3; f.P=pose::command(0,{0,1,0});f.P.rh={-.3f,1.15f,.28f};f.P.settle();f.P.yaw=-.85f+turn*.94f;
        f.m=mood::stern();f.rh=2;
        Xf x=Tr(0,TOP+.02f,-890.4f)*Ry(.2f);
        human(*this,"sentry",f,x,x,950,true,false);
        Xf e=x*eyesOf(f.P);
        for(int i=0;i<7;i++)oval(e*Tr(0,.085f+.012f*i,-.09f)*Rz((i%2?1:-1)*.19f),{.136f,.046f,.15f},M_LINEN);
        V3 p=e.pt({0,.105f,.066f});gem(Tr(p)*Rx(PI/2),.014f);
        // Keep the tested flight up to the terrace and land on the tested
        // guard close-up without inheriting the long track's tangent.
        Cam k=rideCam(4);
        if(t>=at("guard")){
          float v=go(t,at("guard"),at("flash"));
          Cam a=rideCam(at("guard"));
          look(s,mix(a.p,k.p,v),mix(a.p+a.f*len(p-a.p),e.T,v),34);
          w.lamps.push_back({e.pt({-.38f,.32f,.41f}),v3(.21f),.24f});
        }
        if(t>at("flash")){
          float a=go(t,at("flash"),film(at("jewel")));
          
          look(s,mix(k.p,p+V3{.006f,.001f,.022f},a),mix(e.T,p,a),34);
          spark(s,p+V3{0,0,.01f},.002f+.009f*bump(a,.08f,.24f,.35f,.6f),4);
          s.g.white=go(t,film(at("jewel"))-.107f,film(at("jewel")));
        }
      }
    }
    light({-.88f,.36f,.18f},1.2f,.24f,.74f);
    s.haze.thick=.00046f;s.haze.col=v3(.47f);s.haze.fall=.004f;
  }
  Jewel j;
  void jewels(Shot& s,float t) {
    if(j.H.empty())j.load();
    const float end=film(at("camp"))-at("hold");
    s.cam=jewelCam(5*sat((t-film(at("jewel")))/(end-film(at("jewel")))));
    put(model("plate",[&]{auto m=j.sheet_(-9.3f,9.3f,-6.3f,6.3f,.019f);
      for(size_t i=0;i<m.p.size();i++)m.mat[i]=m.p[i].z<-.01f?M_WATER:M_TILE;
      return m;}),{});
    static auto beads=j.beads();
    for(auto p:beads)oval(Tr(p),v3(.015f),M_SILVER);
    for(int i=0;i<4;i++){
      V3 p=i==3?j.golconda():j.kollur()+(i==1?V3{-.52f,.16f,0}:i==2?V3{.1f,.52f,0}:V3{});
      float r=i==0?.17f:i==3?.13f:.12f;
      p.z=j.plate(p.x,p.y);
      put(model("petals",Jewel::setting),Tr(p)*Sc(r));
      oval(Tr(p+V3{0,0,.027f}),{.89f*r,.89f*r,.01f},M_BLACK);
      float a=i==3?0:max(0.f,t-at("jump")-.45f*i);
      p+=V3{i==1?-4.f:3.f,i==0?-4.f:2.1f,0}*a;
      p.z=max(j.plate(p.x,p.y),0.f)+.58f*r+.47f*fabsf(sinf(a*11))*expf(-a*4);
      gem(Tr(p)*Rx(PI/2+9*a)*Ry(i+4*a),r);
    }
    s.g.white=1-go(t,film(at("jewel")),film(at("jewel"))+.12f);
    light({-.7f,.55f,.64f},.76f,.17f,.012f);
  }
  #include "breach.h"
  #include "siege.h"
  #include "defender.h"
  void show(float T,float,Shot& s) override {
    float t=film(T);clockTime=t;
    s.g.colour=0;s.g.shadows=s.g.lights={};s.g.grain=.005f;s.g.contrast=1.24f;s.g.flash=v3(1);
    s.haze.thick=0;s.jump=true;
    if(T<at("jewel"))flight(s,t,false);
    else if(T<at("camp"))jewels(s,t);
    else if(T>=at("today"))flight(s,t,true);
    else if(T<at("wake"))siege(s,t,T);
    else if(T<at("ride"))awake(s,t);
    else if(T<at("dawn"))leap(s,t);
    else if(T<at("emperor"))morning(s,t);
    else honour(s,t);
    eye=s.cam.p;
    if(colour){s.g.colour=1.04f;s.g.contrast=1.13f;s.haze.col=s.haze.col*(sky>.2f?V3{1.19f,.99f,.78f}:V3{.45f,.88f,1.64f});}
  }
};
#define SETS SET("grey",Grey)
struct Name {const char* key;const char* set;float a,b;V3 p;};
inline vector<Name> labels(){return {};}
struct Cut {string scene,next;float mix=0,hole=0;};
inline Cut plan(float){return {"grey"};}
