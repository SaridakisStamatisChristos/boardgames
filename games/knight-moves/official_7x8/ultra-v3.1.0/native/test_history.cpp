#define main knight_cli_main
#include "engine.cpp"
#undef main
#include <cassert>
int main(){const int base[14]={1,2,3,4,5,50,51,52,53,54,3,52,0,0};for(int i=0;i<10001;i++)for(int j=0;j<14;j++)km_history()[i*14+j]=base[j];assert(km_set_history(10001)==0);for(int j=0;j<14;j++)km_input()[j]=base[j];km_input()[13]=1;assert(km_search(1,10000,10000,0)==0);km_input()[12]=1;assert(km_search(1,10000,10000,0)==0);km_input()[0]=16;assert(km_search(1,10000,10000,0)==0);assert(historyCount==10001);return 0;}
