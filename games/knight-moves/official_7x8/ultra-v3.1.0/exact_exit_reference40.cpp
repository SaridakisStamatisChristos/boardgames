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
bool p1(U W,U B,int c,int w){
 if(!barrier(W,B,c))return false;
 if(w>=49)return true;
 if(required(B,c)&~W)return false;
 return every_black(W,B,c,[&](U b,int carrier){
  return some_white(W,b,w,[&](U white,int){return barrier(white,b,carrier);});
 });
}
bool p2(U W,U B,int c,int w){
 if(!eligible(W,B,c))return false;
 return every_black(W,B,c,[&](U b,int carrier){
  return some_white(W,b,w,[&](U white,int sphere){return p1(white,b,carrier,sphere);});
 });
}

void query(const std::array<int,5>& b,int c,int w){
 U B=0;for(int x:b){if(x<0||x>=56||(B&bit(x)))throw std::runtime_error("invalid formation");B|=bit(x);}
 if(c<28||c>=56||!(B&bit(c))||w<0||w>=49||(B&bit(w)))throw std::runtime_error("invalid carrier");
 std::array<int,50> free{};int n=0;for(int x=0;x<56;x++)if(!(B&bit(x))&&x!=w)free[n++]=x;
 if(n!=50)throw std::runtime_error("invalid domain");
 cache.clear();U total=0,safe=0,necessary=0,upper=0,two=0; constexpr U REFINE=10000;std::vector<U> candidates;
 for(int i=0;i<47;i++)for(int j=i+1;j<48;j++)for(int k=j+1;k<49;k++)for(int l=k+1;l<50;l++){
  U W=bit(w)|bit(free[i])|bit(free[j])|bit(free[k])|bit(free[l]);
  ++total;if(!barrier(W,B,c))continue;++safe;if(!eligible(W,B,c))continue;++necessary;if(robust(W,B,c,w)){++upper;if(upper<=REFINE)candidates.push_back(W);}
 }
 if(upper<=REFINE)for(U W:candidates)if(p2(W,B,c,w))++two;
 if(total!=230300||upper>necessary||necessary>safe||two>upper)throw std::runtime_error("count invariant");
 std::cout<<"{\"total\":"<<total<<",\"staticCount\":"<<safe<<",\"necessaryCount\":"<<necessary<<",\"exitCount\":"<<upper<<",\"twoCount\":";if(upper<=REFINE)std::cout<<two;else std::cout<<"null";std::cout<<"}\n";
}
int main(int argc,char**argv){try{
 init();
 if(argc==2&&(std::string(argv[1])=="--state"||std::string(argv[1])=="--candidate")){
  const bool candidate=std::string(argv[1])=="--candidate";
  int x,c,w;unsigned h;
  while(std::cin>>x){
   U W=0,B=0;
   for(int i=0;i<5;i++){
    if(i&&!(std::cin>>x))throw std::runtime_error("truncated White");
    if(x<0||x>=56||(W&bit(x)))throw std::runtime_error("invalid White");
    W|=bit(x);
   }
   for(int i=0;i<5;i++){
    if(!(std::cin>>x)||x<0||x>=56||((B|W)&bit(x)))throw std::runtime_error("invalid Black");
    B|=bit(x);
   }
   if(!(std::cin>>w>>c>>h)||w<0||w>=49||c<28||c>=56||!(W&bit(w))||!(B&bit(c))||h>2)throw std::runtime_error("invalid state query");
   if(cache.size()>100000)cache.clear();
   bool v=h==0?barrier(W,B,c):h==1?p1(W,B,c,w):p2(W,B,c,w);
   std::cout<<"{\"value\":"<<(v?1:0);
   if(candidate){if(h!=2)throw std::runtime_error("candidate horizon");std::cout<<",\"exit\":"<<(robust(W,B,c,w)?1:0);}
   std::cout<<"}\n";
  }
  if(!std::cin.eof())throw std::runtime_error("invalid input");
  return 0;
 }
 if(argc!=1)throw std::runtime_error("usage: exact_exit_reference40 [--state|--candidate]");
 std::array<int,5>b;int c,w;
 while(std::cin>>b[0]){
  for(int i=1;i<5;i++)if(!(std::cin>>b[i]))throw std::runtime_error("truncated formation");
  if(!(std::cin>>c>>w))throw std::runtime_error("truncated carriers");
  query(b,c,w);
 }
 if(!std::cin.eof())throw std::runtime_error("invalid input");
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}
}
