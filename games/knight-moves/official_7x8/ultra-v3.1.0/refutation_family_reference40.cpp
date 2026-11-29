// Independent explicit occupancy oracle for compatible barrier refutation families.
// No BDD, symbolic cuts or formula substitution.
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <algorithm>
#include <vector>
#include <cstdlib>
using U=std::uint64_t;
constexpr U BOARD=(U(1)<<56)-1,HOME=BOARD^((U(1)<<28)-1),GOAL=BOARD^((U(1)<<49)-1);
U knight[56]{},interior[56][56]{};
bool aligned[56][56]{};
U bit(int x){return U(1)<<x;}
int pop(U& m){int x=std::countr_zero(m);m&=m-1;return x;}
void init(){
 for(int a=0;a<56;a++)for(int b=0;b<56;b++){
  int dx=std::abs(a%7-b%7),dy=std::abs(a/7-b/7);
  if(dx*dy==2)knight[a]|=bit(b);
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
bool reply(U W,U B,int c,int w){
 // Reaching any goal in the pass graph is equivalent to reaching
 // the first goal on a legal chain. No continuation past it needed.
 U reach=reachable(W,B,w);
 if(reach&GOAL)return true;
 if((reach&~bit(w))&&barrier(W,B,c))return true;
 U sources=W&~bit(w),empty=BOARD&~(W|B);
 while(sources){
  int x=pop(sources);U targets=knight[x]&empty;
  while(targets){int y=pop(targets);if(barrier((W^bit(x))|bit(y),B,c))return true;}
 }
 return false;
}
struct Move{int kind,from,to;bool operator==(const Move&)const=default;};
bool fails(U W,U B,int c,int w,U blackReach,const Move&m){
 if(m.kind==0)return bool(blackReach&bit(m.to))&&!reply(W,B,m.to,w);
 if(W&bit(m.to))return false;
 return !reply(W,(B^bit(m.from))|bit(m.to),c,w);
}
void query(const std::array<int,5>& b,int c,int w,const std::vector<Move>&prefix){
 U B=0;for(int x:b){if(x<0||x>=56||(B&bit(x)))throw std::runtime_error("invalid formation");B|=bit(x);}
 if(c<28||c>=56||!(B&bit(c))||w<0||w>=49||(B&bit(w)))throw std::runtime_error("invalid carrier");
 std::vector<Move> all;
 for(int t:b)if(t!=c&&t>=28)all.push_back({0,c,t});
 for(int x:b)if(x!=c){U ys=knight[x]&~(B|bit(w));while(ys)all.push_back({1,x,pop(ys)});}
 std::vector<std::size_t> indices;
 for(const auto&m:prefix){
  auto i=std::find(all.begin(),all.end(),m);
  if(i==all.end())throw std::runtime_error("invalid prefix action");
  const auto j=std::size_t(i-all.begin());
  if(!indices.empty()&&j<=indices.back())throw std::runtime_error("unordered prefix");
  indices.push_back(j);
 }
 std::array<int,50> free{};int n=0;for(int x=0;x<56;x++)if(!(B&bit(x))&&x!=w)free[n++]=x;
 if(n!=50)throw std::runtime_error("invalid domain");
 U total=0,safe=0,survive=0,full=0;
 std::vector<U>counts(prefix.size(),0);
 for(int i=0;i<47;i++)for(int j=i+1;j<48;j++)for(int k=j+1;k<49;k++)for(int l=k+1;l<50;l++){
  U W=bit(w)|bit(free[i])|bit(free[j])|bit(free[k])|bit(free[l]);
  ++total;U reach=reachable(B,W,c);if(reach&~HOME)continue;++safe;
  bool failed=false;
  for(std::size_t z=0;z<prefix.size();z++)if(fails(W,B,c,w,reach,prefix[z])){++counts[z];failed=true;break;}
  if(failed)continue;
  ++survive;
  bool ok=true;
  for(const auto&m:all)if(fails(W,B,c,w,reach,m)){ok=false;break;}
  if(ok)++full;
 }
 if(total!=230300||full>survive||survive>safe)throw std::runtime_error("count invariant");
 U sum=0;for(U x:counts)sum+=x;
 if(sum+survive!=safe)throw std::runtime_error("mass invariant");
 std::cout<<"{\"total\":"<<total<<",\"staticCount\":"<<safe<<",\"prefixCount\":"<<survive<<",\"fullCount\":"<<full<<",\"counts\":[";
 for(std::size_t i=0;i<counts.size();i++)std::cout<<(i?",":"")<<counts[i];
 std::cout<<"]}\n";
}
int main(){try{
 init();std::array<int,5>b;int c,w,n;
 while(std::cin>>b[0]){
  for(int i=1;i<5;i++)if(!(std::cin>>b[i]))throw std::runtime_error("truncated formation");
  if(!std::is_sorted(b.begin(),b.end()))throw std::runtime_error("unordered formation");
  if(!(std::cin>>c>>w>>n)||n<0||n>36)throw std::runtime_error("invalid prefix size");
  std::vector<Move>prefix;
  for(int i=0;i<n;i++){Move m{};if(!(std::cin>>m.kind>>m.from>>m.to))throw std::runtime_error("truncated prefix");prefix.push_back(m);}
  query(b,c,w,prefix);
 }
 if(!std::cin.eof())throw std::runtime_error("invalid input");
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}
}
