#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
struct Cell {int x,y; bool operator<(const Cell &o)const{return y!=o.y?y<o.y:x<o.x;}};
struct Placement {uint64_t bits; uint16_t id; array<unsigned char,5> cells;};
const string NAMES="FILNPTUVWXYZ";
const array<array<Cell,5>,12> SHAPES={{
 {{{1,0},{2,0},{0,1},{1,1},{1,2}}},  // F
 {{{0,0},{0,1},{0,2},{0,3},{0,4}}},  // I
 {{{0,0},{0,1},{0,2},{0,3},{1,3}}},  // L
 {{{0,0},{0,1},{1,1},{1,2},{1,3}}},  // N
 {{{0,0},{1,0},{0,1},{1,1},{0,2}}},  // P
 {{{0,0},{1,0},{2,0},{1,1},{1,2}}},  // T
 {{{0,0},{2,0},{0,1},{1,1},{2,1}}},  // U
 {{{0,0},{0,1},{0,2},{1,2},{2,2}}},  // V
 {{{0,0},{0,1},{1,1},{1,2},{2,2}}},  // W
 {{{1,0},{0,1},{1,1},{2,1},{1,2}}},  // X
 {{{0,0},{0,1},{0,2},{0,3},{1,1}}},  // Y
 {{{0,0},{1,0},{1,1},{1,2},{2,2}}}   // Z
}};
struct Solver {
 int W=0, n=0, max_solutions=2;
 uint64_t all=0, nodes=0, first_nodes=0;
 int solutions=0;
 array<vector<Placement>,60> by_first;
 array<char,60> board{}, witness{};
 vector<array<Cell,5>> transforms(int piece) {
  set<array<Cell,5>> uniq;
  for(int f=0;f<2;f++)for(int r=0;r<4;r++){
    array<Cell,5> a=SHAPES[piece];
    for(auto &c:a){ if(f)c.x=-c.x;for(int q=0;q<r;q++){int nx=-c.y; c.y=c.x;c.x=nx;} }
    int minx=100,miny=100;for(auto c:a){minx=min(minx,c.x);miny=min(miny,c.y);}
    for(auto &c:a){c.x-=minx;c.y-=miny;}sort(a.begin(),a.end());
    if(piece==1){ // official #1 straight pentomino is parallel to the 5-high divider
      bool vertical=true; for(auto c:a) if(c.x!=0)vertical=false;
      if(!vertical)continue;
    }
    uniq.insert(a);
  }
  return vector<array<Cell,5>>(uniq.begin(),uniq.end());
 }
 void prepare(int w) {
  W=w;n=5*w;all=(uint64_t(1)<<n)-1;nodes=0;first_nodes=0;solutions=0;
  for(auto &v:by_first)v.clear();board.fill('.'); witness.fill('.');
  for(int p=0;p<12;p++)for(auto orient:transforms(p)) {
    int ww=0,hh=0;for(auto c:orient){ww=max(ww,c.x+1);hh=max(hh,c.y+1);}
    for(int y=0;y+hh<=5;y++)for(int x=0;x+ww<=W;x++){
      Placement v{};v.id=p;
      int first=n;
      for(int j=0;j<5;j++){
        int idx=(y+orient[j].y)*W+x+orient[j].x;
        v.bits |= (uint64_t(1)<<idx);v.cells[j]=(unsigned char)idx;first=min(first,idx);
      }
      by_first[first].push_back(v);
    }
  }
  // Consistent order: pieces with fewer placements first, then piece index.
  array<int,12> totals{};for(int i=0;i<n;i++)for(const auto &p:by_first[i])totals[p.id]++;
  for(auto &v:by_first)stable_sort(v.begin(),v.end(),[&](const Placement&a,const Placement&b){
    if(totals[a.id]!=totals[b.id])return totals[a.id]<totals[b.id];return a.id<b.id;
  });
 }
 bool components_ok(uint64_t occupied) const{
  uint64_t rest=all&~occupied;
  while(rest){
    int start=__builtin_ctzll(rest);uint64_t frontier=uint64_t(1)<<start, component=frontier;
    while(frontier){
      uint64_t next=0;uint64_t a=frontier;
      while(a){int i=__builtin_ctzll(a);a&=a-1;int x=i%W,y=i/W;
        if(x>0)next|=uint64_t(1)<<(i-1);
        if(x+1<W)next|=uint64_t(1)<<(i+1);
        if(y>0)next|=uint64_t(1)<<(i-W);
        if(y+1<5)next|=uint64_t(1)<<(i+W);
      }
      frontier=next&rest&~component;component|=frontier;
    }
    if((__builtin_popcountll(component)%5)!=0)return false;
    rest &=~component;
  }
  return true;
 }
 void dfs(uint64_t occ, uint16_t used, uint16_t wanted){
  if(solutions>=max_solutions)return;
  nodes++;
  if(occ==all){
    solutions++;
    if(solutions==1){first_nodes=nodes;witness=board;}
    return;
  }
  if(!components_ok(occ))return;
  int first=__builtin_ctzll(all&~occ);
  for(const Placement &p:by_first[first]){
    uint16_t bit=uint16_t(1)<<p.id;
    if(!(wanted&bit)||(used&bit)||(p.bits&occ))continue;
    for(auto c:p.cells)board[c]=NAMES[p.id];
    dfs(occ|p.bits,used|bit,wanted);
    for(auto c:p.cells)board[c]='.';
    if(solutions>=max_solutions)return;
  }
 }
};
int main(int argc, char**argv){
 Solver s; long long grand_nodes=0;int solved=0,total=0,more=0,unique=0;
 cout << "width\tmask\tsolutions_2cap\tnodes_first\tnodes_checked\twitness\n";
 for(int k=3;k<=12;k++){
   s.prepare(k);
   for(int mask=1;mask<(1<<12);mask++){
     if(__builtin_popcount((unsigned)mask)!=k)continue;
     s.nodes=0; s.first_nodes=0; s.solutions=0; s.board.fill('.'); s.witness.fill('.');
     s.dfs(0,0,(uint16_t)mask);total++;
     if(s.solutions){solved++; if(s.solutions==1)unique++;else more++;}
     grand_nodes+=s.nodes;
     cout << k << '\t' << mask << '\t' << s.solutions << '\t' << s.first_nodes << '\t' << s.nodes << '\t';
     if(s.solutions)for(int i=0;i<s.n;i++)cout<<s.witness[i];
     cout << '\n';
   }
   cerr<<"width "<<k<<" complete total="<<total<<" solved="<<solved<<" unique="<<unique<<" nodes="<<grand_nodes<<endl;
 }
 cerr<<"DONE total "<<total<<" solved "<<solved<<" multi "<<more<<" unique "<<unique<<" nodes "<<grand_nodes<<endl;
}
