#define main original_main
#include "engine.cpp"
#undef main
#include <cstdint>
#include <cstring>
extern "C" int LLVMFuzzerTestOneInput(const uint8_t* d,size_t n){
 if(n<18)return 0;int* p=km_input();
 // Most inputs are valid positions; other inputs probe rejection.
 if(d[0]&1){int squares[56];for(int i=0;i<56;i++)squares[i]=i;for(int i=0;i<10;i++){int j=i+d[i+1]%(56-i);int t=squares[i];squares[i]=squares[j];squares[j]=t;p[i]=squares[i];}p[10]=p[d[11]%5];p[11]=p[5+d[12]%5];p[12]=d[13]%2;p[13]=d[14]%2;}
 else for(int i=0;i<14;i++)p[i]=int(d[i+1])-64;
 km_set_history(-1);km_set_cache(d[15]&1);int k=km_legal();int mode=d[16]%5;int rc=km_search(1+d[17]%3,2,1+d[15],mode);
 if(k<0){if(rc!=-1)__builtin_trap();return 0;}if(rc!=0)__builtin_trap();int* o=km_output();if(o[3]>1+d[15])__builtin_trap();if(k>0){bool found=false;for(int i=0;i<k;i++)found|=km_moves()[i]==o[0];if(!found)__builtin_trap();}else if(o[0])__builtin_trap();return 0;
}
