// Exact static formation census; not a legal-move strategy or game solution.
#include <array>
#include <algorithm>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
using U=std::uint64_t;
using A=std::array<int,5>;
struct Edge{int a,b;U interior;};
using Counts=std::array<U,6>;
struct Result{std::array<Counts,5> carrier{}; Counts all{};int edges=0;};
U C[52][6]{};
void init(){for(int n=0;n<=51;n++){C[n][0]=1;for(int k=1;k<=5;k++)if(n)C[n][k]=C[n-1][k-1]+C[n-1][k];}}
Result analyze(const A& B){
 Result out;std::array<Edge,5> es{};int en=0,home=0;
 for(int i=0;i<5;i++){
  if(B[i]>=28)home|=1<<i;
  for(int j=i+1;j<5;j++){
   int a=B[i],b=B[j],step=a/7==b/7?1:a%7==b%7?7:0;
   if(!step)continue;
   U interior=0;bool between=false;
   for(int x=a+step;x<b;x+=step){if(std::find(B.begin()+i+1,B.begin()+j,x)!=B.begin()+j){between=true;break;}interior|=U(1)<<x;}
   if(between)continue;
   if(en==5)throw std::runtime_error("edge bound");
   es[en++]={i,j,interior};
  }
 }
 out.edges=en;int M=1<<en;
 // Consecutive collinear edges suffice for reachability: every longer
 // clear segment decomposes into clear consecutive segments, and vice versa.
 std::array<U,32> unions{};std::array<Counts,32> ways{};
 for(int s=0;s<M;s++){
  if(s){int i=std::countr_zero(unsigned(s));unions[s]=unions[s&(s-1)]|es[i].interior;}
  ways[s]=std::to_array(C[51-std::popcount(unions[s])]);
 }
 // Upper-set Moebius inversion: ways[S] counts exact OPEN edge set S.
 for(int i=0;i<en;i++)for(int s=0;s<M;s++)if(!(s&(1<<i)))for(int k=0;k<=5;k++){
  if(ways[s][k]<ways[s|(1<<i)][k])throw std::runtime_error("negative inversion");
  ways[s][k]-=ways[s|(1<<i)][k];
 }
 Counts total{};int forced=0;
 for(int i=0;i<en;i++)if(!es[i].interior)forced|=1<<i;
 int impossible=0;
 for(int s=0;s<M;s++){
  std::array<int,5> reach{};for(int i=0;i<5;i++)reach[i]=1<<i;
  for(int i=0;i<en;i++)if(s&(1<<i)){auto e=es[i];reach[e.a]|=1<<e.b;reach[e.b]|=1<<e.a;}
  for(int j=0;j<5;j++)for(int i=0;i<5;i++)if(reach[i]&(1<<j))reach[i]|=reach[j];
  int safe=0;for(int i=0;i<5;i++)if((home&(1<<i))&&!(reach[i]&(31^home)))safe|=1<<i;
  if(s==forced)impossible=home&~safe;
  for(int k=0;k<=5;k++){
   U n=ways[s][k];total[k]+=n;
   if(safe==home)out.all[k]+=n;
   for(int i=0;i<5;i++)if(safe&(1<<i))out.carrier[i][k]+=n;
  }
 }
 for(int k=0;k<=5;k++)if(total[k]!=C[51][k])throw std::runtime_error("total mass");
 for(int i=0;i<5;i++)if(home&(1<<i)){
  const auto& a=out.carrier[i];
  if(bool(a[5])==bool(impossible&(1<<i)))throw std::runtime_error("adjacency equivalence");
  if(a[5]&&!a[2])throw std::runtime_error("two guard bound");
 }
 return out;
}
void print(const Counts& a){std::cout<<'[';for(int i=0;i<6;i++)std::cout<<(i?",":"")<<a[i];std::cout<<']';}
int main(int argc,char**argv){try{
 init();if(argc==2&&std::string(argv[1])=="--query"){
  A b;while(std::cin>>b[0]){for(int i=1;i<5;i++)if(!(std::cin>>b[i]))throw std::runtime_error("truncated query");
   if(b[0]<0||b[4]>=56||!std::is_sorted(b.begin(),b.end())||std::adjacent_find(b.begin(),b.end())!=b.end())throw std::runtime_error("invalid formation");
   auto r=analyze(b);std::cout<<"{\"carrier\":[";for(int i=0;i<5;i++){if(i)std::cout<<',';print(r.carrier[i]);}std::cout<<"],\"allHome\":";print(r.all);std::cout<<"}\n";
  }if(!std::cin.eof())throw std::runtime_error("invalid input");return 0;
 }
 if(argc!=1)throw std::runtime_error("usage: formation_census40 [--query]");
 U formations=0,homecarriers=0,impossible=0,maxEdges=0;Counts total{},universal{},min{};U universalImpossible=0;
 A b{};
 for(b[0]=0;b[0]<52;b[0]++)for(b[1]=b[0]+1;b[1]<53;b[1]++)for(b[2]=b[1]+1;b[2]<54;b[2]++)for(b[3]=b[2]+1;b[3]<55;b[3]++)for(b[4]=b[3]+1;b[4]<56;b[4]++){
  auto r=analyze(b);formations++;maxEdges=std::max(maxEdges,U(r.edges));
  if(!r.all[5])universalImpossible++;
  for(int k=0;k<=5;k++)universal[k]+=r.all[k];
  for(int i=0;i<5;i++)if(b[i]>=28){
   homecarriers++;const auto& a=r.carrier[i];
   if(!a[5])impossible++;else min[std::find_if(a.begin(),a.end(),[](U x){return x!=0;})-a.begin()]++;
   for(int k=0;k<=5;k++)total[k]+=a[k];
  }
 }
 std::cout<<"{\"formations\":"<<formations<<",\"homeCarriers\":"<<homecarriers<<",\"impossible\":"<<impossible<<",\"maxConsecutiveEdges\":"<<maxEdges<<",\"universalImpossible\":"<<universalImpossible<<",\"minGuards\":";print(min);std::cout<<",\"safeCarrierLayouts\":";print(total);std::cout<<",\"safeAllHomeLayouts\":";print(universal);std::cout<<"}\n";
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}
}
