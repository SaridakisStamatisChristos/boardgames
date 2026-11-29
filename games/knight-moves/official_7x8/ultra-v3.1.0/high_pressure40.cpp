// Exact bounded restricted barrier preservation in four-threat formation families.
// Enumerate independently of the merged formation census, using the
// already proved adjacent-component criterion for static guardability.
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <algorithm>
using U=std::uint64_t;
using A=std::array<int,5>;
constexpr U BOARD=(U(1)<<56)-1,LOW=(U(1)<<28)-1,HOME=BOARD^LOW;
constexpr unsigned ROUNDS=5,VISITS=250000,DEEP_VISITS=10000;
U kn[56]{},adj[56]{};
U bit(int x){return U(1)<<x;}
int pop(U& m){int x=std::countr_zero(m);m&=m-1;return x;}
void init(){
 for(int a=0;a<56;a++)for(int b=0;b<56;b++){
  int dx=std::abs(a%7-b%7),dy=std::abs(a/7-b/7);
  if(dx*dy==2)kn[a]|=bit(b);
  if(dx+dy==1)adj[a]|=bit(b);
 }
}
U bad(U B){
 U seen=B&LOW,pending=seen;
 while(pending){U fresh=adj[pop(pending)]&B&~seen;seen|=fresh;pending|=fresh;}
 return seen&HOME;
}
template<class T> void print(const T& a){std::cout<<'[';bool first=true;for(auto x:a){if(!first)std::cout<<',';first=false;std::cout<<x;}std::cout<<']';}
std::array<U,56> mandatoryAll(U B){
 std::array<U,56> out{};U sources=B;
 while(sources){
  int x=pop(sources);U targets=kn[x]&~B;
  while(targets){
   int y=pop(targets);U crossings=bad((B^bit(x))|bit(y))&B&~bit(x);
   while(crossings)out[pop(crossings)]|=bit(y);
  }
 }
 return out;
}
constexpr U GOAL=BOARD^((U(1)<<49)-1);
U lineInterior[56][56]{};
bool aligned[56][56]{};
void initLines(){
 for(int a=0;a<56;a++)for(int b=0;b<56;b++){
  int s=a/7==b/7?1:a%7==b%7?7:0;
  if(a==b||!s)continue;
  aligned[a][b]=true;
  for(int z=std::min(a,b)+s;z<std::max(a,b);z+=s)lineInterior[a][b]|=bit(z);
 }
}
U reach(U own,U opp,int c,U goal){
 U seen=bit(c),pending=seen;
 while(pending){
  int a=pop(pending);if(bit(a)&goal)continue;
  U rest=own&~seen;
  while(rest){int b=pop(rest);if(aligned[a][b]&&!(lineInterior[a][b]&opp)){seen|=bit(b);pending|=bit(b);}}
 }
 return seen;
}
struct Q{U W,B;int w,c;};
bool barrier(const Q& q){return q.c>=28&&!(reach(q.B,q.W,q.c,127)&LOW);}
U required(U B,int c){
 U T=0,sources=B&~bit(c);
 while(sources){
  int x=pop(sources);U targets=kn[x]&~B;
  while(targets){int y=pop(targets);if(bad((B^bit(x))|bit(y))&bit(c))T|=bit(y);}
 }
 return T;
}
struct Key{U W,B;unsigned ctx;bool operator==(const Key&)const=default;};
struct Hash{std::size_t operator()(const Key& k)const{
 U h=k.W*0x9e3779b97f4a7c15ULL;h^=k.B*0xbf58476d1ce4e5b9ULL;h^=U(k.ctx)*0x94d049bb133111ebULL;return h^(h>>31);
}};
struct Solver{
 unsigned visits=0,hits=0,limit=VISITS;
 std::unordered_map<Key,bool,Hash> memo;
 std::unordered_map<U,U> masks;
 U mask(U B,int c){
  U k=B|(U(c)<<56);auto i=masks.find(k);
  if(i!=masks.end())return i->second;
  return masks.emplace(k,required(B,c)).first->second;
 }
 int visit(const Q& q,unsigned h){
  if(visits==limit)return -1;
  ++visits;
  if(!barrier(q))return 0;
  if(q.w>=49||h==0)return 1;
  if(mask(q.B,q.c)&~q.W)return 0;
  Key k{q.W,q.B,unsigned(q.w+56*q.c+3136*h)};
  if(auto i=memo.find(k);i!=memo.end()){++hits;return i->second;}
  bool unknown=false;
  auto reply=[&](const Q& z){
   bool u=false;U pass=reach(z.W,z.B,z.w,GOAL)&~bit(z.w);
   U goals=pass&GOAL;
   while(goals){Q y=z;y.w=pop(goals);int v=visit(y,h-1);if(v==1)return 1;if(v<0)u=true;}
   pass&=~GOAL;
   while(pass){Q y=z;y.w=pop(pass);int v=visit(y,h-1);if(v==1)return 1;if(v<0)u=true;}
   U sources=z.W&~bit(z.w),empty=BOARD&~(z.W|z.B);
   while(sources){
    int x=pop(sources);U targets=kn[x]&empty;
    while(targets){
     int t=pop(targets);Q y=z;y.W=(z.W^bit(x))|bit(t);int v=visit(y,h-1);
     if(v==1)return 1;
     if(v<0)u=true;
     if(visits==limit)return -1;
    }
   }
   return u?-1:0;
  };
  U pass=reach(q.B,q.W,q.c,127)&~bit(q.c);
  while(pass){Q z=q;z.c=pop(pass);int v=reply(z);if(v==0){memo.emplace(k,false);return 0;}if(v<0)unknown=true;}
  U sources=q.B&~bit(q.c),empty=BOARD&~(q.W|q.B);
  while(sources){
   int x=pop(sources);U targets=kn[x]&empty;
   while(targets){
    int t=pop(targets);Q z=q;z.B=(q.B^bit(x))|bit(t);int v=reply(z);
    if(v==0){memo.emplace(k,false);return 0;}
    if(v<0)unknown=true;
    if(visits==limit)return -1;
   }
  }
  if(unknown)return -1;
  memo.emplace(k,true);return 1;
 }
};
void squares(U m){std::cout<<'[';bool first=true;while(m){if(!first)std::cout<<',';first=false;std::cout<<pop(m);}std::cout<<']';}
void position(const Q&q){
 std::cout<<"{\"W\":";squares(q.W);std::cout<<",\"B\":";squares(q.B);std::cout<<",\"w\":"<<q.w<<",\"c\":"<<q.c<<'}';
}
int main(int argc,char**argv){try{
 init();initLines();
 if(argc==2&&std::string(argv[1])=="--query"){
  Q q{};unsigned h;int x;
  while(std::cin>>x){
   q={};
   for(int i=0;i<5;i++){
    if(i&&!(std::cin>>x))throw std::runtime_error("truncated White");
    if(x<0||x>=56||(q.W&bit(x)))throw std::runtime_error("invalid White");
    q.W|=bit(x);
   }
   for(int i=0;i<5;i++){
    if(!(std::cin>>x)||x<0||x>=56||((q.W|q.B)&bit(x)))throw std::runtime_error("invalid Black");
    q.B|=bit(x);
   }
   if(!(std::cin>>q.w>>q.c>>h)||q.w<0||q.w>=49||q.c<28||q.c>=56||!(q.W&bit(q.w))||!(q.B&bit(q.c))||h>ROUNDS)throw std::runtime_error("invalid query");
   Solver s;int v=s.visit(q,h);
   std::cout<<"{\"value\":"<<v<<",\"visits\":"<<s.visits<<",\"hits\":"<<s.hits<<"}\n";
  }
  if(!std::cin.eof())throw std::runtime_error("invalid input");
  return 0;
 }
 if(argc!=1)throw std::runtime_error("usage: high_pressure40 [--query]");
 U formations=0,carriers=0,groups=0,layouts=0,staticLayouts=0,contexts=0;
 std::array<U,6> yes{},no{},unknown{},visits{};A a{};
 for(a[0]=0;a[0]<52;a[0]++)for(a[1]=a[0]+1;a[1]<53;a[1]++)for(a[2]=a[1]+1;a[2]<54;a[2]++)for(a[3]=a[2]+1;a[3]<55;a[3]++)for(a[4]=a[3]+1;a[4]<56;a[4]++){
  formations++;U B=0;for(int x:a)B|=bit(x);
  carriers+=std::popcount(B&HOME);U good=B&HOME&~bad(B);if(!good)continue;
  const auto targets=mandatoryAll(B);
  while(good){
   int c=pop(good);U mandatory=targets[c];if(std::popcount(mandatory)!=4)continue;
   groups++;
   U free=BOARD&~(B|mandatory);U gl=0,gs=0,gc=0;
   std::array<U,6> gy{},gn{},gu{};
   while(free){
    int x=pop(free);U W=mandatory|bit(x);layouts++;gl++;
    Q q{W,B,0,c};if(!barrier(q))continue;staticLayouts++;gs++;
    U wc=W&~GOAL;
    while(wc){
     q.w=pop(wc);contexts++;gc++;yes[0]++;gy[0]++;
     Solver solver;unsigned h=1;int v=1;
     for(;h<=ROUNDS;h++){
      solver.visits=0;solver.hits=0;solver.limit=h<=2?VISITS:DEEP_VISITS;v=solver.visit(q,h);visits[h]+=solver.visits;
      if(v==1){yes[h]++;gy[h]++;continue;}
      if(v==0){no[h]++;gn[h]++;}else{unknown[h]++;gu[h]++;}
      break;
     }
     std::cout<<"{\"state\":";position(q);
     std::cout<<",\"lastTrue\":"<<(h-1)<<",\"next\":"<<v<<"}\n";
    }
   }
   if(gs!=47||gl!=47)throw std::runtime_error("four-threat layout count mismatch");
   std::cout<<"{\"B\":";squares(B);std::cout<<",\"carrier\":"<<c<<",\"mandatory\":";squares(mandatory);
   std::cout<<",\"layouts\":"<<gl<<",\"staticLayouts\":"<<gs<<",\"contexts\":"<<gc<<",\"yes\":";print(gy);
   std::cout<<",\"no\":";print(gn);std::cout<<",\"unknown\":";print(gu);std::cout<<"}\n";
  }
 }
 if(formations!=3819816||carriers!=9549540||groups!=44||layouts!=2068||staticLayouts!=2068||contexts!=10032||yes[1]!=10032||yes[2]!=8432||no[2]!=1600||unknown[1]||unknown[2])throw std::runtime_error("formation census mismatch");
 std::cout<<"{\"formations\":"<<formations<<",\"homeCarriers\":"<<carriers<<",\"groups\":"<<groups<<",\"layouts\":"<<layouts<<",\"staticLayouts\":"<<staticLayouts<<",\"contexts\":"<<contexts<<",\"yes\":";print(yes);std::cout<<",\"firstFalse\":";print(no);std::cout<<",\"firstUnknown\":";print(unknown);std::cout<<",\"visits\":";print(visits);std::cout<<"}\n";
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}
 return 0;
}
