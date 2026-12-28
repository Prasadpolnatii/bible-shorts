// Optional colour pass for the 270 x 480 G3 review. Lighting is expressed
// in linear RGB before the same lens and film curve as the grey plate.
bool colour = getenv("G3_COLOUR") != nullptr;
void colourPass(){
  w.sky=[this](V3 d,bool){
    float y=sat(d.y),sun=sat(dot(d,key));
    V3 warm={1.55f,.99f,.51f},blue={.085f,.44f,.92f};
    if(sky<.2f){warm={.54f,.77f,1.34f};blue={.07f,.18f,.52f};}
    float clouds=fbm(d*(2.7f/(y+.15f)),4);
    V3 c=mix(warm,blue,smooth(-.06f,.51f,y));
    c=mix(c,warm*1.42f,.72f*smooth(.06f,.50f,clouds));
    return sky*(c+warm*(1.3f*powf(sun,14)+8*powf(sun,510)));
  };
  w.paint=[this](const World& world,const Hit& h,float px,Skin& s){
    V3 p=h.p,n=h.n,v=norm(eye-p),base={.44f,.32f,.20f};
    bool day=sky>.2f, moon=!day && power<.4f;
    V3 keyRGB=moon?V3{.53f,.86f,1.6f}:V3{1.52f,.99f,.62f};
    V3 indirect=day?V3{.69f,.93f,1.27f}:V3{.6f,.97f,1.72f};
    V3 shine=v3(1);
    float spec=.014f,gloss=32,wrap=0;
    switch(h.mat){
    case M_ALAB: case M_PLASTER:base={.89f,.73f,.49f};break;
    case M_STONE:case M_ROCK:case M_DARKSTONE:{
      float grain=fbm(p*1.85f,3),pits=gnoise(p*29);
      base=mix(V3{.21f,.145f,.095f},V3{.66f,.52f,.37f},sat(.53f+.82f*grain+.23f*pits));
      if(h.mat==M_STONE){
        float x=fabsf(n.x)>fabsf(n.z)?p.z:p.x,y=fabsf(n.y)>.78f?p.z:p.y;
        float row=(y+.019f*grain+.008f*pits)*2.3f;
        float u=(x+.016f*grain)*1.13f+hf((int)floorf(row),7);
        float joint=min(.5f-fabsf(fract(row)-.5f),2*(.5f-fabsf(fract(u)-.5f)));
        float stone=hf((int)floorf(row),(int)floorf(u));
        base=base*mix(1.f,(.73f+.48f*stone)*(.36f+.64f*smooth(0,.052f,joint)),smooth(.32f,.024f,px));
      }else base=base*(h.mat==M_ROCK?.85f:.36f);
      break;}
    case M_SOIL:case M_SAND:{
      float grain=fbm(p*1.84f,3)+.52f*gnoise(p*47);
      base=V3{.55f,.33f,.16f}*(1+.6f*grain);
      if(h.mat==M_SAND)base=V3{.81f,.56f,.31f}*(.87f+.43f*grain+.23f*gnoise(p*215));
      else if(p.z<-25 && fabsf(p.x-lane(p.z))>halfRoad(p.z))
        base=mix(V3{.05f,.126f,.038f},V3{.37f,.31f,.093f},sat(.48f+fbm(p*.18f,3)+grain*.42f));
      break;}
    case M_TILE:base=mix(V3{.058f,.31f,.235f},V3{.98f,.62f,.20f},sat(.56f+2.8f*p.z+.56f*fbm(p*5,4)));break;
    case M_WATER:base=V3{.012f,.104f,.208f}*(1+.48f*fbm(p*7,3));spec=.8f;break;
    case M_PALM:case M_GRASS:case M_LEAF:base={.108f,.29f,.045f};wrap=.22f;break;
    case M_WOOD:case M_BARK:base=V3{.255f,.102f,.038f}*(.87f+.7f*fbm(p*V3{21,2,28},3));break;
    case M_BLACK:case M_STRAND:base={.024f,.016f,.014f};break;
    case M_CAMEL:base={.245f,.075f,.033f};spec=.095f;break;
    case M_HAIR:base=V3{.84f,.47f,.185f}*(1+.29f*fbm(h.po*112,2));wrap=.18f;break;
    case M_SILK:case M_VELVET:base={.51f,.017f,.036f};break;
    case M_FACE:case M_EYE:case M_TOOTH:
      personSkin(h,px,s);base=s.col;wrap=.16f;spec=h.mat==M_EYE?.63f:.043f;break;
    case M_PICTURE:{
      static const Tex iris=Tex::load("assets/faces/iris.jpg",true,3,false);
      float c[3];iris.read(.5f+.48f*h.po.x,.5f-.48f*h.po.y,0,.5f,c);
      base=V3{c[0],c[1],c[2]}*V3{1.25f,.61f,.23f};spec=.32f;break;}
    case M_HAND:case M_SKIN:
      base=V3{.65f,.29f,.157f}*(1+.12f*fbm(h.po*155,3));spec=.05f;wrap=.17f;break;
    case M_CLOTH:base={.043f,.255f,.30f};break;
    case M_CLOTH2:base={.71f,.135f,.032f};break;
    case M_LINEN:base={.87f,.72f,.52f};wrap=.1f;break;
    case M_METAL:case M_STEEL:case M_SILVER:case M_BRONZE:case M_GOLD:{
      bool gold=h.mat==M_GOLD||h.mat==M_BRONZE;
      shine=gold?V3{1.55f,.82f,.20f}:V3{.82f,.94f,1.13f};
      float band=dot(n,v)*2*n.y-v.y;
      base=shine*((h.mat==M_GOLD||h.mat==M_SILVER)?.69f:.143f)*
        (.38f+.86f*smooth(-.12f,.22f,band)+.65f*powf(sat(-band),6)+.18f*gnoise(h.po*84));
      spec=1.7f;gloss=65;break;}
    case M_GLASS:{
      float f=fabsf(sinf(dot(n,{9,15,12})));
      base=mix(V3{.032f,.105f,.23f},V3{1.25f,2.3f,2.78f},powf(f,5));spec=4;break;}
    case M_SNOW:s.glow={.42f,.84f,1.57f};return;
    case M_FLAME:s.glow={11,2.15f,.19f};return;
    }
    float rim=powf(1-sat(dot(n,v)),3);
    V3 l=indirect*fill*(base*(.84f+.36f*n.y)+shine*(.23f+spec*.41f)*rim);
    float nd=sat((dot(n,key)+wrap)/(1+wrap));
    if(nd>0&&!world.blocked(p+h.ng*(.00013f+.00006f*h.t),key,2000,.5f))
      l+=keyRGB*power*(base*nd+shine*spec*powf(sat(dot(n,norm(key+v))),gloss));
    for(auto& lamp:world.lamps){
      V3 d=lamp.p-p,b=norm(d);
      V3 tint=day?V3{1.31f,.96f,.75f}:V3{1.76f,.82f,.31f};
      l+=tint*(base*sat((dot(b,n)+wrap)/(1+wrap))+shine*spec*powf(sat(dot(n,norm(v+b))),gloss))
         *(lamp.col.x/(dot(d,d)+lamp.r*lamp.r));
    }
    s.col=base;s.glow=l;
  };
}

// Shared crowd mesh, so the 6,000 figures in the camp use a single BVH.
void soldier(Xf x,int cloth){
  put(model("camp-tunic-"+std::to_string(cloth),[=]{
    Mesh m;
    auto ell=[&](Xf at,V3 r,int mat){
      m.join(ball(10,7,[](V3){return 1.f;},mat),at*Sc(r.x,r.y,r.z));
    };
    ell(Tr(0,1.22f,0),{.204f,.29f,.132f},cloth);
    ell(Tr(0,1.57f,0),{.093f,.126f,.115f},M_SKIN);
    ell(Tr(0,1.66f,-.012f),{.119f,.084f,.129f},M_STEEL);
    ell(Tr(0,1.67f,-.012f),{.123f,.014f,.132f},M_BRONZE);
    ell(Tr(0,1.477f,.047f),{.084f,.082f,.066f},M_BLACK);
    ell(Tr(0,1.42f,0),{.21f,.063f,.113f},cloth);
    ell(Tr(0,1.044f,0),{.171f,.057f,.131f},M_WOOD);
    m.join(turned({{.225f,.61f,1},{.157f,1.04f,1}},14,cloth),Sc(1,1,.77f));
    for(int i:{-1,1}){
      ell(Tr(i*.112f,.52f,0)*Rz(.04f*i),{.074f,.34f,.089f},M_DARKSTONE);
      ell(Tr(i*.123f,.21f,0),{.055f,.2f,.067f},M_WOOD);
      ell(Tr(i*.123f,.059f,.04f),{.061f,.05f,.117f},M_BLACK);
      ell(Tr(i*.209f,1.27f,0)*Rz(i*.21f),{.069f,.19f,.078f},cloth);
      ell(Tr(i*.235f,1.06f,.087f)*Rx(-.94f),{.052f,.142f,.052f},cloth);
      ell(Tr(i*.229f,.994f,.192f),{.049f,.054f,.064f},M_SKIN);
    }
    return m;
  }),x);
}
void detailedGate(){
  for(int side:{-1,1}){
    for(int k=0;k<3;k++){
      cube(Tr(side*(4.34f+.21f*k),6,2.32f),{.09f,6,.17f},k==1?M_STONE:M_ALAB);
      cube(Tr(0,12+.21f*k,2.32f),{4.43f+.21f*k,.096f,.17f},k==1?M_STONE:M_ALAB);
    }
    for(int k=0;k<4;k++){
      cube(Tr(side*7.48f,2+3.74f*k,2.234f),{1.67f,1.57f,.09f},M_STONE);
      cube(Tr(side*7.48f,2+3.74f*k,2.34f),{1.48f,1.39f,.09f},M_PLASTER);
      cube(Tr(side*7.48f,2+3.74f*k,2.46f),{.48f,.76f,.09f},M_DARKSTONE);
    }
    for(int k=0;k<13;k++){
      float x=side*(.27f+k*.54f);
      cube(Tr(x,16.21f,2.26f),{.11f,.71f,.12f},M_DARKSTONE);
    }
    for(int k=0;k<23;k++){
      float a=k/22.f*1.337f;
      cube(Tr(side*(3.68f*cosf(a)-.85f),4.42f+3.68f*sinf(a),2.28f)*Rz(side*a),
           {.144f,.115f,.16f},k%2?M_ALAB:M_STONE);
    }
    cube(Tr(side*2.83f,2.21f,2.28f),{.14f,2.21f,.16f},M_STONE);
    for(int k=0;k<9;k++)put(model("fort-palm",[]{return City::palm(3);}),
        Tr(side*(14+4*hf(k)),0,3+k*6)*Ry(k)*Sc(.82f+.56f*hf(k,8)));
  }
  for(int k=0;k<3;k++)cube(Tr(0,17.64f+.23f*k,2.39f),{10.52f,.12f,.24f+.14f*k},k==1?M_STONE:M_ALAB);
  for(int k=-8;k<=8;k++)cube(Tr(k*1.2f,19,2.1f),{.42f,.76f,.42f},M_STONE);
}
