// tiny ortho rasteriser for tree baking: tris with uv+normal, alpha-tested, z-buffered. gcc -O3 -march=native -shared -fPIC
#include <math.h>
#include <string.h>
typedef unsigned char u8;
// P: nv*3 already in view space (x right,y up px coords; z toward viewer), N: normals in object space, UV
void raster(const float*P,const float*N,const float*UV,const unsigned*I,long nt,const u8*tex,int tw,int th,int W,int H,float*zb,float*col,float*nor){
  for(long t=0;t<nt;t++){unsigned a=I[t*3],b=I[t*3+1],c=I[t*3+2];const float*A=P+a*3,*B=P+b*3,*C=P+c*3;
    float x0=fminf(A[0],fminf(B[0],C[0])),x1=fmaxf(A[0],fmaxf(B[0],C[0])),y0=fminf(A[1],fminf(B[1],C[1])),y1=fmaxf(A[1],fmaxf(B[1],C[1]));
    int ix0=(int)ceilf(x0-.5f),ix1=(int)floorf(x1-.5f),iy0=(int)ceilf(y0-.5f),iy1=(int)floorf(y1-.5f);if(ix0<0)ix0=0;if(iy0<0)iy0=0;if(ix1>=W)ix1=W-1;if(iy1>=H)iy1=H-1;if(ix0>ix1||iy0>iy1)continue;
    float d=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1]);if(fabsf(d)<1e-9f)continue;float id=1/d;
    for(int y=iy0;y<=iy1;y++)for(int x=ix0;x<=ix1;x++){float px=x+.5f,py=y+.5f;float w1=((px-A[0])*(C[1]-A[1])-(C[0]-A[0])*(py-A[1]))*id,w2=((B[0]-A[0])*(py-A[1])-(px-A[0])*(B[1]-A[1]))*id,w0=1-w1-w2;if(w0<0||w1<0||w2<0)continue;
      float z=w0*A[2]+w1*B[2]+w2*C[2];long o=(long)y*W+x;if(z<=zb[o])continue;
      float u=w0*UV[a*2]+w1*UV[b*2]+w2*UV[c*2],v=w0*UV[a*2+1]+w1*UV[b*2+1]+w2*UV[c*2+1];u-=floorf(u);v-=floorf(v);int tx=(int)(u*tw),ty=(int)(v*th);if(tx>=tw)tx=tw-1;if(ty>=th)ty=th-1;const u8*T=tex+((long)ty*tw+tx)*4;if(T[3]<100)continue;
      zb[o]=z;for(int k=0;k<3;k++){col[o*3+k]=T[k];nor[o*3+k]=w0*N[a*3+k]+w1*N[b*3+k]+w2*N[c*3+k];}}}
}
