#include <math.h>
// mean depth of each 2x2 block (0 where empty)
void down(const float*z,const int*c,int W,int H,float bgz,float*o){for(int y=0;y<H/2;y++)for(int x=0;x<W/2;x++){float s=0;for(int k=0;k<4;k++){long i=(long)(2*y+(k>>1))*W+2*x+(k&1);s+=c[i]>=0?z[i]:bgz;}o[(long)y*(W/2)+x]=s/4;}}
static float lam(const float*n,float a,float b,float c){float l=(n[0]*a+n[1]*b+n[2]*c)/sqrtf(a*a+b*b+c*c);return l>0?l:0;}
void shade(const float*nb,const int*cb,const float*ao,const float*ao2,const float*col,const float*bg,int W,int H,float*out){
 for(int y=0;y<H/2;y++)for(int x=0;x<W/2;x++){long o=(long)y*(W/2)+x;float r[3]={0,0,0},m=(1-.45f*ao[o])*(1-.35f*ao2[o]);
  for(int k=0;k<4;k++){long i=(long)(2*y+(k>>1))*W+2*x+(k&1);if(cb[i]<0){for(int q=0;q<3;q++)r[q]+=bg[q];continue;}
   float n[3]={nb[3*i],nb[3*i+1],nb[3*i+2]},l=sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-9f;if(n[2]<0)l=-l;for(int q=0;q<3;q++)n[q]/=l;
   float s=.28f+.50f*lam(n,-.45f,.75f,.6f)+.24f*lam(n,.8f,.1f,.55f)+.10f*lam(n,0,-.8f,.4f),p=powf(lam(n,-.25f,.45f,.86f),28)*.16f;
   for(int q=0;q<3;q++){float v=col[3*cb[i]+q]*s*m+255*p;r[q]+=v>255?255:v;}}
  for(int q=0;q<3;q++)out[3*o+q]=r[q]/4;}}
