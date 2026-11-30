// Independent explicit occupancy oracle for exact-exit preimage and bounded candidate refinement.
// No BDD, cut formula, substitution or symbolic count is used.
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <algorithm>
#include <unordered_map>
#include <vector>
#include <string>
using U=std::uint64_t;
constexpr U BOARD=(U(1)<<56)-1,HOME=BOARD^((U(1)<<28)-1);
U knight[56]{},adjacent[56]{},interior[56][56]{};
bool aligned[56][56]{};
U bit(int x){return U(1)<<x;}
int pop(U& m){int x=std::countr_zero(m);m&=m-1;return x;}
void init(){
 for(int a=0;a<56;a++)for(int b=0;b<56;b++){
  int dx=std::abs(a%7-b%7),dy=std::abs(a/7-b/7);
  if(dx*dy==2)knight[a]|=bit(b);
  if(dx+dy==1)adjacent[a]|=bit(b);
  if(a==b||(dx&&dy))continue;
  aligned[a][b]=true;int step=dx?1:7;
  for(int x=std::min(a,b)+step;x<std::max(a,b);x+=step)interior[a][b]|=bit(x);
 }
}
U reachable(U own,U opp,int c){
 U seen=bit(c),pending=seen;
 while(pending){
  int a=pop(pending);U rest=own&~seen;
  while(rest){int b=pop(rest);if(aligned[a][b]&&!(interior[a][b]&opp)){seen|=bit(b);pending|=bit(b);}}
 }
 return seen;
}
bool barrier(U W,U B,int c){return c>=28&&!(reachable(B,W,c)&~HOME);}
std::unordered_map<U,U> cache;
U required(U B,int c){
 const U key=B|(U(c)<<56);
 if(auto i=cache.find(key);i!=cache.end())return i->second;
 U threats=0,sources=B&~bit(c);
 while(sources){
  int x=pop(sources);U targets=knight[x]&~B;
  while(targets){
   int y=pop(targets);U next=(B^bit(x))|bit(y),seen=bit(c),pending=seen;
   while(pending){U fresh=adjacent[pop(pending)]&next&~seen;seen|=fresh;pending|=fresh;}
   if(seen&~HOME)threats|=bit(y);
  }
 }
 cache.emplace(key,threats);return threats;
}
bool eligible(U W,U B,int c){return barrier(W,B,c)&&!(required(B,c)&~W);}
bool reply(U W,U B,int c,int w){
 // Passes do not change the occupancy, and any legal pass starts with
 // a direct legal segment. A White goal outside the barrier is excluded.
 U passes=reachable(W,B,w)&~bit(w);
 if(barrier(W,B,c)&&passes&&(!(required(B,c)&~W)||(passes&(BOARD^((U(1)<<49)-1)))))return true;
 U sources=W&~bit(w),empty=BOARD&~(W|B);
 while(sources){
  int x=pop(sources);U targets=knight[x]&empty;
  while(targets){int y=pop(targets);if(eligible((W^bit(x))|bit(y),B,c))return true;}
 }
 return false;
}
bool robust(U W,U B,int c,int w){
 U reach=reachable(B,W,c);
 if((reach&~HOME)||(required(B,c)&~W))return false;
 U pass=reach&~bit(c);
 while(pass){int t=pop(pass);if(!reply(W,B,t,w))return false;}
 U sources=B&~bit(c),empty=BOARD&~(W|B);
 while(sources){
  int x=pop(sources);U targets=knight[x]&empty;
  while(targets){int y=pop(targets);if(!reply(W,(B^bit(x))|bit(y),c,w))return false;}
 }
 return true;
}

constexpr U GOAL=BOARD^((U(1)<<49)-1);
U white_passes(U W,U B,int w){
 U seen=bit(w),todo=seen;
 while(todo){
  int x=pop(todo);if(bit(x)&GOAL)continue;
  U rest=W&~seen;
  while(rest){int y=pop(rest);if(aligned[x][y]&&!(interior[x][y]&B)){seen|=bit(y);todo|=bit(y);}}
 }
 return seen&~bit(w);
}
// Independent quantifier implementation, explicitly enumerating legal moves.
// Callback true means the corresponding move satisfies the caller's predicate.
template<class F> bool every_black(U W,U B,int c,F f){
 U pass=reachable(B,W,c)&~bit(c);
 while(pass){int t=pop(pass);if(!f(B,t))return false;}
 U src=B&~bit(c),empty=BOARD&~(B|W);
 while(src){int x=pop(src);U dst=knight[x]&empty;while(dst){int y=pop(dst);if(!f((B^bit(x))|bit(y),c))return false;}}
 return true;
}
template<class F> bool some_white(U W,U B,int w,F f){
 U pass=white_passes(W,B,w);
 while(pass){int t=pop(pass);if(f(W,t))return true;}
 U src=W&~bit(w),empty=BOARD&~(B|W);
 while(src){int x=pop(src);U dst=knight[x]&empty;while(dst){int y=pop(dst);if(f((W^bit(x))|bit(y),w))return true;}}
 return false;
}

// Separate no-cache recursive oracle, preserving the goal-stopping
// endpoint generator above. No family index or producer memo is used.
std::uint64_t visits=0;
bool compatible(U W,U B,int c,int w,unsigned h,bool scoring=false){
 if(++visits>10000000)throw std::runtime_error("oracle visit budget");
 if(w>=49)return true;
 if(!barrier(W,B,c))return false;
 if(h==0)return !scoring;
 return every_black(W,B,c,[&](U b,int carrier){
  return some_white(W,b,w,[&](U white,int sphere){return compatible(white,b,carrier,sphere,h-1,scoring);});
 });
}
bool witness(U W,U B,int c,int w,int kind,int from,int to){
 if(kind==0){
  if(from!=c||to==c||!(reachable(B,W,c)&bit(to)))return false;
  c=to;
 }else if(kind==1){
  if(from==c||!(B&bit(from))||((B|W)&bit(to))||!(knight[from]&bit(to)))return false;
  B=(B^bit(from))|bit(to);
 }else return false;
 return !some_white(W,B,w,[&](U white,int sphere){return compatible(white,B,c,sphere,1);});
}
int main(){try{
 init();int x,c,w,kind,from,to;unsigned depth;
 while(std::cin>>x){
  U W=0,B=0;
  for(int i=0;i<5;i++){
   if(i&&!(std::cin>>x))throw std::runtime_error("truncated White");
   if(x<0||x>=56||(W&bit(x)))throw std::runtime_error("invalid White");
   W|=bit(x);
  }
  for(int i=0;i<5;i++){
   if(!(std::cin>>x)||x<0||x>=56||((W|B)&bit(x)))throw std::runtime_error("invalid Black");
   B|=bit(x);
  }
  if(!(std::cin>>w>>c>>depth>>kind>>from>>to)||w<0||w>=49||c<28||c>=56||
     !(W&bit(w))||!(B&bit(c))||(depth!=2&&depth!=4)||kind< -1||kind>1||
     from<0||from>=56||to<0||to>=56)throw std::runtime_error("invalid query");
  visits=0;unsigned last=0;
  bool base=compatible(W,B,c,w,0);
  if(base)for(unsigned h=1;h<=depth;h++){if(!compatible(W,B,c,w,h))break;last=h;}
  unsigned rank=0;
  if(depth==4&&last==4)for(unsigned h=1;h<=4;h++)if(compatible(W,B,c,w,h,true)){rank=h;break;}
  bool valid=kind==-1?last!=1:base&&last==1&&witness(W,B,c,w,kind,from,to);
  std::cout<<"{\"base\":"<<(base?"true":"false")<<",\"last\":"<<last<<",\"scoreRank\":"<<rank<<",\"witness\":"<<(valid?"true":"false")<<"}\n";
 }
 if(!std::cin.eof())throw std::runtime_error("invalid input");
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}
}
