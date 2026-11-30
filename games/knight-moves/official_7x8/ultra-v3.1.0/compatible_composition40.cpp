// Exact finite compatible barrier preimages, composed across formations.
// All White scoring exits are allowed. No repetition in the predicate.
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using U=std::uint64_t;
constexpr U BOARD=(U(1)<<56)-1,HOME=BOARD^((U(1)<<28)-1),GOAL=BOARD^((U(1)<<49)-1);
U kn[56]{},line[56][56]{};bool aligned[56][56]{};
U bit(int x){return U(1)<<x;}
int pop(U& m){int x=std::countr_zero(m);m&=m-1;return x;}
void init(){
 for(int a=0;a<56;a++)for(int b=0;b<56;b++){
  int dx=std::abs(a%7-b%7),dy=std::abs(a/7-b/7);
  if(dx*dy==2)kn[a]|=bit(b);
  if(a==b||(dx&&dy))continue;
  aligned[a][b]=true;int s=dx?1:7;
  for(int z=std::min(a,b)+s;z<std::max(a,b);z+=s)line[a][b]|=bit(z);
 }
}
U reach(U own,U opp,int c){
 U seen=bit(c),todo=seen;
 while(todo){
  int x=pop(todo);U rest=own&~seen;
  while(rest){int y=pop(rest);if(aligned[x][y]&&!(line[x][y]&opp)){seen|=bit(y);todo|=bit(y);}}
 }
 return seen;
}
struct Q{U W,B;int w,c;};
struct Move{int kind,from,to;};
// No Black goal is possible in one move from a barrier-safe root.
bool safe(const Q&q){return q.w>=49||(q.c>=28&&!(reach(q.B,q.W,q.c)&~HOME));}
template<class F> bool everyBlack(const Q&q,F f){
 U p=reach(q.B,q.W,q.c)&~bit(q.c);
 while(p){int t=pop(p);Q z=q;z.c=t;if(!f(z,Move{0,q.c,t}))return false;}
 U src=q.B&~bit(q.c),empty=BOARD&~(q.W|q.B);
 while(src){int x=pop(src);U dst=kn[x]&empty;
  while(dst){int y=pop(dst);Q z=q;z.B=(q.B^bit(x))|bit(y);if(!f(z,Move{1,x,y}))return false;}}
 return true;
}
template<class F> bool someWhite(const Q&q,F f){
 U p=reach(q.W,q.B,q.w)&~bit(q.w);
 // At least one goal reachable iff a legal path reaches its first goal.
 // Goal is always accepted, so non-goal alternatives need not be explored.
 if(p&GOAL){Q z=q;U g=p&GOAL;z.w=pop(g);if(!f(z))throw std::runtime_error("goal must be safe");return true;}
 while(p){Q z=q;z.w=pop(p);if(f(z))return true;}
 U src=q.W&~bit(q.w),empty=BOARD&~(q.W|q.B);
 while(src){int x=pop(src);U dst=kn[x]&empty;
  while(dst){int y=pop(dst);Q z=q;z.W=(q.W^bit(x))|bit(y);if(f(z))return true;}}
 return false;
}
struct Key{U W,B;unsigned ctx;bool operator==(const Key&)const=default;};
struct Hash{std::size_t operator()(const Key&k)const{
 U h=k.W*0x9e3779b97f4a7c15ULL;h^=k.B*0xbf58476d1ce4e5b9ULL;
 h^=U(k.ctx)*0x94d049bb133111ebULL;return h^(h>>31);
}};
struct Solver{
 std::unordered_map<Key,bool,Hash> memo;U calls=0,hits=0,resets=0;
 static constexpr std::size_t CAP=1000000;
 static constexpr U LIMIT=50000000;
 bool scoring=false;
 bool eval(const Q&q,unsigned h,Move* witness=nullptr){
  if(calls==LIMIT)throw std::runtime_error("exact campaign visit budget exhausted");
  ++calls;if(!safe(q))return false;
  if(q.w>=49)return true;
  if(h==0)return !scoring;
  Key k{q.W,q.B,unsigned(q.w+56*q.c+3136*h)};
  if(!witness){auto i=memo.find(k);if(i!=memo.end()){++hits;return i->second;}}
  bool v=everyBlack(q,[&](const Q&z,Move b){
   bool ok=someWhite(z,[&](const Q&y){return eval(y,h-1);});
   if(!ok&&witness)*witness=b;
   return ok;
  });
  if(!witness){if(memo.size()==CAP){memo.clear();++resets;}memo.emplace(k,v);}
  return v;
 }
};
void squares(U x){std::cout<<'[';bool first=true;while(x){if(!first)std::cout<<',';first=false;std::cout<<pop(x);}std::cout<<']';}
template<class A> void print(const A&a){std::cout<<'[';bool first=true;for(auto x:a){if(!first)std::cout<<',';first=false;std::cout<<x;}std::cout<<']';}
void query(std::array<int,5>b,int c,int w,unsigned depth){
 U B=0;for(int x:b){if(x<0||x>=56||(B&bit(x)))throw std::runtime_error("invalid formation");B|=bit(x);}
 if(c<28||c>=56||!(B&bit(c))||w<0||w>=49||(B&bit(w))||(depth!=2&&depth!=4))throw std::runtime_error("invalid query");
 std::vector<int>free;for(int x=0;x<56;x++)if(!(B&bit(x))&&x!=w)free.push_back(x);
 Solver s,win;win.scoring=true;
 U total=0;std::array<U,5>survive{},score{};std::array<U,6272>families{};
 for(int i=0;i<47;i++)for(int j=i+1;j<48;j++)for(int k=j+1;k<49;k++)for(int l=k+1;l<50;l++){
  Q q{bit(w)|bit(free[i])|bit(free[j])|bit(free[k])|bit(free[l]),B,w,c};
  ++total;if(!safe(q))continue;++survive[0];
  if(!s.eval(q,1))continue;
  ++survive[1];
  Move m{};unsigned last=1;
  for(unsigned h=2;h<=depth;h++){
   if(!s.eval(q,h,h==2?&m:nullptr))break;
   ++survive[h];last=h;
  }
  if(last==1)++families[m.kind*3136+m.from*56+m.to];
  unsigned scoringRank=0;
  if(depth==4&&last==4){
   for(unsigned h=1;h<=4;h++)if(win.eval(q,h)){scoringRank=h;break;}
   ++score[scoringRank];
  }
  std::cout<<"{\"W\":";squares(q.W);std::cout<<",\"last\":"<<last<<",\"scoreRank\":"<<scoringRank<<",\"black\":";
  if(last!=1)std::cout<<"null";else std::cout<<"["<<m.kind<<','<<m.from<<','<<m.to<<']';
  std::cout<<"}\n";
 }
 std::cout<<"{\"summary\":true,\"total\":"<<total<<",\"depth\":"<<depth<<",\"survive\":";print(survive);
 std::cout<<",\"score\":";print(score);
 std::cout<<",\"calls\":"<<s.calls<<",\"hits\":"<<s.hits<<",\"resets\":"<<s.resets<<",\"scoreCalls\":"<<win.calls<<",\"families\":[";
 bool first=true;for(int i=0;i<6272;i++)if(families[i]){
  if(!first)std::cout<<',';
  first=false;
  std::cout<<'['<<i/3136<<','<<(i%3136)/56<<','<<i%56<<','<<families[i]<<']';
 }
 std::cout<<"]}\n";
}
int main(){try{
 init();std::array<int,5>b;int c,w;unsigned depth;
 while(std::cin>>b[0]){
  for(int i=1;i<5;i++)if(!(std::cin>>b[i]))throw std::runtime_error("truncated formation");
  if(!(std::cin>>c>>w>>depth))throw std::runtime_error("truncated query");
  query(b,c,w,depth);
 }
 if(!std::cin.eof())throw std::runtime_error("invalid input");
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}
}
