// Members of Grey, all model distances in metres.
float cue(const char* name){return film(at(name));}
void tiny(Xf p,int mat=M_DARKSTONE){
  if(colour){soldier(p,mat);return;}
  put(model("tiny"+std::to_string(mat),[=]{Mesh m;
    boxInto(m,Tr(0,1,0),{.215f,.45f,.125f},mat);
    for(int k:{-1,1})boxInto(m,Tr(.105f*k,.3f,0),{.082f,.34f,.09f},M_BLACK);
    m.join(ball(9,6,[](V3){return .155f;},M_STEEL),Tr(0,1.57f,0));return m;}),p);
}
void tents(float flood=0){
  auto& tent=model("tent",[]{return turned({{2.28f,0,1},{1.95f,1.46f,1},{.15f,3.35f,0},{0,3.75f,1}},10,M_LINEN);});
  for(int i=0;i<1400;i++){
    V3 h=hv(i,15);float z=6+(i/50)*5.f;
    if(h.x<.48f*flood)continue;
    put(tent,Tr((i%50-25)*5.f,0,z)*Ry(h.y)*Sc(.86f+.14f*h.z));
  }
}
void gun(Xf p){
  put(model("barrel",[]{return turned({{0,-2,1},{.42f,-1.88f,0},{.34f,0,0},{.26f,2.47f,1},
    {.32f,2.55f,0},{.32f,2.85f,0},{.17f,2.9f,1},{.16f,1,1},{0,1,1}},36,M_METAL);}),p*Tr(0,1.12f,0)*Rx(-1.49f));
  cube(p*Tr(0,.64f,.58f)*Rx(.18f),{.46f,.21f,1.87f},M_WOOD);
  for(int j:{-1,1}){
    Xf x=p*Tr(.68f*j,.75f,0)*Rz(PI/2);
    put(model("rim",[]{return turned({{.63f,-.1f,1},{.75f,-.1f,1},{.75f,.1f,1},{.63f,.1f,1},{.63f,-.1f,1}},26,M_WOOD);}),x);
    if(fabsf(p.T.x)<32)for(int i=0;i<6;i++)cube(x*Ry(i*PI/6),{.65f,.06f,.036f},M_WOOD);
    oval(x,{.18f,.17f,.18f},M_METAL);
  }
}
void battery(Shot& s,float t){
  float a=t-cue("camp"),b=t-cue("shot");
  light({.86f,.27f,.24f},1.3f,.21f,.68f);
  s.haze.col=v3(.55f);s.haze.thick=.003f;s.haze.fall=.015f;
  floor(0);
  put(model("rampart",[]{return wall({{-235,0,-182},{235,0,-182}},14,2,50);}),{});
  if(b<0){
    if(a<4)tents();
    if(a<3.7f)for(int i=0;i<6000;i++){
      V3 q=hv(i,77);
      float x=(i%100-50)*2.4f+.75f*q.x;
      if(fabsf(x)>2)tiny(Tr(x,0,3.7f+2.5f*(i/100)+q.z*.45f)*Ry(3+q.y));
    }
    for(int i=-50;i<50;i++)gun(Tr(i*4.5f,0,0));
    static const Track cam{{{0,{0,58,88}},{1.9f,{0,24,42}},{3.23f,{1.2f,3.6f,6}},
      {4.12f,{1.47f,.82f,.45f}},{4.91f,{.61f,1.18f,-3.7f}},{5.5f,{0,1.35f,-2.91f}}}};
    static const Track aim{{{0,{0,0,87}},{2,{0,0,24}},{3.25f,{0,1.1f,0}},
       {4.06f,{0,1,0}},{4.86f,{0,1.35f,-2.51f}},{5.5f,{0,1.35f,-2.5f}}}};
    look(s,cam(a),aim(a),60);
  }else{
    float k=sat(b/.9f),fall=sat((b-.9f)/.91f);
    V3 p{0,1.4f+4.8f*k+1.6f*k*(1-k)-6.1f*fall*fall,-3-176.87f*k+3.8f*fall};
    oval(Tr(p),v3(.10f),M_METAL);
    for(int i=0;i<60;i++){V3 r=hv(i,23);oval(Tr(3*(r.x-.5f),.1f+.23f*r.y,-179.5f+1.6f*r.z),v3(.102f),M_METAL);}
    for(int i=0;i<75;i++){
      V3 r=hv(i,18);oval(Tr((r.x-.5f)*33,13*r.y,-180),{.18f,.16f,.02f},M_DARKSTONE);
      if(b>.9f){float d=b-.9f;oval(Tr((r.x-.5f)*d*9,6.2f+5*d*r.y-5*d*d,-179.94f+d*5*r.z)*Ry(i+5*d),{.084f*r.z,.044f,.052f},M_STONE);}
    }
    float pull=go(b,.9f,1.99f);
    look(s,p+V3{1.8f*pull,.25f+3*pull,1.2f+10*pull},p+V3{0,.1f+5*pull,0},58);
    s.g.white=.94f*(1-go(b,.06f,.14f))+.55f*bump(b,.87f,.93f,1,1.43f);
    s.g.fade=.7f*go(b,1.68f,2);
    s.haze.thick+=.21f*bump(b,.91f,1.07f,1.11f,1.7f);
  }
}
void dog(float bark,Xf x,bool collar){
  int k=lroundf(8*bark);
  put(model("hound"+std::to_string(k),[=]{float b=k/8.f;return shape([=](V3 p){return dogAt(p,0,b,b*.65f);},
     {{-.2f,-.02f,-.5f},{.2f,.9f,.6f}},.009f,[=](V3 p){uint8_t mat;dogAt(p,0,b,b*.65f,&mat);return mat;});}),x);
  if(colour){
    // Match eye and ear positions to the bark phase of the underlying head.
    float lift=k/8.f*.65f;
    Xf head=x*Tr(0,.60f+.05f*lift,.285f-.02f*lift);
    for(int i:{-1,1}){
      oval(head*Tr(i*.033f,.012f,.045f),{.008f,.007f,.009f},M_BLACK);
      oval(head*Tr(i*.036f,.014f,.052f),v3(.0018f),M_SNOW);
      oval(head*Tr(i*.04f,.065f,-.01f)*Rz(-.3f*i),{.008f,.028f,.006f},M_WOOD);
      if(collar)for(int j=0;j<5;j++){
        float a=.32f*j*i;
        oval(x*Tr(0,.51f,.218f)*Rx(.63f)*Ry(a)*Tr(0,0,.073f),{.006f,.007f,.005f},M_GLASS);
      }
    }
  }
  if(collar){
    oval(x*Tr(0,.51f,.218f)*Rx(.63f),{.079f,.03f,.074f},M_GOLD);
    oval(x*Tr(0,.462f,.292f),{.035f,.04f,.012f},M_SNOW);
    oval(x*Tr(0,.413f,-.08f),{.094f,.106f,.23f},M_CLOTH);
  }
}
void alarm(Shot& s,float t){
  float a=t-cue("night"),b=t-at("bark");
  light({.5f,.46f,-.85f},.27f,.04f,.076f);
  s.haze.thick=.009f;s.haze.col=v3(.036f);
  if(b<-.57f){
    w.lamps.push_back({{0,3+6*a,2.3f},v3(.85f),.54f});
    floor(0);cube(Tr(0,7,-2),{26,7,2});
    for(int i=-1;i<=1;i++){
      float x=i*2.1f;
      for(int j:{-1,1})rod({x+.31f*j,0,1.25f},{x+.31f*j,15,.27f},.036f,M_CLOTH);
      for(int l=0;l<44;l++)rod({x-.3f,l*.34f,1.25f-l*.022f},{x+.3f,l*.34f,1.25f-l*.022f},.026f,M_CLOTH);
      for(int l=0;l<2;l++){
        float y=1.28f+a*3.76f-l*2.5f-abs(i)*.82f,z=1.81f-y*.065f;
        Xf p=Tr(x,y-1.6f,z);tiny(p);
        oval(Tr(x,y,z),{.19f,.14f,.18f},M_LINEN);
        for(int j:{-1,1})rod({x+.18f*j,y-.21f,z},{x+.28f*j,y+.32f+.18f*j*sinf(13*a),z-.39f},.066f,M_SKIN);
      }
    }
    float y=mix(2,15.2f,sat(a/2.1f));
    look(s,{0,y,2.06f-a*.19f},{0,0,1.06f-a*.19f},68,{0,0,-1});
  }else if(b<.62f||b>=2.2f){
    bool award=b>=2.2f;
    floor(0,M_STONE);float u=award?b-2.2f:b;
    for(int i=-4;i<=4;i++)cube(Tr(i*.68f,.34f,-1.4f),{.21f,.34f,.29f},M_DARKSTONE);
    float bark=award?.72f*bump(u,.55f,.9f,1.2f,1.59f):b<0?0:powf(max(0.f,sinf(b*PI/.38f)),2);
    if(award){light({.7f,.54f,.44f},.9f,.25f,.72f);oval(Tr(0,.03f,0),{.56f,.085f,.51f},M_VELVET);}
    dog(bark,Tr(0,award?.108f:0,0)*Ry(.58f+.13f*sinf(3*u)),award);
    if(colour){
      w.lamps.push_back({{-.47f,.89f,.93f},v3(award?.28f:.128f),.26f});
      if(award)for(int i:{-1,1})for(int j:{-1,1}){
        float x=i*.050f,z=j>0?.158f:-.197f;
        oval(Tr(0,.11f,0)*Ry(.58f+.13f*sinf(3*u))*Tr(x,.001f,z),
            {.027f,.006f,.041f},M_DARKSTONE);
      }
    }
    if(!award)w.lamps.push_back({{.7f,1,.6f},v3(.54f),.3f});
    look(s,{- .28f+u*.16f,.61f,award?1.64f:1.13f},{.06f,.53f,.2f},46);
  }else{
    floor(0,M_DARKSTONE);
    put(model("circle",[]{vector<V3> v;for(int i=0;i<=80;i++)v.push_back({58*sinf(i*TAU/80),0,81*cosf(i*TAU/80)});
        return wall(v,8,2,27);}),{});
    cube(Tr(0,6,0),{13,6,12});
    for(int i=0;i<264;i++){
      float a=i*TAU/264;
      if(min(i,264-i)<132*b/2.2f){
        V3 p={58*sinf(a),10,81*cosf(a)};
        oval(Tr(p),{.58f,1.7f,.58f},M_FLAME);spark(s,p,1.22f,2);
      }
    }
    float k=go(b,.61f,1.92f);look(s,{0,25+91*k,100-52*k},{0,3,71-71*k},90);
  }
}
void siege(Shot& s,float t,float T){
  if(T<at("night"))battery(s,t);
  else if(T<at("tunnel"))alarm(s,t);
  else if(T<at("months"))mine(s,t);
  else if(T<at("door"))months(s,t);
  else betrayal(s,t);
}
