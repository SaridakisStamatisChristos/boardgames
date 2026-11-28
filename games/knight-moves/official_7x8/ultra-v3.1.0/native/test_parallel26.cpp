#define main knight_cli_main
#include "engine.cpp"
#undef main
#include <cassert>
#include <algorithm>
#include <iostream>
int main(){const int opening[]={1,2,3,4,5,50,51,52,53,54,3,52,0,1};for(int i=0;i<14;i++)input[i]=historyInput[i]=opening[i];assert(km_set_history(1)==0);km_set_cache(1);int checks=0;
 for(int mode:{0,1,4})for(int d=1;d<=4;d++)for(int parts:{2,3,4,8}){assert(km_search(d,10000,10000000,mode)==0&&!output[6]);int expected=output[1],best=-INF;int root[40],n=gen(readstate(),root);for(int p=0;p<parts;p++){assert(km_search_partition(d,10000,10000000,mode,p,parts,0,-INF)==0&&!output[6]&&output[2]==d);bool belongs=false;for(int i=p;i<n;i+=parts)belongs|=root[i]==output[0];assert(belongs);int score=output[1];best=std::max(best,score);for(int lower:{score-1,score,score+1}){assert(km_search_partition(d,10000,10000000,mode,p,parts,root[p],lower)==0&&!output[6]);if(score>lower)assert(output[1]==score);else assert(output[1]<=lower);checks++;}}assert(best==expected);}
 assert(km_search_partition(3,1000,100,0,0,0,0,-INF)==-1);assert(km_search_partition(3,1000,100,0,-1,2,0,-INF)==-1);assert(km_search_partition(3,1000,100,0,2,2,0,-INF)==-1);assert(km_search_partition(3,1000,100,2,0,2,0,-INF)==-1);assert(km_search_partition(3,1000,100,3,0,2,0,-INF)==-1);assert(km_search_partition(3,1000,100,0,31,32,0,-INF)==-1);assert(km_search_partition(3,1000,100,0,0,2,0,-INF-1)==-1);assert(km_search_partition(3,1000,100,0,0,2,0,MATE+1)==-1);assert(km_search_partition(3,1000,100,0,0,1,0,0)==-1);
 assert(km_search_partition(10,10000,1,0,0,4,0,-INF)==0&&output[6]&&output[2]==0);assert(km_search(3,10000,100000,0)==0&&!output[6]);for(int j=0;j<3;j++)for(int i=0;i<14;i++)historyInput[14*j+i]=opening[i];assert(km_set_history(3)==0);assert(km_search_partition(4,10000,100000,0,0,4,0,-INF)==0&&output[0]==0&&output[1]==0);std::cout<<"PASS: "<<checks<<" exact and fail-low checks, invalid arguments, interruption recovery and root draw\n";
}
