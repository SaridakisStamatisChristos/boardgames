// Exact static + mandatory-threat occupancy upper bound, not a game value.
#include <array>
#include <algorithm>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
using U=std::uint64_t;
using A=std::array<int,5>;
constexpr U BOARD=(U(1)<<56)-1, LOW=(U(1)<<28)-1, HOME=BOARD^LOW;
U adj[56]{},kn[56]{},C[52][6]{};
U bit(int x){return U(1)<<x;}
int pop(U& m){int x=std::countr_zero(m);m&=m-1;return x;}
void init(){
 for(int x=0;x<56;x++)for(int y=0;y<56;y++){
  int dx=std::abs(x%7-y%7),dy=std::abs(x/7-y/7);
  if(dx+dy==1)adj[x]|=bit(y);
  if(dx*dy==2)kn[x]|=bit(y);
 }
 for(int n=0;n<=51;n++){C[n][0]=1;for(int k=1;k<=5;k++)if(n)C[n][k]=C[n-1][k-1]+C[n-1][k];}
}
U bad(U b){
 U seen=b&LOW,queue=seen;
 while(queue){U fresh=adj[pop(queue)]&b&~seen;seen|=fresh;queue|=fresh;}
 return seen&HOME;
}
struct Edge{int a,b;U interior;};
struct Result{std::array<U,5> mandatory{},staticCount{},necessaryCount{};U impossible=0;};
Result analyze(const A& a){
 Result r;U b=0;for(int x:a)b|=bit(x);
 r.impossible=bad(b);
 // Reuse every post-move component across all unmoved home carriers.
 for(int i=0;i<5;i++){
  U targets=kn[a[i]]&~b;
  while(targets){int y=pop(targets);U crossings=bad((b^bit(a[i]))|bit(y))&b&~bit(a[i]);
   for(int j=0;j<5;j++)if(crossings&bit(a[j]))r.mandatory[j]|=bit(y);
  }
 }
 std::array<Edge,5> edges{};int en=0,home=0;
 for(int i=0;i<5;i++){
  if(a[i]>=28)home|=1<<i;
  for(int j=i+1;j<5;j++){
   int x=a[i],y=a[j],s=x/7==y/7?1:x%7==y%7?7:0;
   if(!s)continue;
   U interior=0;for(int z=x+s;z<y;z+=s)interior|=bit(z);
   if(interior&b)continue;
   if(en==5)throw std::runtime_error("edge bound");
   edges[en++]={i,j,interior};
  }
 }
 const int M=1<<en;
 std::array<U,32> unions{};std::array<int,32> safe{};
 for(int s=0;s<M;s++){
  if(s)unions[s]=unions[s&(s-1)]|edges[std::countr_zero(unsigned(s))].interior;
  std::array<int,5> reach{};for(int i=0;i<5;i++)reach[i]=1<<i;
  for(int i=0;i<en;i++)if(s&(1<<i)){auto e=edges[i];reach[e.a]|=1<<e.b;reach[e.b]|=1<<e.a;}
  for(int k=0;k<5;k++)for(int i=0;i<5;i++)if(reach[i]&(1<<k))reach[i]|=reach[k];
  for(int i=0;i<5;i++)if((home&(1<<i))&&!(reach[i]&(31^home)))safe[s]|=1<<i;
 }
 auto count=[&](U forced){
  std::array<U,5> out{};int f=std::popcount(forced);if(f>5)return out;
  std::array<U,32> n{};for(int s=0;s<M;s++)if(!(unions[s]&forced))n[s]=C[51-f-std::popcount(unions[s])][5-f];
  for(int i=0;i<en;i++)for(int s=0;s<M;s++)if(!(s&(1<<i))){
   if(n[s]<n[s|(1<<i)])throw std::runtime_error("inversion");
   n[s]-=n[s|(1<<i)];
  }
  U mass=0;for(int s=0;s<M;s++){mass+=n[s];for(int i=0;i<5;i++)if(safe[s]&(1<<i))out[i]+=n[s];}
  if(mass!=C[51-f][5-f])throw std::runtime_error("mass");
  return out;
 };
 r.staticCount=count(0);
 for(int i=0;i<5;i++)if(a[i]>=28){
  if(bool(r.staticCount[i])==bool(r.impossible&bit(a[i])))throw std::runtime_error("static adjacency equivalence");
  if(r.mandatory[i]&b)throw std::runtime_error("occupied threat");
  r.necessaryCount[i]=r.mandatory[i]?count(r.mandatory[i])[i]:r.staticCount[i];
  if(r.necessaryCount[i]>r.staticCount[i])throw std::runtime_error("subset");
 }
 return r;
}
template<class T> void print(const T& a){std::cout<<'[';bool first=true;for(auto x:a){if(!first)std::cout<<',';first=false;std::cout<<x;}std::cout<<']';}
int main(int argc,char**argv){try{
 init();if(argc==2&&std::string(argv[1])=="--query"){
  A a;while(std::cin>>a[0]){for(int i=1;i<5;i++)if(!(std::cin>>a[i]))throw std::runtime_error("truncated query");
   if(a[0]<0||a[4]>=56||!std::is_sorted(a.begin(),a.end())||std::adjacent_find(a.begin(),a.end())!=a.end())throw std::runtime_error("invalid formation");
   auto r=analyze(a);std::cout<<"{\"mandatory\":";print(r.mandatory);std::cout<<",\"staticCount\":";print(r.staticCount);std::cout<<",\"necessaryCount\":";print(r.necessaryCount);std::cout<<"}\n";
  }if(!std::cin.eof())throw std::runtime_error("invalid input");return 0;
 }
 if(argc!=1)throw std::runtime_error("usage: anticipatory_census40 [--query]");
 U formations=0,carriers=0,staticSafe=0,necessarySafe=0,staticImpossible=0,newImpossible=0,maxThreats=0;
 std::array<U,57> histogram{},guardableHistogram{};A a{},maxExample{};int maxCarrier=-1;
 for(a[0]=0;a[0]<52;a[0]++)for(a[1]=a[0]+1;a[1]<53;a[1]++)for(a[2]=a[1]+1;a[2]<54;a[2]++)for(a[3]=a[2]+1;a[3]<55;a[3]++)for(a[4]=a[3]+1;a[4]<56;a[4]++){
  auto r=analyze(a);formations++;
  for(int i=0;i<5;i++)if(a[i]>=28){
   carriers++;unsigned k=std::popcount(r.mandatory[i]);histogram[k]++;
   staticSafe+=r.staticCount[i];necessarySafe+=r.necessaryCount[i];
   if(!r.staticCount[i]){staticImpossible++;continue;}
   guardableHistogram[k]++;if(!r.necessaryCount[i])newImpossible++;
   if(k>maxThreats){maxThreats=k;maxExample=a;maxCarrier=a[i];}
  }
 }
 std::cout<<"{\"formations\":"<<formations<<",\"homeCarriers\":"<<carriers<<",\"staticSafe\":"<<staticSafe<<",\"necessarySafe\":"<<necessarySafe<<",\"staticImpossible\":"<<staticImpossible<<",\"newImpossible\":"<<newImpossible<<",\"maxGuardableThreats\":"<<maxThreats<<",\"maxExample\":";print(maxExample);std::cout<<",\"maxCarrier\":"<<maxCarrier<<",\"histogram\":";print(histogram);std::cout<<",\"guardableHistogram\":";print(guardableHistogram);std::cout<<"}\n";
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}
}
