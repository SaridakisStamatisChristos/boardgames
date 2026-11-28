#define main knight_cli_main
#include "engine.cpp"
#undef main
#include <cassert>
#include <sstream>
#include <random>
#include <algorithm>
static void put(const State&s){for(int p=0;p<2;p++){U b=s.b[p];for(int i=0;i<5;i++)input[5*p+i]=take(b);input[10+p]=s.ball[p];}input[12]=s.turn;input[13]=s.queen;}
int main(){init();const int base[14]={1,2,3,4,5,50,51,52,53,54,3,52,0,1};for(int i=0;i<14;i++)input[i]=base[i];auto start=readstate();assert(km_input()==input&&km_output()==output&&km_moves()==legalbuf&&km_weights()==graphWeights&&km_history()==historyInput);assert(km_legal()==18);assert(km_eval(-1)==0);assert(km_eval(5)==0);for(int i=0;i<14;i++){for(int x:{-1,56,2147483647}){input[i]=x;assert(km_legal()==-1);assert(km_search(1,100,100,0)==-1);assert(km_eval(0)==0);}input[i]=base[i];}input[1]=input[0];assert(km_legal()==-1);put(start);input[10]=0;assert(km_legal()==-1);put(start);for(int i=0;i<5;i++){int x=graphWeights[i];for(int w:{2147483647,-2147483647}){graphWeights[i]=w;assert(km_eval(1)==0);assert(km_search(1,100,100,0)==-1);}graphWeights[i]=x;}for(auto x:{-2,10002})assert(km_set_history(x)==-1);for(int i=0;i<14;i++)historyInput[i]=base[i];historyInput[0]=99;assert(km_set_history(1)==-1);for(int i=0;i<10001;i++)for(int j=0;j<14;j++)historyInput[14*i+j]=base[j];assert(km_set_history(10001)==0);assert(km_search(1,100,100,0)==0&&output[0]==0&&output[1]==0);assert(km_set_history(-1)==0);for(int d:{0,33})assert(km_search(d,100,100,0)==-1);for(int ms:{0,600001})assert(km_search(1,ms,100,0)==-1);assert(km_search(1,100,0,0)==-1);assert(km_search(1,100,100,5)==-1);assert(km_search(1,100,100,-1)==-1);
 std::mt19937 rng(17381);for(int g=0;g<2;g++){State s=start;s.queen=g;for(int j=0;j<160;j++){put(s);int ms[40];int n=gen(s,ms);assert(n==km_legal());if(!n){assert(km_search(1,1000,1000,0)==0);s=start;s.queen=g;continue;}for(int mode=0;mode<5;mode++){assert(km_search(3,10000,30000,mode)==0);int bm=output[0];assert(std::find(ms,ms+n,bm)!=ms+n);assert(output[3]<=30000);assert(km_search(32,10000,1,mode)==0&&output[6]);}s=step(s,ms[rng()%n]);}}
 // Valid evaluation modes, repetition-aware descendants and selective reductions.
 put(start);for(int mode=0;mode<5;mode++)(void)km_eval(mode);
 assert(km_set_history(0)==0);assert(km_search(3,10000,30000,0)==0);assert(km_set_history(-1)==0);
 int candidates[40];gen(start,candidates);State q=step(start,candidates[0]);put(q);for(int i=0;i<2;i++)for(int j=0;j<14;j++)historyInput[i*14+j]=input[j];assert(km_set_history(2)==0);put(start);assert(km_search(2,10000,30000,0)==0);assert(km_set_history(-1)==0);
 // Both goals occupied is not a valid single-winner state.
 State both=start;both.b[0]=(both.b[0]&~bit(both.ball[0]))|bit(55);both.b[1]=(both.b[1]&~bit(both.ball[1]))|bit(0);both.ball[0]=55;both.ball[1]=0;put(both);assert(km_legal()==-1);put(start);
 km_set_cache(1);assert(km_search(2,10000,100000,0)==0);assert(km_search(2,10000,100000,3)==0&&!output[43]);assert(km_search(2,10000,100000,1)==0&&!output[43]);assert(km_set_history(0)==0);assert(km_search(2,10000,100000,1)==0&&!output[43]);assert(km_set_history(-1)==0);
 for(int mode=0;mode<5;mode++){assert(km_search(5,10000,1000000,mode)==0);assert(km_search(32,1,2147483647,mode)==0);assert(output[6]||ab(output[1])>99000);}
 // Force rare epoch wrap; actual API must reset entries and preserve score.
 put(start);km_set_cache(0);epoch=0xffffffffu;assert(km_search(3,10000,1000000,0)==0);assert(epoch==1);int v=output[1];km_set_cache(1);assert(km_search(3,10000,1000000,0)==0&&output[1]==v&&output[43]);
 for(int p=0;p<2;p++){State s=start;s.b[p]=p?((s.b[p]&~bit(s.ball[p]))|bit(0)):((s.b[p]&~bit(s.ball[p]))|bit(55));s.ball[p]=p?0:55;for(int t=0;t<2;t++){s.turn=t;put(s);assert(km_search(3,1000,1000,0)==0&&output[1]==(p==t?MATE:-MATE));}}
 // CLI malformed and partial records as well as clean EOF; exercise real stream parser.
 auto* old=std::cin.rdbuf();for(auto text:{"garbage","1 2","","1 2 3 4 5 50 51 52 53 54 3 52 0 1","1 2 3 4 5 50 51 52 53 54 3 52 0 1 1 1000 1000 0","99 2 3 4 5 50 51 52 53 54 3 52 0 1 1 1000 1000 0"}){std::istringstream x(text);std::cin.clear();std::cin.rdbuf(x.rdbuf());int rc=knight_cli_main();assert(rc==((text[0]=='g'||text[0]=='9'||std::string(text)=="1 2"||std::string(text)=="1 2 3 4 5 50 51 52 53 54 3 52 0 1")?2:0));}std::cin.rdbuf(old);std::cin.clear();
}
