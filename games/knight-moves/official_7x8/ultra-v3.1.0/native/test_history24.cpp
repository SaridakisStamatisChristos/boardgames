#define main knight_cli_main
#include "engine.cpp"
#undef main
#include <cassert>
#include <random>
#include <vector>
#include <algorithm>
#include <iostream>
// Independent scan oracle; counts all actual states without hash lookup.
static int scan(const std::vector<State>& stack,const State&s){int n=0;for(auto&q:stack)n+=equal(s,q);return n;}
static State random_state(std::mt19937&r){int squares[56];for(int i=0;i<56;i++)squares[i]=i;std::shuffle(squares,squares+56,r);State s{};for(int p=0;p<2;p++){for(int i=0;i<5;i++)s.b[p]|=bit(squares[p*5+i]);s.ball[p]=squares[p*5];}s.turn=r()%2;s.queen=r()%2;return s;}
static void input_state(const State&s,int* out){for(int p=0;p<2;p++){U b=s.b[p];for(int i=0;i<5;i++)out[5*p+i]=take(b);out[10+p]=s.ball[p];}out[12]=s.turn;out[13]=s.queen;}
int main(){init();std::mt19937 rng(17381);rep_reset();std::vector<State> stack;std::vector<int> ids;
 // Worst legal history size plus path capacity, then exact rollback.
 for(int i=0;i<10001+96;i++){auto s=i%7==0&&!stack.empty()?stack[rng()%stack.size()]:random_state(rng);stack.push_back(s);ids.push_back(rep_push(s));assert(rep[ids.back()].count==scan(stack,s));}
 while(!stack.empty()){auto s=stack.back();int i=ids.back();assert(rep[i].count==scan(stack,s));rep_pop(i);stack.pop_back();ids.pop_back();}assert(repUsed==0);for(int x:repHead)assert(!x);
 // Deliberately produce a real bucket collision; identity is never the hash.
 State a=random_state(rng),b;do{b=random_state(rng);}while(equal(a,b)||rep_bucket(a)!=rep_bucket(b));int ai=rep_push(a),bi=rep_push(b);assert(ai!=bi);int ai2=rep_push(a);assert(ai2==ai&&rep[ai].count==2&&rep[bi].count==1);rep_pop(ai2);rep_pop(bi);rep_pop(ai);assert(!repUsed);
 // Interned prefixes: identical prefix is identical ID; different order and
 // multiplicity are different IDs. Force a real interning bucket collision.
 epoch=1;contextUsed=0;contextFull=false;I ac=context_add(0,a),bc=context_add(0,b);assert(ac!=bc&&ac==context_add(0,a));assert(context_add(ac,b)!=context_add(bc,a));assert(context_add(ac,a)!=ac);assert(context_add(CT_INVALID,a)==CT_INVALID);
 State c;I target=I(state_hash(a))&(CT_SIZE-1);do{c=random_state(rng);}while(equal(c,a)||(I(state_hash(c))&(CT_SIZE-1))!=target);assert(context_add(0,c)!=ac);assert(context_add(0,a)==ac);
 // Exhaust the actual configured pool. Existing keys still resolve; new
 // keys fail closed. No infinite probe; the next search resets its epoch.
 I parent=ac;while(contextUsed<CT_LIMIT){parent=context_add(parent,a);assert(parent!=CT_INVALID);}assert(context_add(parent,b)==CT_INVALID&&contextFull);assert(context_add(0,a)==ac);
 const int opening[]={1,2,3,4,5,50,51,52,53,54,3,52,0,1};for(int i=0;i<14;i++)input[i]=historyInput[i]=opening[i];assert(km_set_history(1)==0);km_set_cache(1);lastMode=0;lastHistory=true;assert(km_search(3,10000,100000,0)==0&&!output[43]&&!contextFull&&contextUsed<CT_LIMIT);assert(repUsed==1&&root_draw(readstate())==false);
 // Normal completion, a forced stop, then a different history and a true draw.
 int rootCount=repUsed;assert(km_search(10,10000,11,0)==0&&output[6]&&repUsed==rootCount);assert(km_search(3,10000,100000,0)==0&&repUsed==rootCount);
 for(int j=0;j<3;j++)for(int i=0;i<14;i++)historyInput[14*j+i]=opening[i];assert(km_set_history(3)==0);assert(km_search(5,10000,100000,0)==0&&output[0]==0&&output[1]==0&&root_draw(readstate()));
 // Force epoch wrap; all context and TT entries must be invalidated together.
 km_set_cache(0);assert(km_set_history(1)==0);epoch=0xffffffffu;assert(km_search(3,10000,100000,0)==0&&epoch==1);int score=output[1];km_set_cache(1);assert(km_search(3,10000,100000,0)==0&&output[43]&&output[1]==score);
 // Verify selective history mode does not intern or reuse exact entries.
 assert(km_set_history(0)==0);km_set_cache(1);assert(km_search(3,10000,100000,3)==0&&!output[43]&&contextUsed==0&&repUsed==1);
 // Both inclusive and exclusive history: root count is added exactly once.
 State root=readstate();int legal[40];assert(gen(root,legal)>0);State child=step(root,legal[0]);input_state(child,historyInput);assert(km_set_history(1)==0);assert(km_search(3,10000,100000,0)==0&&repUsed==2);assert(!root_draw(a));
 rep_reset();rep_push(a);assert(!root_draw(b));rep_push(b);assert(!root_draw(b));
 // The search must stop the PV at a draw rather than follow an old score.
 const int forced[]={1,3,4,7,36,16,29,40,52,54,1,16,0,1};for(int i=0;i<14;i++)input[i]=forced[i];State f=readstate(),draw=step(f,4096+1*64+3);input_state(draw,historyInput);input_state(draw,historyInput+14);input_state(f,historyInput+28);assert(km_set_history(3)==0);assert(km_search(4,10000,100000,0)==0&&output[1]==0&&output[0]==4096+1*64+3&&output[9]==1);
 // Exercise the uncached path in an actual recursive search after saturation.
 assert(km_set_history(0)==0);input_state(root,input);km_set_cache(0);assert(km_search(3,10000,100000,0)==0);I rc=root_context(root);nodes=hits=cutoffs=stopped=0;maxnodes=100000;deadline=clock_ms()+10000;for(auto&r:hist)for(int&i:r)i=0;for(int&i:killer)i=0;int expected=neg(child,2,-INF,INF,1,0,rc);assert(!stopped&&repUsed==1);parent=rc;while(contextUsed<CT_LIMIT){parent=context_add(parent,a);assert(parent!=CT_INVALID);}assert(context_add(parent,b)==CT_INVALID);nodes=hits=cutoffs=stopped=0;for(auto&r:hist)for(int&i:r)i=0;for(int&i:killer)i=0;int fallback=neg(child,2,-INF,INF,1,0,CT_INVALID);assert(!stopped&&fallback==expected&&hits==0&&repUsed==1);
 std::cout<<"PASS: 10097 history/path entries, scan oracle, real collisions, pool exhaustion and fallback, interruption, draw, epoch wrap, selective and exclusive history\n";
}
