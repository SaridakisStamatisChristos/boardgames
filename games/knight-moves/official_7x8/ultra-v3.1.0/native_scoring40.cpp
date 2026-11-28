#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <charconv>
#include <filesystem>
#include <limits>
#include <sstream>
#include <iostream>
#include <fstream>
#include <unordered_set>
#include <string>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using U=uint64_t;
constexpr U BOARD=(1ULL<<56)-1, GOAL[2]={127ULL<<49,127ULL};
U KN[56],LINE[2][56][56];int REV[56],R7[128],DIST[2][56];
int pop(U& m){int x=std::countr_zero(m);m&=m-1;return x;}
U reflect(U m){U r=0;for(int i=0;i<8;i++){r|=U(R7[m&127])<<(7*i);m>>=7;}return r;}
void init(){for(int a=0;a<128;a++)for(int i=0;i<7;i++)if(a&(1<<i))R7[a]|=1<<(6-i);for(int a=0;a<56;a++){REV[a]=a/7*7+6-a%7;DIST[0][a]=1+(8-a/7)/2;DIST[1][a]=1+(a/7+1)/2;for(int b=0;b<56;b++){int dx=b%7-a%7,dy=b/7-a/7;if(abs(dx)*abs(dy)==2)KN[a]|=1ULL<<b;for(int g=0;g<2;g++){LINE[g][a][b]=~0ULL;if(a==b)continue;if(dx&&dy&&(g==1||abs(dx)!=abs(dy)))continue;int ds=(dx>0)-(dx<0)+7*((dy>0)-(dy<0));U l=0;for(int i=1;i<std::max(abs(dx),abs(dy));i++)l|=1ULL<<(a+i*ds);LINE[g][a][b]=l;}}}}
struct State{U b[2];int ball[2],turn;};
struct Key{U a,b;bool operator==(const Key&)const=default;};
struct Hash{size_t operator()(const Key&k)const{auto mix=[](U x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);};return mix(k.a)^std::rotl(mix(k.b),23);}};
struct Move{int from,to;bool pass;int score;};
struct Entry{uint16_t move;bool value;};
struct Search{
 int g,owner=0;bool mirror;U budget,visited=0,hits=0,leaves=0,cutoffs=0;std::array<std::unordered_map<Key,Entry,Hash>,32> cache;
 U targets(const State&s,int p){U seen=1ULL<<s.ball[p],todo=seen;while(todo){int a=pop(todo);if((1ULL<<a)&GOAL[p])continue;U bs=s.b[p]&~seen;while(bs){int b=pop(bs);if(!(LINE[g][a][b]&s.b[1-p])){seen|=1ULL<<b;todo|=1ULL<<b;}}}return seen&~(1ULL<<s.ball[p]);}
 int front(U b,int p){return p==0?(63-std::countl_zero(b))/7:7-std::countr_zero(b)/7;}
 int leaf(const State&s,int d){if((1ULL<<s.ball[0])&GOAL[0])return owner==0;if((1ULL<<s.ball[1])&GOAL[1])return owner==1;int turns=(d+(s.turn==owner))/2;U b=s.b[owner];int bound=99;while(b){int x=pop(b);bound=std::min(bound,DIST[owner][x]+(x==s.ball[owner]));}if(bound>turns)return 0;if(s.turn==owner&&d<=2)return bool(targets(s,owner)&GOAL[owner]);return -1;}
 Key key(const State&s,bool&flip){Key k{s.b[0]|(U(s.ball[0])<<56)|(U(s.turn)<<62),s.b[1]|(U(s.ball[1])<<56)};flip=false;if(mirror){Key r{reflect(s.b[0])|(U(REV[s.ball[0]])<<56)|(U(s.turn)<<62),reflect(s.b[1])|(U(REV[s.ball[1]])<<56)};if(r.a<k.a||(r.a==k.a&&r.b<k.b)){k=r;flip=true;}}return k;}
 State apply(State s,Move m){int p=s.turn;if(m.pass)s.ball[p]=m.to;else s.b[p]^=(1ULL<<m.from)|(1ULL<<m.to);s.turn^=1;return s;}
 int moves(const State&s,std::array<Move,40>&a){int n=0,p=s.turn;U pass=targets(s,p);int f=front(s.b[p],p);while(pass){int z=pop(pass);a[n++]={s.ball[p],z,true,f};}U bs=s.b[p]&~(1ULL<<s.ball[p]),occ=s.b[0]|s.b[1];while(bs){int x=pop(bs);U ts=KN[x]&~occ;while(ts){int z=pop(ts);a[n++]={x,z,false,front(s.b[p]^(1ULL<<x)^(1ULL<<z),p)};}}if(n<=0||n>36)throw std::runtime_error("mobility or move capacity violation");std::stable_sort(a.begin(),a.begin()+n,[](Move x,Move y){return x.score>y.score;});return n;}
 uint16_t encode(Move m,bool flip){return uint16_t((flip?REV[m.from]:m.from)|((flip?REV[m.to]:m.to)<<6)|(m.pass<<12));}
 int visit(const State&s,int d){if(visited==budget){cutoffs++;return -1;}visited++;int v=leaf(s,d);if(v>=0){leaves++;return v;}bool flip;Key k=key(s,flip);auto&tab=cache[d];auto it=tab.find(k);if(it!=tab.end()){hits++;return it->second.value;}bool own=s.turn==owner;std::array<Move,40>a;int n=moves(s,a);for(int i=0;i<n;i++){int x=visit(apply(s,a[i]),d-1);if(x==own){tab.emplace(k,Entry{encode(a[i],flip),own});return own;}if(x<0)return -1;}tab.emplace(k,Entry{65535,!own});return !own;}
 std::string squares(U b){std::string r;while(b){if(!r.empty())r+=",";r+=std::to_string(pop(b));}return r;}
 std::string boardkey(const State&s){return std::string(g==0?"queen":"straight")+":"+std::to_string(s.turn)+":"+std::to_string(s.ball[0])+","+std::to_string(s.ball[1])+":"+squares(s.b[0])+":"+squares(s.b[1]);}
 std::string boardjson(const State&s){return "{\"blocks\":[["+squares(s.b[0])+"],["+squares(s.b[1])+"]],\"balls\":["+std::to_string(s.ball[0])+","+std::to_string(s.ball[1])+"],\"turn\":"+std::to_string(s.turn)+",\"geometry\":\""+(g==0?"queen":"straight")+"\"}";}
 std::string movejson(Move m){return "{\"kind\":\""+std::string(m.pass?"pass":"block")+"\",\"from\":"+std::to_string(m.from)+",\"to\":"+std::to_string(m.to)+"}";}
 Move decode(uint16_t m,bool flip){int a=m&63,b=(m>>6)&63;return {flip?REV[a]:a,flip?REV[b]:b,bool((m>>12)&1),0};}
 void certificate(const State&root,int d,int v,const std::string&file){const std::string tmp=file+".tmp";std::ofstream out(tmp);if(!out)throw std::runtime_error("output failed");out<<"{\"version\":1,\"method\":\"bounded-adversarial-scoring\",\"rule\":\"finite horizon; no repetition; fixed owner must score by horizon\",\"state\":"<<boardjson(root)<<",\"owner\":"<<owner<<",\"depth\":"<<d<<",\"budget\":"<<budget<<",\"visited\":"<<visited<<",\"hits\":"<<hits<<",\"leaves\":"<<leaves<<",\"cutoffs\":"<<cutoffs<<",\"cacheEntries\":"<<size()<<",\"value\":"<<(v<0?"null":v?"true":"false")<<",\"entries\":[";
  std::array<std::unordered_set<Key,Hash>,32> seen;U count=0;
  auto emit=[&](auto&&self,const State&s,int rem)->void{int l=leaf(s,rem);if(l>=0){if(l!=v)throw std::runtime_error("wrong leaf");return;}Key exact{s.b[0]|(U(s.ball[0])<<56)|(U(s.turn)<<62),s.b[1]|(U(s.ball[1])<<56)};if(!seen[rem].insert(exact).second)return;bool flip;auto k=key(s,flip);auto it=cache[rem].find(k);if(it==cache[rem].end()||it->second.value!=v)throw std::runtime_error("missing proof");bool existential=(s.turn==owner)==bool(v);if(existential!=(it->second.move!=65535))throw std::runtime_error("wrong obligation");std::array<Move,40>a;int n=moves(s,a);Move m{};if(existential){m=decode(it->second.move,flip);if(!std::any_of(a.begin(),a.begin()+n,[&](Move z){return z.from==m.from&&z.to==m.to&&z.pass==m.pass;}))throw std::runtime_error("illegal witness");}
   if(count++)out<<",";
   out<<"{\"key\":\""<<boardkey(s)<<"\",\"remaining\":"<<rem<<",\"move\":"<<(existential?movejson(m):"null")<<"}";
   if(existential)self(self,apply(s,m),rem-1);else for(int i=0;i<n;i++)self(self,apply(s,a[i]),rem-1);
  };if(v>=0)emit(emit,root,d);if(count>visited)throw std::runtime_error("certificate bound");out<<"]}\n";out.close();if(!out)throw std::runtime_error("write failed");std::filesystem::rename(tmp,file);std::cout<<" certificate="<<count;
 }
 U size(){U n=0;for(auto&c:cache)n+=c.size();return n;}
};
State opening(){return {{62ULL,62ULL<<49},{3,52},0};}
U parseNumber(const char* x,U lo,U hi){
 U n=0;std::string t(x);auto z=std::from_chars(t.data(),t.data()+t.size(),n);
 if(z.ec!=std::errc{}||z.ptr!=t.data()+t.size()||n<lo||n>hi)throw std::runtime_error("invalid numeric argument");
 return n;
}
bool valid(const State&s){
 return s.turn>=0&&s.turn<=1&&s.ball[0]>=0&&s.ball[0]<56&&s.ball[1]>=0&&s.ball[1]<56
 &&!(s.b[0]&s.b[1])&&!(s.b[0]&~BOARD)&&!(s.b[1]&~BOARD)
 &&std::popcount(s.b[0])==5&&std::popcount(s.b[1])==5
 &&(s.b[0]&(1ULL<<s.ball[0]))&&(s.b[1]&(1ULL<<s.ball[1]))
 &&!((GOAL[0]&(1ULL<<s.ball[0]))&&(GOAL[1]&(1ULL<<s.ball[1])));
}
int rules(){
 // Strict numeric line protocol: geometry, turn, owner, depth, two masks, two carriers.
 // Each output contains exact legal successor positions; terminal positions have no moves.
 std::string line;
 while(std::getline(std::cin,line)){
  std::istringstream in(line);int g,p,owner,d,a,b;U x,y;std::string tail;
  if(!(in>>g>>p>>owner>>d>>x>>y>>a>>b)||(in>>tail)||g<0||g>1||owner<0||owner>1||d<0||d>4)throw std::runtime_error("invalid rule query");
  State s{{x,y},{a,b},p};if(!valid(s))throw std::runtime_error("invalid board");
  Search z;z.g=g;z.owner=owner;z.budget=200000;z.mirror=true;
  const int value=z.visit(s,d);std::cout<<"{\"value\":"<<value<<",\"moves\":[";
  if(!(GOAL[0]&(1ULL<<a))&&!(GOAL[1]&(1ULL<<b))){
   std::array<Move,40> ms;int n=z.moves(s,ms);
   for(int i=0;i<n;i++){if(i)std::cout<<",";std::cout<<"{\"move\":"<<z.movejson(ms[i])<<",\"state\":"<<z.boardjson(z.apply(s,ms[i]))<<"}";}
  }
  std::cout<<"]}"<<std::endl;
 }return 0;
}
int main(int argc,char**argv){try{
 init();if(argc==2&&std::string(argv[1])=="--rules")return rules();
 if(argc<5||argc>6)throw std::runtime_error("usage: native_scoring40 GEOMETRY DEPTH BUDGET SYMMETRY [OUTPUT]");
 int g=int(parseNumber(argv[1],0,1)),d=int(parseNumber(argv[2],1,21));
 U cap=parseNumber(argv[3],1,argc==6?6000000:60000000);bool sym=parseNumber(argv[4],0,1);
 if(argc==6&&(d<2||d>20||!sym||!std::filesystem::is_directory(argv[5])))throw std::runtime_error("invalid certificate mode");
Search s;s.g=g;s.budget=cap;s.mirror=sym;auto t=std::chrono::steady_clock::now();if(argc==5){int v=s.visit(opening(),d);double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();std::cout<<"geometry="<<g<<" depth="<<d<<" mirror="<<sym<<" result="<<v<<" visited="<<s.visited<<" hits="<<s.hits<<" cache="<<s.size()<<" leaves="<<s.leaves<<" cutoffs="<<s.cutoffs<<" sec="<<sec<<std::endl;return 0;}
 std::array<Move,40>a;auto root=opening();int n=s.moves(root,a);if(n!=18)throw std::runtime_error("opening move count");std::unordered_set<Key,Hash>seen;int idx=0;for(int i=0;i<n;i++){State q=s.apply(root,a[i]);bool flip;Key k=s.key(q,flip);if(!seen.insert(k).second)continue;Search child;child.g=g;child.budget=cap;child.mirror=sym;auto t0=std::chrono::steady_clock::now();int v=child.visit(q,d-1);std::cout<<"geometry="<<g<<" horizon="<<d<<" orbit="<<idx<<" first="<<s.movejson(a[i])<<" value="<<v<<" visited="<<child.visited;child.certificate(q,d-1,v,std::string(argv[5])+"/"+std::to_string(g)+"-"+std::to_string(d)+"-"+std::to_string(idx)+".json");std::cout<<" sec="<<std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count()<<std::endl;idx++;}if(idx!=(sym?9:18))throw std::runtime_error("opening orbit count");return 0;
 }catch(const std::exception&e){std::cerr<<e.what()<<std::endl;return 2;}
}
