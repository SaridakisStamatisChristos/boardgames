#define main knight_cli_main
#include "engine.cpp"
#undef main
#include <cassert>
int main(){
 init();const int base[]={1,2,3,4,5,50,51,52,53,54,3,52,0,1};for(int i=0;i<14;i++)input[i]=base[i];auto s=readstate();
 assert(km_search(0,100,100,0)==-1);assert(km_search(1,0,100,0)==-1);assert(km_search(1,100,0,0)==-1);assert(km_search(1,100,100,5)==-1);
 input[10]=0;assert(km_legal()==-1);input[10]=3;
 auto weight=graphWeights[0];for(int w:{-101,101}){graphWeights[0]=w;assert(km_search(1,100,100,0)==-1);}graphWeights[0]=weight;
 km_set_cache(1);assert(km_search(1,10000,1000,0)==0);assert(km_search(1,10000,1000,0)==0&&output[43]);assert(km_search(1,10000,1000,1)==0&&!output[43]);
 for(int mode=0;mode<5;mode++){assert(km_search(1,10000,1000,mode)==0);assert(extensions==((mode==2||mode==3)?2:0));}
 Entry e={s.b[0],s.b[1],meta(s,0),epoch,1,0,0,0};assert(match(e,s,0));auto q=e;q.b0^=bit(10);assert(!match(q,s,0));q=e;q.b1^=bit(10);assert(!match(q,s,0));q=e;q.epoch^=1;assert(!match(q,s,0));q=e;q.meta^=1;assert(!match(q,s,0));
 // The recursive clock must be checked at the documented 256-node boundary,
 // before evaluation or terminal processing. No reliance on wall-clock duration.
 neuralMode=0;historyCount=-1;nodes=255;maxnodes=10000;deadline=0;stopped=0;assert(neg(s,0,-INF,INF,0,0)==0&&stopped&&nodes==256);
}
