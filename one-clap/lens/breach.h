// The mine is a cutaway. The camp stays screen right, away from the foundation.
void mine(Shot& s,float t){
  float a=t-cue("tunnel"),wet=go(t,at("water"),at("water")+.8f),b=t-at("blast");
  light({-.36f,.45f,.8f},.23f,.077f,.026f);
  cube(Tr(0,4.6f,0),{3,7.1f,1});
  for(int i=-3;i<=3;i++)cube(Tr(i*.86f,12,0),{.23f,.58f,1});
  cube(Tr(0,-1.52f,0),{54,1.52f,1},M_DARKSTONE);
  cube(Tr(0,-10,0),{54,4.85f,1},M_DARKSTONE);
  cube(Tr(0,-4.1f,-1),{54,1.12f,.1f},M_BLACK);
  for(int i=-8;i<31;i++){
    float x=1.4f*i;
    if(abs(i)>1){cube(Tr(x,-4.1f,-.13f),{.092f,1.13f,.09f},M_WOOD);
      cube(Tr(x,-3.17f,0),{.75f,.12f,.35f},M_WOOD);}
    if(i>4)cube(Tr(x,.3f,0)*Rz(.55f),{.36f,.55f,.38f},M_CLOTH);
  }
  for(int i=0;i<40;i++){
    float x=(i%8-3.5f)*.52f,y=-4.86f+((i/8)%3)*.58f,z=.35f-(i/24)*.61f;
    if(i==23)y+=1-go(a,0,.46f);
    rod({x,y-.28f,z},{x,y+.28f,z},.23f,M_WOOD);
    for(int j:{-1,1})rod({x,y+.17f*j,z},{x,y+.17f*j+.042f,z},.24f,M_METAL);
  }
  float lamp=-5+2.59f*go(a,1.9f,3.6f);
  for(int i=0;i<2;i++)tiny(Tr(lamp-.6f-i*.83f,-5.1f,.47f)*Ry(1.3f)*Sc(.9f),M_CLOTH);
  oval(Tr(lamp,-3.79f,.7f),{.064f,.18f,.066f},M_FLAME);
  w.lamps.push_back({{lamp,-3.7f,1.2f},v3(2),.25f});
  w.lamps.push_back({{.4f,-3.6f,1.8f},v3(1.6f),.31f});
  if(wet>0){
    float h=wet*.95f;
    cube(Tr(-2+4*wet,-5.12f+h*.28f,.72f),{4*wet,h*.28f,.16f},M_WATER);
    for(int i=0;i<165;i++){
      V3 q=hv(i,5);float f=fract(2*t+q.y);
      spark(s,{-2.6f+f*(1.76f+q.x),-3.7f-1.37f*f*f,.82f+q.z*.12f},.018f,.9f);
    }
  }
  float fuse=2.1f+6*max(0.f,-b-1.2f);
  rod({1.6f,-4.8f,.91f},{43,-4.8f,.91f},.024f,M_ROPE);
  if(b< -1.2f){
    spark(s,{fuse,-4.8f,1},.1f,5);
    w.lamps.push_back({{fuse,-4.7f,1.1f},v3(.39f),.1f});
  }
  float rush=go(b,-.02f,.75f);
  if(b>=0){
    for(int i=0;i<220;i++){
      V3 q=hv(i,43);
      V3 p={4+b*57*q.x,-4+14*q.y*b-4.9f*b*b,1+q.z*b};
      if(i%4) spark(s,p,.09f+q.z*.28f,7);else cube(Tr(p)*Rz(17*b+i),{.32f,.06f,.05f},M_WOOD);
    }
    w.lamps.push_back({{4+b*47,-3.6f,3},v3(190),2});
    s.g.white=.95f*(1-go(b,.095f,.28f));
  }
  float close=go(a,1.2f,3.48f),follow=bump(b,-2.4f,-1.78f,-1.2f,-.66f);
  V3 target=mix(V3{-.45f-1.55f*close,-3.39f-.67f*close,0},V3{fuse,-4.55f,0},follow);
  target.x+=rush*34;target.y+=rush*5;
  look(s,target+V3{0,.36f+12*rush,13-4.6f*close-4*follow+15*rush},target,52);
}
// Normalised hand pointing in +Z. Use the project's skinned arm and finger bones.
void hand(Xf x,int grip=0){
  if(colour){
    // Continue the wrist beyond the edge of the shot with a turned sleeve.
    put(model("indigo-sleeve",[]{return turned({{.040f,0,1},{.055f,.014f,1},
      {.053f,.07f,0},{.069f,.18f,0},{.063f,.22f,0},{.094f,.42f,0},
      {.108f,.89f,1}},28,M_CLOTH);}),x*Tr(0,0,-.11f)*Rx(-PI/2));
    for(int i=0;i<2;i++)oval(x*Tr(0,0,-.136f-.017f*i),{.055f,.055f,.004f},M_GOLD);
  }
  put(model("palm"+std::to_string(grip),[=]{
    Pose p;p.rh={};p.re={0,0,-.29f};p.rs={0,.08f,-.54f};
    return handOf(p,false,grip,5,2);
  }),x);
}
void months(Shot& s,float t){
  float a=t-cue("months"),g=t-at("gold");
  if(a<2.78f){
    float day=TAU*5*sat(a/2.6f),rain=go(a,1.37f,2.66f);
    light({cosf(day),.39f,sinf(day)},1.31f-.77f*rain,.25f,.62f);
    floor(0);tents(rain);
    put(model("citadel",[]{vector<V3> p;for(int i=0;i<=60;i++)p.push_back({68*sinf(i*TAU/60),0,-66+61*cosf(i*TAU/60)});
      return wall(p,14,3,30);}),{});
    put(model("summit",[&]{return pavilion(.085f);}),Tr(0,16,-69)*Sc(2));
    cube(Tr(0,8,-69),{33,8,23});
    if(rain>0){
      oval(Tr(-106,0,75),{129*rain,2.8f,134},M_WATER);
      for(int i=0;i<420;i++){V3 q=hv(i,86);V3 p={(q.x-.5f)*185,140+20*q.y,fract(q.z-1.7f*a)*224-127};
        s.sparks.push_back({p,p+V3{1,3,-5},v3(.42f),.2f*rain});}
    }
    look(s,{0,260,86},{0,0,-6},64);return;
  }
  light({.66f,.47f,.76f},1.06f,.17f,.025f);
  floor(0,M_DARKSTONE);
  float tilt=.23f-.51f*go(g,-.13f,.49f);
  V3 pivot={0,Hall::PIV,0},arm={Hall::ARM*cosf(tilt),Hall::ARM*sinf(tilt),0};
  rod({0,0,0},pivot,.038f,M_GOLD);
  rod(pivot-arm,pivot+arm,.025f,M_GOLD);oval(Tr(pivot),v3(.074f),M_GOLD);
  V3 prize;
  for(int i:{-1,1}){
    V3 pin=pivot+arm*i,p=pin-V3{0,.69f,0};
    for(int j=0;j<3;j++)rod(pin,p+V3{.231f*sinf(j*TAU/3),.04f,.231f*cosf(j*TAU/3)},.008f,M_GOLD);
    oval(Tr(p),{.254f,.052f,.254f},M_GOLD);
    if(i<0)for(int j=-1;j<=1;j++)oval(Tr(p+V3{j*.124f,.11f,0}),v3(.062f),M_METAL);
    else{
      for(int j=0;j<2;j++){
        float drop=g+.55f-.27f*j;
        if(drop>-.37f)oval(Tr(p+V3{0,.062f+j*.028f+4.9f*powf(min(drop,0.f),2),0}),{.108f,.014f,.108f},M_GOLD);
      }
      prize=p+V3{0,.136f+4.9f*powf(min(g,0.f),2),0};
      if(g>-.48f)gem(Tr(prize)*Rx(PI/2),.075f);
      if(g>-.85f&&g<.54f)hand(Tr(p+V3{.26f,.2f+fabsf(g)*.78f,.135f})*Ry(-1.65f)*Sc(1.45f));
    }
  }
  float k=go(g,.08f,1.32f);
  look(s,mix(V3{.11f,2.96f,3.86f},prize+V3{.02f,.32f,.18f},k),mix(V3{0,2.22f,0},prize,k),52);
}
void betrayal(Shot& s,float t){
  float b=go(t,at("bolt"),at("bolt")+.52f),a=t-cue("door");
  light({-.54f,.27f,.8f},.19f,.02f,.01f);
  if(a<1.69f){
    for(int i=-9;i<=9;i++){
      cube(Tr(i*.143f,1,0),{.07f,1,.05f},M_WOOD);
      for(int j:{-1,1})put(model("spike",[]{return turned({{.04f,0,1},{.03f,.04f,1},{.002f,.27f,0}},12,M_STEEL);}),
        Tr(i*.143f,1+.205f*j,.05f)*Rx(PI/2));
    }
    float x=-.23f*b;
    rod({x-.21f,1,.097f},{x+.39f,1,.097f},.034f,M_STEEL);
    for(int i:{-1,1})cube(Tr(i*.17f,1,.102f),{.028f,.066f,.05f},M_METAL);
    rod({x,1,.1f},{x,1,.18f},.021f,M_GOLD);
    V3 p={x+.031f,1.062f,.202f};
    hand(Tr(p+V3{.098f,.02f,.004f})*Ry(-PI/2)*Rz(-.22f));
    oval(Tr(p),{.023f,.026f,.023f},M_GOLD);gem(Tr(p+V3{0,.008f,.028f})*Rx(PI/2),.016f);
    w.lamps.push_back({p+V3{-.1f,.12f,.16f},v3(.018f),.05f});
    float k=go(a,-.08f,.52f);look(s,p+V3{0,.03f,.084f+.82f*k},mix(p,{-.04f,1,0},k),52);
  }else{
    put(model("gatehall",[&]{return hall(.09f);}),{});
    floor(.013f,M_DARKSTONE);
    cube(Tr(0,4,.05f),{3,4,.08f},M_WOOD);
    float open=go(a,1.69f,3.6f),shadows=go(t,at("hush")+.69f,cue("wake"));
    cube(Tr(0,.825f,-.042f),{.375f,.825f,.027f},M_BLACK);
    cube(Tr(-.28f,.825f,-.09f),{.015f+.096f*open,.825f,.01f},M_SNOW);
    cube(Tr(-.28f,.018f,-5.2f)*Ry(.024f),{.012f+.116f*open,.002f,5.2f},M_SNOW);
    for(int i=0;i<4;i++)tiny(Tr(2.3f-4*shadows+i*.6f,0,-3-i)*Ry(-1.3f),M_BLACK);
    look(s,rideCam(0).p,{0,1,0},66);
    s.g.fade=.99f*shadows;
  }
}
