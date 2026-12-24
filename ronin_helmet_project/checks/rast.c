#include <math.h>
#include <stdlib.h>
// orthographic z-buffer. V: n*3 already in camera space (x right, y up, z toward viewer), N per-corner normals (3*nt*3)
void rast(const float*P,const float*N,const int*C,long nt,int W,int H,float*zb,float*nb,int*cb){
  for(long t=0;t<nt;t++){const float*a=P+9*t,*b=a+3,*c=a+6;
    float d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]); if(fabsf(d)<1e-12)continue;
    int x0=(int)fmaxf(0,ceilf(fminf(a[0],fminf(b[0],c[0]))-.5f)),x1=(int)fminf(W-1,floorf(fmaxf(a[0],fmaxf(b[0],c[0]))-.5f));
    int y0=(int)fmaxf(0,ceilf(fminf(a[1],fminf(b[1],c[1]))-.5f)),y1=(int)fminf(H-1,floorf(fmaxf(a[1],fmaxf(b[1],c[1]))-.5f));
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;
      float u=((b[1]-c[1])*(px-c[0])+(c[0]-b[0])*(py-c[1]))/d,v=((c[1]-a[1])*(px-c[0])+(a[0]-c[0])*(py-c[1]))/d,w=1-u-v;
      if(u<-1e-4f||v<-1e-4f||w<-1e-4f)continue; float z=u*a[2]+v*b[2]+w*c[2]; long i=(long)y*W+x;
      if(z>zb[i]){zb[i]=z;cb[i]=C[t];for(int k=0;k<3;k++)nb[3*i+k]=u*N[9*t+k]+v*N[9*t+3+k]+w*N[9*t+6+k];}}}}
