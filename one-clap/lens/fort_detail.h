// Optional G1 landscape study. The supplied Fort still owns the shot, actors and light direction.
#pragma once
#include "fort.h"
#include "flora.h"

struct FortDetail : Fort {
  float seconds = 0;

  // The upper footpath bends around granite outcrops, then narrows into stairs.
  static float lane(float z) {
    float turn = smooth(-424,-540,z) * smooth(-880,-810,z);
    return road(z)+turn*(6.5f*sinf(.046f*z)+2.6f*sinf(.086f*z));
  }
  static float halfRoad(float z) {
    return 2.65f+.35f*sinf(.1f*z)-.74f*smooth(-390,-570,z);
  }

  // Find the two existing contour crossings rather than guessing their heights.
  static Mesh ascent() {
    Mesh m;
    for (int i=0;i<810;++i) {
      const float z=-512-i*.44f, x=lane(z), r=halfRoad(z);
      const float y=groundY(x,z-.24f)+.076f;
      const float skew=lane(z-.22f)-x;
      Xf step=Tr(x,y,z);
      step.Z.x=-skew/.22f;
      for(int j=0;j<3;++j) {
        auto p=step*Tr((j-1)*2*r/3,-.24f+.027f*hf(i,j),0);
        boxInto(m,p,{r/3-.008f,.24f,.218f},M_DARKSTONE,70+110*hf(i+29,j));
      }
      for (int side : {-1,1}) if(i%2 && hf(i/12,side)>.14f) {
        float height=.26f+.13f*hf(i/18,side);
        boxInto(m,step*Tr(side*(r+.16f),height-.57f,0),{.18f,.57f,.432f},M_STONE);
      }
    }
    for (float h : {38.f,84.f}) {
      float lo=-880, hi=-455;
      for (int i=0;i<20;++i) {
        const float z=(lo+hi)*.5f;
        (hill(lane(z),z)>h ? lo:hi)=z;
      }
      const float z=hi+6, x=lane(z), y=groundY(x,z);
      Xf gate=Tr(x,y,z);
      auto block=[&](V3 c,V3 half,int mat){boxInto(m,gate*Tr(c),half,mat);};
      block({0,3.1f,-4.2f},{7.1f,7.0f,3.25f},M_STONE);
      block({0,3.0f,-.76f},{2.36f,3.35f,.2f},M_WOOD);
      for(int s : {-1,1}) {
        block({s*4.73f,3.2f,-.27f},{2.37f,6.82f,1.02f},M_STONE);
        block({s*2.47f,2.14f,.65f},{.16f,2.43f,.27f},M_ALAB);
        block({s*5.39f,7.16f,.76f},{.38f,.71f,.08f},M_BLACK);
      }
      // Thick arch above the recessed timber gate.
      m.join(sheet(48,3,[](float u,float v) {
        const float a=PI*u;
        return V3{2.36f*cosf(a),4.48f+2.64f*sinf(a),.76f-v*1.4f};
      },[](V3,V3){return M_STONE;}), gate);
      m.join(sheet(48,4,[](float u,float v) {
        float a=PI*u;
        return V3{2.36f*cosf(a),mix(4.48f+2.64f*sinf(a),10.1f,v),.76f};
      },[](V3,V3){return M_STONE;}),gate);
      m.join(sheet(48,4,[](float u,float v) {
        float a=PI*u;
        return V3{(2.32f+v*.35f)*cosf(a),4.48f+(2.64f+.35f*v)*sinf(a),.90f};
      },[](V3,V3){return M_ALAB;}),gate);
      block({0,10.2f,-3.2f},{7.55f,.22f,4.4f},M_ALAB);
      for(int j=-4;j<=4;++j) block({j*1.63f,10.96f,.58f},{.54f,.54f,.47f},M_STONE);
    }
    return m;
  }

  // More fractured rock away from the path. Leave the foundations and summit level.
  static float groundY(float x, float z) {
    const float base = hill(x, z);
    if (z > -22) return -.045f;
    const float verge = smooth(3, 13, fabsf(x - lane(z)));
    const float terraces = smooth(2, 10, min(fabsf(base - 38), fabsf(base - 84)));
    const float slope = smooth(4, 44, base) * smooth(117, 105, base) * terraces;
    const V3 p{x * .038f, 2.1f, z * .038f};
    const float folds = .34f - fabsf(fbm(p, 5) + .36f * gnoise(p * .46f));
    float rise = (folds * 10 + 2.6f * fbm(p * 2.5f, 3)) * slope;
    rise += (.85f + 2.6f * smooth(60, 200, fabsf(x))) * fbm(p * .65f, 4);
    return mix(-.045f, base + verge * rise * smooth(118, 114, base) * terraces, smooth(-22, -40, z));
  }

  // Keep a stationary mesh for the entire ride so the fractured ridges don't swim.
  static Mesh relief() {
    return sheet(920, 1500, [](float u, float v) {
      float x = (gather(u, .5f, 48) - .5f) * 2200, z = -1350 + 1500 * v;
      return V3{x, groundY(x, z), z};
    }, [](V3, V3 n) { return n.y < .85f ? M_ROCK : M_SOIL; });
  }

  // Each broad leaf from grow() has a pair of triangles from stem to tip.
  // Cut the outline with the same binary alpha test for camera, bounce and shadow rays.
  static void leafMask(const RTCFilterFunctionNArguments* args) {
    const auto& mesh = *static_cast<const Mesh*>(args->geometryUserPtr);
    const unsigned n = args->N;
    for (unsigned i = 0; i < n; ++i) if (args->valid[i]) {
      const uint32_t p = RTCHitN_primID(args->hit,n,i) * 3;
      if (mesh.mat[mesh.idx[p]] != M_LEAF) continue;
      const float u = RTCHitN_u(args->hit,n,i), v = RTCHitN_v(args->hit,n,i);
      const bool left = mesh.idx[p+1] == mesh.idx[p] + 1;
      const float along = left ? v + .5f*u : u + .5f*v, width = left ? u : v;
      const float edge = sinf(PI * along) * (.76f + .07f*sinf(along * 43 + mesh.idx[p] % 11));
      if (width > edge) args->valid[i] = 0;
    }
  }

  Model& canopy(int k) {
    string key = "deccan-tree-" + std::to_string(k);
    bool first = !kept.count(key);
    Model& tree = model(key, [k] {
      Kind a = kindOf(3);
      a.tall = 4.5f; a.trunk = .145f; a.wander = .4f; a.bare = .25f;
      a.kids[0] = 10; a.kids[1] = 6; a.kids[2] = 5;
      a.leaf = .21f; a.leaves = 25; a.angle[0] = 72; a.wide = .60f;
      a.ratio[0] = .77f; a.flat = k%2; a.up[1] = .12f;
      return grow(740+k,a).full;
    });
    if (first) {
      auto geo = rtcGetGeometry(tree.sc,0);
      rtcSetGeometryUserData(geo, &tree.m);
      rtcSetGeometryIntersectFilterFunction(geo,leafMask);
      rtcSetGeometryOccludedFilterFunction(geo,leafMask);
      rtcCommitGeometry(geo);
      rtcCommitScene(tree.sc);
    }
    return tree;
  }

  // Sheet joints and exfoliation give the granite its broken, stacked silhouette.
  static Mesh tor(int k) {
    return ball(56,38,[k](V3 d) {
      const V3 p = d + hv(k,99)*28;
      const float faceted = powf(powf(fabsf(d.x),4)+powf(fabsf(d.y),4)+powf(fabsf(d.z),4),-.25f);
      const float split = fabsf(d.y + .16f*d.x + .12f*d.z + .24f - hf(k,11)*.56f);
      return faceted * (.95f + .22f*fbm(p*1.7f,4) + .045f*gnoise(p*15)
                         - .13f*smooth(.09f,.005f,split));
    },M_ROCK);
  }

  void terrain() {
    const Model* old = kept.at("ground").get();
    const Model* bushes[4];
    for (int i=0; i<4; ++i) bushes[i] = kept.at("bush"+std::to_string(i)).get();
    auto& items = w.things;
    items.erase(std::remove_if(items.begin(),items.end(),[&](const Thing& q) {
      if (q.g==old) return true;
      for (auto* b : bushes) if (q.g==b) return true;
      return false;
    }), items.end());
    for (int i=0; i<5; ++i) {
      auto* rock = kept.at("rock"+std::to_string(i)).get();
      Model& stone = model("tor-"+std::to_string(i),[i]{return tor(i);});
      for (auto& q : items) if (q.g==rock) {
        const V3 h=hv(q.seed,47), p=q.b.T;
        const float r=min(len(q.b.X),max(.26f,(fabsf(p.x-lane(p.z))-2.8f)*.49f));
        q.g=&stone;
        q.a=q.b=Tr(p.x,groundY(p.x,p.z)-.06f*r,p.z)*Ry(h.x*TAU)*Rz(.38f*(h.y-.5f))
                  *Sc(r*(1.1f+h.z*.7f),r*(.55f+.45f*h.x),r);
      }
    }
    if (!kept.count("deccan")) fresh("deccan",relief());
    put(*kept.at("deccan"),Xf{});
    for (int i=0; i<200; ++i) {
      const V3 a=hv(i,642), b=hv(i,99);
      const float z=-475-a.x*383, x=lane(z)+(11+220*a.y)*(i%2 ? 1:-1);
      const float y=groundY(x,z), r=2.5f+7*b.y;
      if (fabsf(y-38)<11 || fabsf(y-84)<11 || y>104) continue;
      for (int j=0; j<3; ++j) {
        const float scale=r*(1-.19f*j);
        put(*kept.at("tor-"+std::to_string((i+j)%5)),
            Tr(x+j*r*(b.z-.5f),y+r*(j*.57f-.2f),z)*Ry(a.z*TAU+b.x*j*.2f)
              *Rz(.21f*(a.x-.5f))*Sc(1.5f*scale,.54f*scale,scale),0,i*3+j);
      }
    }
  }

  void plants() {
    Model* trees[4];
    for(int i=0;i<4;++i) trees[i]=&canopy(i);
    auto tree = [&](float x,float z,float k,int i) {
      put(*trees[hu(i)%4],Tr(x,groundY(x,z)-.14f*k,z)*Ry(hf(i,9)*TAU)
          *Sc(k,k*(.85f+.3f*hf(i,7)),k),0,i);
    };
    for (int i=0;i<2150;++i) {
      const V3 a=hv(i,734), b=hv(i,522);
      const float z=-62-800*a.x, x=lane(z)+(i%2?1:-1)*(9+340*a.y*a.y);
      const float y=hill(x,z);
      if (fabsf(y-38)<7 || fabsf(y-84)<7 || y>100 || (z>-400 && fabsf(x-lane(z))<27)) continue;
      if (gnoise({x*.018f,5,z*.018f}) < -.15f) continue;
      tree(x,z,(.36f+1.15f*b.x)*mix(1.f,.55f,smooth(10,65,y)),i);
    }
    tree(-6.9f,-32,1.06f,7101); tree(7.2f,-43,1.25f,7102);
    tree(-8.5f,-58,1.42f,7103); tree(10,-74,1.12f,7104);
    Model* clump[6];
    for(int j=0;j<6;++j) clump[j]=&model("meadow-"+std::to_string(j),[j] {
      if (j<4) return tuft(53+j,38,.39f,.20f,.016f);
      Mesh m=bloom(83+j,6,.51f,.052f);
      for (auto& mat : m.mat) if (mat==M_LEAF) mat=M_PETAL;
      return m;
    });
    for(int i=0;i<15500;++i) {
      const V3 a=hv(i,341), b=hv(i,684);
      const float z=-21.2f-575*a.x*a.x*a.x;
      const float width=halfRoad(z)+.06f;
      const float x=lane(z)+(i%2?1:-1)*(width+(5-.003f*z)*a.y*a.y+45*powf(a.y,9));
      const float patch=gnoise({x*.48f,2,z*.48f});
      if (patch<-.24f || (z>-36 && fabsf(x)>6)) continue;
      const float size=(.42f+b.x+.52f*patch)*(1+smooth(-58,-300,z));
      const int type = b.z<.08f && patch>0 ? 4+i%2 : i%4;
      put(*clump[type],Tr(x,groundY(x,z)-.023f,z)*Ry(b.y*TAU)*Sc(size),0,i);
    }
  }

  // Narrow projecting fillets follow the actual pointed opening of each arch.
  static Mesh surrounds() {
    Mesh m;
    for(int k=0;k<4;++k) {
      const float w=5-.95f*k, z=-15.4f-1.35f*k+(k==0?-.20f:.65f);
      const float spring=(1.72f-1.18f)*w, r=w*1.30f;
      for(int side : {-1,1}) {
        auto edge=[&](float t,float offset,float depth) {
          float bend=max(0.f,2*t-1)*acosf((r-w)/(r+offset));
          return V3{side*(w-r+(r+offset)*cosf(bend)),
                    spring*min(1.f,2*t)+(r+offset)*sinf(bend),z+depth};
        };
        // Depth and width of the lime moulding in metres.
        const float rim[][2]={{.012f,-.055f},{.018f,.038f},{.05f,.072f},{.07f,.066f},
          {.083f,.03f},{.19f,.03f},{.205f,.061f},{.232f,.064f},{.25f,.02f},{.268f,-.04f}};
        m.join(sheet(100,9,[&](float u,float v){
          const auto& q=rim[lroundf(v*9)];
          V3 p=edge(u,q[0],q[1]);
          p.z+=.005f*gnoise(p*7);
          return p;
        },[](V3,V3){return M_ALAB;}));
        boxInto(m,Tr(side*(w+.127f),spring,z-.01f),{.17f,.043f,.115f},M_ALAB);
      }
    }
    return m;
  }

  // Rainwater only shows where worn flagstones dip below the water plane.
  static float joint(float x,float z,float width,float depth) {
    const float u=fract(x/width+.5f*((int)floorf(z/depth)&1)), v=fract(z/depth);
    return min(min(u,1-u)*width,min(v,1-v)*depth);
  }
  static Mesh paving() {
    Mesh m=sheet(640,800,[](float u,float v) {
      float x=(u-.5f)*12.8f,z=-24+v*19;
      const V3 p{x,1,z};
      float seam=joint(x,z,1.13f,.72f);
      float dip=fbm(p*.62f,4)+.13f*gnoise(p*5.2f);
      float y=.058f+.037f*dip-.014f*smooth(.036f,.003f,seam)+.002f*gnoise(p*13);
      return V3{x,y-.11f*smooth(-21,-24,z),z};
    },[](V3,V3){return M_TILE;});
    boxInto(m,Tr(0,.040f,-16.05f),{2.45f,.009f,4.95f},M_WATER);
    return m;
  }

  // Small flat-roofed houses sit in clusters along the approach. Doors face the lane.
  static Mesh house(int k) {
    Mesh m;
    const float a=2.3f+hf(k,31)*1.6f, b=2.7f+hf(k,17)*1.3f, h=3.1f+.4f*hf(k,83);
    auto block=[&](V3 p,V3 r,int mat){boxInto(m,Tr(p),r,mat);};
    block({0,h*.5f-.8f,0},{a,h*.5f+.8f,b},M_PLASTER);
    block({0,.20f,0},{a+.12f,.29f,b+.12f},M_STONE);
    block({0,h,0},{a+.26f,.115f,b+.25f},M_STONE);
    for(int j : {-1,1}) {
      block({j*(a-.08f),h+.29f,0},{.1f,.26f,b},M_PLASTER);
      block({0,h+.29f,j*(b-.08f)},{a,.26f,.1f},M_PLASTER);
      for (int l : {-1,1}) {
        block({j*a,1.8f,l*b*.63f},{.04f,.51f,.39f},M_BLACK);
        block({j*a,2.38f,l*b*.63f},{.30f,.053f,.55f},M_WOOD);
        block({l*a*.55f,1.78f,j*b},{.38f,.48f,.04f},M_BLACK);
        block({l*a*.55f,2.31f,j*b},{.54f,.05f,.34f},M_WOOD);
      }
    }
    block({a+.06f,1.21f,0},{.10f,1.18f,.57f},M_WOOD);
    for(int j : {-1,1}) block({a+1.8f,1.13f,j*1.6f},{.055f,1.25f,.055f},M_WOOD);
    boxInto(m,Tr(a+.96f,2.54f,0)*Rz(-.17f),{1.12f,.033f,1.78f},M_CLOTH2);
    if (k%3==0) {
      block({-.7f,h+1.28f,0},{a-.9f,1.28f,b-.9f},M_PLASTER);
      block({-.7f,h+2.63f,0},{a-.70f,.085f,b-.69f},M_STONE);
      block({a-1.56f,h+1.36f,0},{.09f,.56f,.47f},M_BLACK);
    }
    return m;
  }

  void approach() {
    for(int i=0;i<35;++i) for(int side : {-1,1}) {
      const int seed=2*i+(side>0);
      const V3 h=hv(seed,23);
      const float z=-64-i*11-h.x*2;
      if (h.z<.28f) continue;
      for(int row=0;row<3;++row) {
        if (hf(seed,row+27)<.25f) continue;
        float x=lane(z)+side*(13+row*13+h.y*4);
        const int k=hu(seed,row)%8;
        auto& modelHouse=model("courtyard-"+std::to_string(k),[k]{return house(k);});
        put(modelHouse,Tr(x,groundY(x,z),z)*Ry((side>0?PI:0)+.21f*(h.x-.5f))*Sc(.90f+.22f*h.z),0,3*seed+row);
      }
    }
    // Irregular rubble and chips along both shoulders of the worn path.
    for(int i=0;i<3000;++i) {
      const V3 h=hv(i,72);
      const float z=-22-h.x*h.x*320;
      const float x=lane(z)+(i%2?1:-1)*(halfRoad(z)-.32f+2.75f*h.y);
      const float r=.04f+.45f*powf(h.z,5);
      put(*kept.at("tor-"+std::to_string(i%5)),
          Tr(x,groundY(x,z),z)*Ry(7*h.x)*Sc(r,.64f*r,r),0,i);
    }
  }

  void pennants(float t) {
    auto& staff=model("signal-pole",[]{
      Mesh m; boxInto(m,Tr(0,3,0),{.055f,3,.055f},M_WOOD); return m;
    });
    for(int i=0;i<3;++i) {
      const float x=i==0 ? 0 : i==1 ? -3.9f : 3.9f;
      const V3 foot=i==0 ? V3{0,TOP+12,-900} : V3{x,groundY(x,-30),-30};
      const Xf tr=Tr(foot)*Sc(i==0?1.6f:.85f);
      put(staff,tr);
      Mesh cloth=sheet(35,12,[&](float u,float v) {
        float a=8*u-5*t+i;
        return V3{.025f+u*(2.1f-.46f*sin(v*PI)),5.96f-v*(1.24f-.35f*u)-.19f*u+.11f*u*sinf(a),
                  .28f*u*sinf(a+v)+.13f*u*sinf(1.7f*a-.34f*v)+.25f*u};
      },[](V3,V3){return M_SILK;});
      put(fresh("signal-"+std::to_string(i),std::move(cloth)),tr,51);
    }
  }

  static void finishStone(const Hit& h, float size, Skin& s) {
    const V3 p=h.p;
    const float macro = fbm(p*.28f,4);
    const float jointNoise=fbm(p*2.1f,3);
    const float grain=smooth(.24f,.004f,size);
    const float vein=stuff::vein({p.x*.75f,p.y*1.7f+p.x*.23f,p.z*.52f},16);
    const float stain=fbm(p*V3{1.15f,.12f,1.15f},4);
    float moss=0;
    if(h.mat==M_ROCK) {
      s.col=mix(hex(0x62594F),hex(0xB8A48B),sat(.49f+macro+.42f*jointNoise));
      s.col*=1-.42f*vein-.36f*stain;
      moss=smooth(.12f,.47f,macro+.55f*jointNoise+.14f*h.n.y-.16f*(p.y/118));
    } else if(h.mat==M_TILE) {
      const float j=joint(p.x,p.z,1.13f,.72f);
      float variation=hf(cell3(floorf(p.x/1.13f+.5f*((int)floorf(p.z/.72f)&1)),0,floorf(p.z/.72f)));
      s.col=mix(hex(0x695E4D),hex(0xB7AB90),sat(.30f+variation*.45f+jointNoise*.48f));
      s.col*=mix(.30f,1.f,smooth(.003f,.019f,j));
      s.coat=.66f*smooth(.057f,.049f,p.y); s.shine=.15f;
      moss=.74f*smooth(.10f,.015f,j)*smooth(1.1f,2,fabsf(p.x));
    } else {
      const bool lime=h.mat==M_PLASTER || h.mat==M_ALAB;
      if (h.mat==M_ALAB) s.col=hex(0xE9D7AA);
      float worn=smooth(.1f,.49f,.5f*macro+.58f*jointNoise+stain);
      s.col*=mix(lime?1.19f:.92f,lime?.91f:.65f,worn);
      if(!lime) s.col*=mix(.74f,1.09f,smooth(-.32f,.32f,macro));
      s.col*=1-.13f*stain-.11f*vein*grain;
      moss=smooth(1.1f,.03f,p.y)*smooth(-.3f,.3f,stain+jointNoise);
    }
    s.col=mix(s.col,hex(0x545930)*(.81f+.8f*jointNoise),moss*.83f);
    s.rough=.89f;
    if(grain>0) {
      s.col*=1+grain*.38f*gnoise(p*25);
      s.n=stuff::rough(p*12,h.n,.12f,grain*.22f,[](V3 v){return fbm(v,3);});
    }
  }

  void build() override {
    Fort::build();
    const auto base=w.paint;
    w.paint=[this,base](const World& world,const Hit& h,float size,Skin& s) {
      V3 p=h.p;
      if(h.mat==M_WATER) {
        waterSkin(h,size,seconds,.13f,0,s,hex(0x302C22));
        s.shine=.041f;
        return;
      }
      if(h.mat==M_GRASS || h.mat==M_LEAF) {
        const float tone=sat(h.tone*.82f+.32f*hf(h.th->seed,3));
        s.col=h.mat==M_LEAF ? mix(hex(0x203422),hex(0x98A946),tone)
                             : mix(hex(0x374722),hex(0xCDAD54),tone);
        s.rough=.86f;
        return;
      }
      if(h.mat==M_PETAL) {
        s.col=mix(hex(0xEBA21B),hex(0xFFF1A8),h.tone);
        s.soft=1.55f;
        s.rough=.65f;
        // Thin petals pass light from the side facing the sun. Check canopy shadows there too.
        const float back=max(0.f,-dot(h.ng,sun));
        if(back>0 && !world.blocked(p+sun*.002f,sun,1e5f,h.time)) s.glow=s.col*(.66f*back);
        return;
      }
      if(h.mat==M_SILK && h.th->skin==51) {
        s.col=h.po.y>5.86f ? hex(0xFFDF87) : hex(0xC08B24);
        s.rough=.77f;
        return;
      }
      if(h.mat==M_DARKSTONE) {
        s.col=mix(hex(0x665F50),hex(0xBCAD92),sat(h.tone+.4f*fbm(p*3,3)));
        s.rough=.91f;
        return;
      }
      if(h.mat==M_SOIL) {
        float d=fabsf(p.x-lane(p.z)), edge=halfRoad(p.z);
        float wash=fbm(p*.081f,4), patch=fbm(p*.4f,4), dust=fbm(p*4,3);
        s.col=mix(hex(0x625030),hex(0x939449),sat(.56f+wash*1.6f+.6f*patch));
        s.col=mix(s.col,hex(0x414A29),smooth(.16f,.65f,patch+wash));
        float paving=smooth(edge+.8f,edge-.65f,d+.84f*patch+.36f*dust);
        float j=joint(p.x,p.z,.89f,.49f);
        const float course=smooth(.12f,.015f,size)*smooth(-310,-500,p.z);
        float track=1-.15f*smooth(.49f,.09f,fabsf(d-1.12f+wash*.5f))+.46f*wash+.55f*patch;
        s.col=mix(s.col,hex(0xB59B77)*(track-.53f*course*smooth(.031f,.003f,j)),paving);
        s.col*=1+.81f*dust+.30f*patch;
        s.rough=.97f;
        if(size<.19f) s.n=stuff::rough(p*5,h.n,.17f,.24f,[](V3 v){return fbm(v,3);});
        return;
      }
      base(world,h,size,s);
      if(h.mat==M_ROCK || h.mat==M_STONE || h.mat==M_TILE || h.mat==M_PLASTER || h.mat==M_ALAB) {
        if (h.mat==M_PLASTER && h.p.y < 30)
          s.col=mix(s.col,hex(0xB69C74),.39f);
        finishStone(h,size,s);
      }
    };
    w.sky=[this](V3 d,bool eye) {
      V3 c=dome(d,{.80f,.78f,.69f},{.095f,.28f,.58f},.38f);
      if (!eye) return c*.42f;
      if (d.y>.015f) {
        V3 p=d*(1.f/(d.y+.055f));
        float f=fbm({p.x*1.35f,4.5f,p.z*2.2f},5);
        c=mix(c,V3{1.36f,1.26f,1.05f},.72f*smooth(.065f,.48f,f)*smooth(.015f,.22f,d.y));
      }
      return c+V3{1,.83f,.52f}*(1.5f*powf(sat(dot(d,sun)),8));
    };
  }

  void show(float t, float shutter, Shot& s) override {
    seconds=t;
    Fort::show(t,shutter,s);
    terrain();
    plants();
    approach();
    put(model("ascent",ascent),Xf{});
    put(model("mouldings",surrounds),Xf{});
    put(model("threshold",paving),Xf{});
    pennants(t);
    w.suns.front().size=.012f;
    w.suns.front().beam=.00026f;
    s.haze.thick=.00032f;
    s.haze.col={.62f,.66f,.69f};
    s.g.exposure=1.16f;
    s.g.contrast=1.35f;
    s.g.colour=1.20f;
    s.g.bloom=.085f;
  }
};
