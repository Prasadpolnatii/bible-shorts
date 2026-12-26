#include "shots.h"
#include <filesystem>
int main(int argc,char** argv){
 if(argc<7)return 2;
 clockIn();chart=Tex::load("assets/map/chart.png",false,3,false);
 int W=atoi(argv[3]),H=atoi(argv[4]),start=atoi(argv[5]),end=atoi(argv[6]);
 int samples=W<700?1:W>1500?2:3;
 float cuts[]={M['E'],M['G'],M['I'],M['K'],M['O'],M['Q'],M['S'],duration+2};
 for(int frame=start;frame<=end;frame+=argc>7?atoi(argv[7]):1){
  double begin=now();
  char file[512];snprintf(file,sizeof(file),"%s/%05d.jpg",argv[2],frame);
  if(std::filesystem::exists(file))continue;
  float t=frame/30.f;
  int k=0;while(t>cuts[k]+.42f)k++;
  Shot a,b;a.make(k,t,W>=700);
  float blend=smooth(cuts[k]-.42f,cuts[k]+.42f,t);
  if(blend>0)b.make(k+1,t,W>=700);
  vector<uint8_t> rgb(W*H*3);
  parfor(H,[&](int j){
   for(int i=0;i<W;i++){
    C c{};
    for(int z=0;z<samples;z++){
     float x=(i+(z+.5f)/samples)/W-.5f,y=(j+fract(z*.67f+.51f)-H*.5f)/W;
     float r=sqrtf(x*x+y*y);
     C v=a.draw(x,y);
     if(blend>0){
      float ring=blend*1.45f-.22f-r;
      v=mix(v,b.draw(x,y),smooth(-.21f,.21f,ring))+ice*(.235f*gauss(ring*24));
     }
     c+=v*(1-.53f*sq(r));
    }
    c*=1.f/samples;
    float grain=(hf(i,j,frame)-.5f)*.012f;
    auto pack=[&](float x){return uint8_t(255*sat(grain+1.16f*x/(1+.21f*x)));};
    int p=(j*W+i)*3;rgb[p]=pack(c.x);rgb[p+1]=pack(c.y);rgb[p+2]=pack(c.z);
   }
  },4);
  saveJpeg(file,rgb,W,H,96);printf("%d %.3f\n",frame,now()-begin);fflush(stdout);
 }
}
