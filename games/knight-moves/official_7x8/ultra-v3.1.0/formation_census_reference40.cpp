// Independent static census: all aligned pairs, per-relevant-square DP.
// Does not use consecutive-edge reduction or Moebius inversion.
#include <array>
#include <cstdint>
#include <iostream>
#include <algorithm>
#include <stdexcept>
using U=std::uint64_t;using C=std::array<U,6>;using A=std::array<int,5>;
U choose(int n,int k){if(k<0||k>n)return 0;U v=1;for(int j=1;j<=k;j++)v=v*(n-j+1)/j;return v;}
struct Result{std::array<C,5> carriers{};C all{};};
Result reference_count(const A& b){
 int from[10]{},to[10]{},edges=0;std::array<unsigned,56> signatures{};
 for(int i=0;i<5;i++)for(int j=i+1;j<5;j++){
  const int a=b[i],z=b[j];int dx=z%7-a%7,dy=z/7-a/7;
  if(dx&&dy)continue;
  from[edges]=i;to[edges]=j;
  const int step=dx?1:7;
  for(int x=a+step;x<z;x+=step)if(std::find(b.begin(),b.end(),x)==b.end())signatures[x]|=1u<<edges;
  edges++;
 }
 const unsigned M=1u<<edges;std::array<C,1024> dp;for(unsigned i=0;i<M;i++)dp[i].fill(0);dp[0][0]=1;
 int relevant=0;
 for(unsigned sig:signatures){if(!sig)continue;relevant++;
  for(int k=std::min(5,relevant);k>=1;k--)for(unsigned mask=0;mask<M;mask++)dp[mask|sig][k]+=dp[mask][k-1];
 }
 Result out;C mass{};
 for(unsigned mask=0;mask<M;mask++){
  C ways{};bool nonzero=false;
  for(int k=0;k<=5;k++)if(dp[mask][k])for(int j=k;j<=5;j++){
   ways[j]+=dp[mask][k]*choose(51-relevant,j-k);nonzero=true;
  }
  if(!nonzero)continue;
  unsigned home=0;for(int i=0;i<5;i++)if(b[i]>=28)home|=1u<<i;
  unsigned safe=0;
  for(int i=0;i<5;i++)if(home&(1u<<i)){
   unsigned seen=1u<<i;
   for(int t=0;t<4;t++)for(int e=0;e<edges;e++)if(!(mask&(1u<<e))){unsigned uv=(1u<<from[e])|(1u<<to[e]);if(seen&uv)seen|=uv;}
   if(!(seen&~home))safe|=1u<<i;
  }
  for(int k=0;k<=5;k++){mass[k]+=ways[k];if(safe==home)out.all[k]+=ways[k];for(int i=0;i<5;i++)if(safe&(1u<<i))out.carriers[i][k]+=ways[k];}
 }
 for(int k=0;k<=5;k++)if(mass[k]!=choose(51,k))throw std::runtime_error("mass");
 return out;
}
void print(const C& c){std::cout<<'[';for(int k=0;k<=5;k++)std::cout<<(k?",":"")<<c[k];std::cout<<']';}
int main(){U formations=0,home=0,impossible=0,universalImpossible=0;C total{},universal{},min{};A b{};
 for(b[0]=0;b[0]<52;b[0]++)for(b[1]=b[0]+1;b[1]<53;b[1]++)for(b[2]=b[1]+1;b[2]<54;b[2]++)for(b[3]=b[2]+1;b[3]<55;b[3]++)for(b[4]=b[3]+1;b[4]<56;b[4]++){
  auto r=reference_count(b);formations++;if(!r.all[5])universalImpossible++;
  for(int k=0;k<=5;k++)universal[k]+=r.all[k];
  for(int i=0;i<5;i++)if(b[i]>=28){home++;auto a=r.carriers[i];if(!a[5])impossible++;else min[std::find_if(a.begin(),a.end(),[](U v){return v!=0;})-a.begin()]++;for(int k=0;k<=5;k++)total[k]+=a[k];}
 }
 std::cout<<"{\"formations\":"<<formations<<",\"homeCarriers\":"<<home<<",\"impossible\":"<<impossible<<",\"universalImpossible\":"<<universalImpossible<<",\"minGuards\":";print(min);std::cout<<",\"safeCarrierLayouts\":";print(total);std::cout<<",\"safeAllHomeLayouts\":";print(universal);std::cout<<"}\n";
}
