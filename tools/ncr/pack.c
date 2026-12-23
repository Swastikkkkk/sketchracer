// crowns from the canopy height raster: tallest first, no two closer than about half their height
#include <stdlib.h>
#include <math.h>
#include <string.h>
int pack(const unsigned char*a,int w,int h,float res,int*ox,int*oy,unsigned char*oh,int cap){int G=4;int gw=w/G+2,gh=h/G+2;int*head=malloc(sizeof(int)*gw*gh);memset(head,-1,sizeof(int)*gw*gh);int*nx=malloc(sizeof(int)*cap);int n=0;int cnt[84]={0};
 #define KEY(p) ({int v=a[p];if(v>40)v=40;int pk=a[p-1]<=a[p]&&a[p+1]<=a[p]&&a[p-w]<=a[p]&&a[p+w]<=a[p];(pk?0:41)+40-v;})
 for(int y=1;y<h-1;y++)for(int x=1;x<w-1;x++){int p=y*w+x;if(a[p]>=3)cnt[KEY(p)+1]++;}
 for(int i=0;i<83;i++)cnt[i+1]+=cnt[i];int N=cnt[83];int*L=malloc(sizeof(int)*(N+1));
 for(int y=1;y<h-1;y++)for(int x=1;x<w-1;x++){int p=y*w+x;if(a[p]>=3)L[cnt[KEY(p)]++]=p;}
 float D[41];for(int v=0;v<41;v++){float d=.85f*v;if(d<6.2f)d=6.2f;if(d>11.5f)d=11.5f;D[v]=d/res;}
 for(int q=0;q<N&&n<cap;q++){int x=L[q]%w,y=L[q]/w,v=a[L[q]];if(v>40)v=40;float d=D[v];int R=(int)(d/G)+1,cx=x/G,cy=y/G,ok=1;for(int r=0;r<=R&&ok;r++)for(int j=cy-r;j<=cy+r&&ok;j++)for(int i=cx-r;i<=cx+r&&ok;i+=(j==cy-r||j==cy+r||r==0)?1:2*r){if(i<0||j<0||i>=gw||j>=gh)continue;for(int k=head[j*gw+i];k>=0;k=nx[k]){float dx=ox[k]-x,dy=oy[k]-y;if(dx*dx+dy*dy<d*d){ok=0;break;}}}
  if(!ok)continue;ox[n]=x;oy[n]=y;oh[n]=v;nx[n]=head[cy*gw+cx];head[cy*gw+cx]=n;n++;}
 free(L);free(head);free(nx);return n;}
