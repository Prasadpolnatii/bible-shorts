// Dawn and night share a talwar and a four-boss dhal.
void sword(Xf x){
  put(model("talwar",[]{
    Mesh m;
    for(int i=0;i<30;i++){
      float d=i/30.f;
      boxInto(m,Tr(.07f*d*d,d*.78f,0)*Rz(-.18f*d),{.019f*(1-.72f*powf(d,9)),.014f,.004f},M_SILVER);
    }
    boxInto(m,Tr(0,-.009f,0),{.094f,.012f,.017f},M_GOLD);
    boxInto(m,Tr(0,-.09f,0),{.018f,.085f,.018f},M_BLACK);
    m.join(turned({{0,0,1},{.049f,0,1},{.043f,.022f,1},{0,.025f,1}},24,M_GOLD),Tr(0,-.19f,0));return m;
  }),x);
}
void shield(Xf p,bool scored=false){
  oval(p,{.275f,.275f,.068f},M_METAL);
  for(int i:{-1,1})for(int j:{-1,1})oval(p*Tr(i*.074f,j*.074f,.062f),v3(.026f),M_GOLD);
  if(scored)for(int i=0;i<69;i++){
    V3 q=hv(i,67);float r=.14f+.115f*q.y;
    cube(p*Rz(TAU*q.x)*Tr(0,r,.067f*sqrtf(1-powf(r/.275f,2)))*Rz(.67f),{.002f,.021f,.003f},M_SILVER);
  }
}
void horse(Xf x,float gait){
  int i=int(fract(gait)*15);
  put(model("mare"+std::to_string(i),[=]{
    float a=i/15.f;
    return shape([=](V3 p){return horseAt(p,a);},{{-.5f,-.14f,-1.23f},{.5f,2.24f,1.52f}},.024f,
      [=](V3 p){uint8_t m;horseAt(p,a,&m);return m;});}),x);
  oval(x*Tr(0,1.66f,.58f)*Rx(.65f),{.083f,.41f,.09f},M_BLACK);
  for(int i=0;i<8;i++){
    Xf tail=x*Tr(0,1.34f,-.8f)*Rx(.48f+.12f*sinf(TAU*gait+i*.4f))*Rz(.07f*sinf(i));
    oval(tail*Tr(0,-.42f,0),{.045f,.5f,.056f},M_BLACK);
  }
}
void awake(Shot& s,float t){
  float a=t-cue("wake"),b=t-at("sword"),c=t-at("shield");
  light({.58f,.29f,.77f},.49f,.043f,.013f);
  if(colour&&a>=1.34f){
    floor(0,M_DARKSTONE);
    cube(Tr(0,1,-1.94f),{5,3,.3f},M_STONE);
    if(c>=.48f)cube(Tr(-2,1,0),{.22f,3,4},M_STONE);
    w.lamps.push_back({{-.35f,1.85f,-.4f},v3(.36f),.29f});
  }
  if(a<1.34f){
    float open=go(a,.18f,.61f);
    oval(Tr(0,0,-.037f),{.13f,.14f,.045f},M_SKIN);
    oval(Tr(0,0,.005f),{.021f,.001f+.008f*open,.006f},M_LINEN);
    Xf iris=Tr(.004f*go(a,.56f,.86f)-.002f,0,.0105f);
    oval(iris,{.006f,.006f*open+.0001f,.0016f},colour?M_PICTURE:M_DARKSTONE);
    if(colour)for(int i=0;i<220;i++){
      V3 h=hv(i,172);float u=h.x*2-1,curve=sqrtf(1-u*u);
      oval(Tr(u*.023f,.012f+(.001f+.004f*h.y)*curve-.002f*u,.0102f)*Rz(-.67f-.7f*h.z),
          {.00011f,.0021f,.00009f},M_BLACK);
      if(i%3==0)oval(Tr(u*.021f,.008f*open*curve+.0004f,.0126f)*Rz(-u*.7f),
          {.000081f,.0009f+.0011f*h.z,.00011f},M_BLACK);
    }
    oval(iris*Tr(0,0,.001f),{.003f,.003f*open+.00005f,.001f},M_BLACK);
    for(int i:{-1,1})oval(iris*Tr(i*.0012f,.001f,.002f),v3(.00051f*open+.00001f),M_FLAME);
    for(int i=-32;i<=32;i++){
      float u=i/32.f,curve=sqrtf(1-u*u);
      oval(Tr(u*.021f,.008f*open*curve,.0125f),{.00064f,.00061f,.0005f},M_BLACK);
      if(!colour)oval(Tr(u*.022f,.013f+.003f*curve-.002f*u,.009f)*Rz(-.33f),{.0018f,.0016f*curve+.0001f,.001f},M_BLACK);
    }
    look(s,{.004f,.003f,.09f-.021f*open},{0,0,.009f},49);s.g.fade=1-go(a,0,.22f);
  }else if(b<-.26f){
    cube(Tr(0,.87f,0),{.036f,.87f,.036f},M_WOOD);
    oval(Tr(0,1.21f,0),{.29f,.37f,.18f},M_METAL);
    for(int i:{-1,1})oval(Tr(i*.29f,1.45f,0),{.17f,.11f,.21f},M_STEEL);
    oval(Tr(0,1.73f,0),{.18f,.19f,.18f},M_METAL);
    for(int i=0;i<6;i++)cube(Tr(0,1.2f-i*.06f,.14f),{.26f,.023f,.026f},M_BRONZE);
    look(s,{.3f+b*.6f,1.36f,2.21f},{0,1.27f,0},51);
  }else if(c<-.21f){
    Xf x=Tr(0,1.1f,0)*Rz(-.29f+.7f*go(b,0,.36f));sword(x);
    hand(x*Tr(.09f,-.088f,.027f)*Ry(-1.39f),2);
    look(s,{.15f,1.21f,.7f},{0,1.13f,0},53);
  }else if(c<.48f){
    shield(Tr(0,1.33f,.36f*go(c,-.21f,.46f))*Ry(c+.15f));
    look(s,{-.13f,1.38f,1.41f},{0,1.33f,0},55);
  }else{
    horse({},.26f);
    if(colour)hand(Tr(.245f,1.49f+.065f*go(c,.48f,1.1f),.3f)*Ry(-1.16f)*Rx(-.55f),1);
    else hand(Tr(.11f,1.69f,.3f)*Ry(-.37f),1);
    look(s,{1.72f,1.56f,.45f},{0,1.55f,.42f},55);
    sword(Tr(-.77f+1.54f*go(t,cue("ride")-.37f,cue("ride")),1.25f,.36f)*Ry(1.5f));
  }
}
void rider(Xf x,float rise){
  Folk f;f.id=3;f.m=mood::stern();f.P=pose::command(0,{0,1,0});f.over=O_NONE;
  f.P.lf={.315f,.18f,.16f};f.P.rf={-.315f,.18f,.16f};
  f.P.lh={.38f,1.21f,.48f};f.P.rh={-.42f,1.84f,.1f};f.rh=f.lh=2;
  f.P.settle({0,0,1},{0,-.2f,-1});
  // Short split riding coat instead of the full-length court tunic.
  auto& coat=model("riding-coat",[&]{cloth::Cut c;c.length=.717f;c.hem=.32f;return cloth::tunic(f.P,.014f,c);});
  put(coat,x);
  put(model("rider-belt",[&]{return cloth::belt(f.P,coat.m);}),x);
  heads().place(*this,3,f.m,x*eyesOf(f.P),x*eyesOf(f.P),3,.68f,false);
  for(bool left:{true,false}){
    put(model(left?"rider-left":"rider-right",[&]{return handOf(f.P,left,2,9,2);}),x);
    float side=left?1:-1;
    V3 hip=x.pt({side*.09f,.93f,0}),knee=x.pt({side*.31f,.6f,.27f}),ankle=x.pt({side*.305f,.22f,.07f});
    rod(hip,knee,.094f,M_DARKSTONE);rod(knee,ankle,.061f,M_WOOD);
    oval(Tr(ankle),{.062f,.058f,.133f},M_BLACK);
  }
  sword(x*Tr(palmOf(f.P,false)+V3{0,.065f,0})*Rx(-.42f-.44f*rise)*Rz(.19f));
  shield(x*Tr(palmOf(f.P,true))*Ry(.84f));
}
void leap(Shot& s,float t){
  float b=t-cue("still"),rise=go(b,-.48f,0),d=max(0.f,-b)*16;
  float gait=fract(min(b,0.f)*2+.34f);
  light({-.73f,.43f,.65f},.25f,.053f,.021f);
  floor(.023f,M_DARKSTONE);
  put(model("gatehall",[&]{return hall(.09f);}),Tr(0,0,9));
  float bob=.04f*sinf(gait*TAU);
  Xf base=Tr(0,.56f*rise,-d);
  horse(base*Rx(-.38f*rise),gait);
  Xf seat=base*Tr(0,.54f+bob,-.135f-.41f*rise);
  rider(seat,rise);
  w.lamps.push_back({seat.pt({-1.14f,2.18f,1.2f}),v3(4.2f),.43f});
  w.lamps.push_back({seat.pt({.68f,1.8f,-1.12f}),v3(2.85f),.28f});
  if(b<0)for(int i=0;i<12;i++){
    float lane=go(b,-3.74f,-2.35f)*(1-go(b,-1.42f,-.63f));
    float x=(i%2?1:-1)*(1.24f+.55f*(i/4)+3.1f*(1-lane));
    tiny(Tr(x,0,-d-1.7f-i*.51f)*Rz(.065f*sinf(18*t+i)),M_DARKSTONE);
  }
  for(int i=0;i<200;i++){
    V3 q=hv(i,199);float z=4+q.z*2.35f,x=(q.x-.5f)*12;
    if(i<86)tiny(Tr(x,0,z)*Ry(3));
    float top=1.96f+.88f*q.y+.15f*sinf(i+min(b,0.f)*9);
    rod({x,1,z},{x+.13f,top,z},.021f,M_BLACK);
    oval(Tr(x+.13f,top,z),{.043f,.114f,.047f},M_FLAME);
  }
  for(int i=0;i<14;i++){
    float a=(i+.25f)*TAU/14;V3 q=hv(i,26);
    if(b<0 && cosf(a)<-.65f)continue;
    Xf x=Tr(5.6f*sinf(a),0,5.6f*cosf(a))*Ry(a+PI)*Rz(.36f*(q.y-.5f));
    tiny(x);rod(x.pt({.28f,.65f,0}),x.pt({.36f,2.56f,.55f+q.x}),.026f,M_METAL);
    shield(x*Tr(-.27f,1+.44f*q.z,.36f));
  }
  for(int i=0;i<400;i++){
    V3 q=hv(i,62);V3 p=base.pt({(q.x-.5f)*7,q.y*(1+3*rise),q.z*7-3});
    spark(s,p,.004f+.011f*q.x,1.6f);
    if(i<11&&rise>.3f){rod(p,p+V3{.25f,.11f,-.75f},.009f,M_WOOD);oval(Tr(p),{.015f,.015f,.061f},M_STEEL);}
  }
  float run=go(b,-3.74f,-2.05f),orbit=go(b,0,3.4f);
  float angle=rad(-240+300*orbit),r=mix(5.2f,3,orbit);
  V3 e=mix(V3{1.9f,.4f,-.92f},V3{0,1.4f,-7},run);
  // Stay in the throat of the arch until the camera has cleared it.
  float sweep=go(b,-.24f,0);
  e=mix(e,{r*sinf(angle),.8f+1.3f*orbit,r*cosf(angle)},sweep);
  look(s,base.pt(e),base.pt({0,.81f+.69f*run+.17f*rise,0}),74);
  float sun=go(t,cue("dawn")-.39f,cue("dawn"));s.g.white=sun;
  if(sun>0)spark(s,s.cam.p+s.cam.f+s.cam.u*.24f,sun*.27f,3);
}
void morning(Shot& s,float t){
  float a=t-cue("dawn"),b=t-at("alive");
  light({.82f,.34f,.24f},1.15f,.29f,.91f);
  s.g.white=1-go(a,0,.39f);floor(0,M_SAND);
  put(model("palm",[]{return City::palm(3);}),Tr(-.78f,0,-2.74f));
  if(colour){
    for(int i=0;i<70;i++){
      V3 q=hv(i,121);
      put(model("boulder",[]{return rock(3);}),Tr((q.x-.5f)*98,0,-20-q.z*8)*Ry(i)*Sc(.44f+q.y*2.7f));
      if(i%5==0)put(model("palm",[]{return City::palm(3);}),Tr((q.x-.5f)*98,0,-16-q.z*7)*Ry(i)*Sc(.58f+q.y*.6f));
    }
    for(int i=0;i<470;i++){
      V3 q=hv(i,99);float x=(q.x-.5f)*10,z=-q.z*8;
      if(fabsf(x)<1.4f&&z> -2.6f)continue;
      put(model("dry-grass",[]{return tuft(16,21,.28f,.22f,.013f);}),Tr(x,0,z)*Ry(i)*Sc(.29f+.96f*q.y));
    }
  }
  Xf rest=Tr(.82f,0,-1.57f)*Ry(-1.08f)*Sc(1,1+.006f*sinf(4*t),1);
  // Keep the tested body. The standing horse bears weight on all four feet.
  put(model("at-rest",[]{
    auto m=shape([](V3 p){return max(.907f-p.y,horseAt(p,0));},{{-.5f,.86f,-1.2f},{.5f,2.24f,1.55f}},.021f,
      [](V3 p){uint8_t mat;horseAt(p,0,&mat);return mat;});
    for(auto& p:m.p)if(p.z>.54f)p.y-=.66f*(p.z-.54f);
    return m;
  }),rest);
  for(int j:{-1,1})for(int k:{-1,1}){
    V3 a=rest.pt({.14f*j,1.09f,.51f*k-.09f}),b=rest.pt({.135f*j,.51f,.52f*k-.14f+.045f*j}),c=rest.pt({.15f*j,.064f,.52f*k-.09f+.065f*j});
    if(colour){
      oval(Tr(mix(a,b,.28f))*Rx(.085f),{.102f,.31f,k<0?.16f:.108f},M_CAMEL);
      oval(Tr(b),{.057f,.091f,.077f},M_CAMEL);
      oval(Tr(mix(b,c,.82f)),{.049f,.096f,.064f},M_CAMEL);
    }
    rod(a,b,.077f,M_CAMEL);rod(b,c,.039f,M_CAMEL);oval(Tr(c),{.085f,.066f,.062f},M_BLACK);
  }
  oval(rest*Tr(0,.85f,-.897f)*Rx(.23f),{.076f,.56f,.054f},M_BLACK);
  Xf x=Tr(0,.076f,0)*Rx(-PI/2);
  shield(x,true);sword(Tr(.43f,.045f,-.61f)*Rx(PI/2));
  float close=go(b,-.2f,.64f);
  // The little finger curls first. Animate the MakeHuman joints in the wrist frame.
  Arm& arm_=arm("m");arm_.prepare("m",2);
  Bends bends;
  for(int i=1;i<5;i++){
    float k=go(b,.04f*(4-i),.42f+.05f*(4-i));
    bends.j[i][0]=-.03f+.25f*k;bends.j[i][1]=.12f+.76f*k;bends.j[i][2]=.06f+.5f*k;
    bends.s[i]=-.05f*(i-2.2f);
  }
  bends.s[0]=.35f;
  Xf from;from.X=arm_.F0;from.Y=arm_.A0;from.Z=-arm_.N0;from.T=arm_.wr;
  Xf wrist=Ry(PI)*Rx(PI/2)*undo(from)*arm_.rest[Arm::WRIST];
  Xf origin=Tr(.106f,.031f+.016f*close,.56f)*Ry(.09f);
  put(fresh("alive",arm_.mesh(bends,wrist,{.28f,.03f,0},{.55f,.055f,0},false,2,.33f,M_HAND)),origin*wrist);
  rod(origin.pt({.09f,0,0}),origin.pt({.55f,.01f,0}),.068f,M_LINEN);
  float k=go(a,.74f,2.85f),h=go(a,3.4f,4.64f);
  V3 cam=mix(V3{-.32f,.47f,4.85f},V3{.05f,.96f,.45f},k);
  V3 to=mix(V3{.12f,2.1f,-1.4f},V3{0,.01f,0},k);
  look(s,mix(cam,{.02f,.29f,.86f},h),mix(to,{.024f,.035f,.54f},h),57);
}
void honour(Shot& s,float t){
  float a=t-cue("emperor");
  if(a<2.02f){
    light({.4f,.6f,-.8f},.31f,.105f,.15f);floor(0,M_WOOD);
    float roll=go(a,.26f,1.8f);
    cube(Tr(0,.012f,0),{.05f+.21f*roll,.012f,.12f},M_LINEN);
    if(colour){
      oval(Tr(.006f,.025f,-.06f)*Rx(-PI/2),{.025f,.025f,.0022f},M_VELVET);
      for(int j=0;j<10;j++)oval(Tr(.006f,.0276f,-.06f)*Ry(j*TAU/10)*Tr(.014f,0,0),
        {.006f,.0005f,.002f},M_GOLD);
    }
    for(int i:{-1,1}){
      float x=i*(.05f+.21f*roll);
      rod({x,.04f,-.12f},{x,.04f,.12f},.04f,M_CLOTH);
      if(colour){
        hand(Tr(x+i*.083f,.078f,.041f)*Ry(-i*PI/2),1);
        for(int j:{-1,1})oval(Tr(x,.04f,j*.12f),{.032f,.031f,.009f},M_GOLD);
        cube(Tr(0,.0244f,i*.105f),{fabsf(x)*.91f,.0004f,.0017f},M_BRONZE);
      }
      else for(int j:{-1,1}) hand(Tr(x+i*.13f,.084f,.087f*j)*Ry(-i*PI/2)*Sc(1,1,i),0);
    }
    oval(Tr(0,.06f,-.21f),{.094f,.061f,.094f},M_GOLD);
    oval(Tr(0,.152f,-.21f),{.024f,.063f,.024f},M_FLAME);
    w.lamps.push_back({{0,.21f,-.18f},v3(.32f),.14f});
    look(s,{.12f,.91f,.89f-.22f*roll},{0,.02f,0},48);
  }else{
    light({.73f,.36f,.33f},1.36f,.17f,.74f);
    castle();floor(-.015f);
    if(colour)detailedGate();
    Folk f;f.id=2;f.P=pose::command(0,{0,1,0});f.P.nod=.26f*go(a,2.4f,4.1f);f.m=mood::stern();
    Xf x=Tr(0,0,62)*Ry(PI)*Sc(.966f);human(*this,"emperor",f,x,x,1,true,false);
    oval(x*eyesOf(f.P)*Tr(0,.097f,-.09f),{.14f,.095f,.155f},M_LINEN);
    float rise=go(a,2.06f,7.49f);
    look(s,{.25f,.5f+21.5f*rise,64.86f+28*rise},{0,3+15*rise+104*go(a,6.78f,7.56f),0},53);
    s.haze.thick=.001f;s.haze.col=v3(.65f);
  }
}
