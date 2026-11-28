// Knight Moves Ultra: shared C++23 kernel, native or freestanding WebAssembly.
using U=unsigned long long; using I=unsigned int;
#ifdef __wasm__
extern "C" __attribute__((import_module("env"),import_name("now"))) double clock_ms();
extern "C" void *memset(void*p,int x,unsigned long n){auto*q=(unsigned char*)p;while(n--)*q++=(unsigned char)x;return p;}
extern "C" void *memcpy(void*p,const void*q,unsigned long n){auto*a=(unsigned char*)p;auto*b=(const unsigned char*)q;while(n--)*a++=*b++;return p;}
#else
#include <chrono>
#include <iostream>
#include <sstream>
#include <string>
#include <charconv>
static double clock_ms(){return std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now().time_since_epoch()).count();}
#endif
#include "model.h"
constexpr int N=56,MATE=100000,INF=200000,TS=1<<18;
static U knight[N],line[N][N],rankmask[2];static unsigned char geom[N][N],dist[N][N];static bool ready=false;
static int ab(int x){return x<0?-x:x;}static int mx(int a,int b){return a>b?a:b;}static int mn(int a,int b){return a<b?a:b;}static int sg(int x){return (x>0)-(x<0);}static int pop(U b){return __builtin_popcountll(b);}static int take(U &b){int x=__builtin_ctzll(b);b&=b-1;return x;}static U bit(int x){return 1ULL<<x;}static int adv(int p,int x){return p?7-x/7:x/7;}static bool goal(int p,int x){return adv(p,x)==7;}
struct State{U b[2];int ball[2],turn,queen;};
static void init(){if(ready)return;ready=true;rankmask[0]=127ULL<<49;rankmask[1]=127;for(int a=0;a<N;a++)for(int b=0;b<N;b++){int x=b%7-a%7,y=b/7-a/7;if(ab(x)*ab(y)==2)knight[a]|=bit(b);if(a!=b&&(!x||!y||ab(x)==ab(y))){geom[a][b]=x&&y?2:1;for(int i=1;i<mx(ab(x),ab(y));i++)line[a][b]|=bit(a+i*(sg(x)+7*sg(y)));}dist[a][b]=a==b?0:ab(x)*ab(y)==2?1:99;}for(int k=0;k<N;k++)for(int i=0;i<N;i++)for(int j=0;j<N;j++)dist[i][j]=(unsigned char)mn(dist[i][j],dist[i][k]+dist[k][j]);}
static bool can(const State&s,int p,int a,int b){return geom[a][b]&&geom[a][b]<=s.queen+1&&!(line[a][b]&s.b[1-p]);}
static U reach(const State&s,int p,int ball,U allowed){U seen=bit(ball),q=seen;while(q){int x=take(q);if(goal(p,x))continue;U left=allowed&~seen;while(left){int y=take(left);if(can(s,p,x,y)){seen|=bit(y);q|=bit(y);}}}return seen;}
static int terminal(const State&s){if(goal(0,s.ball[0]))return 0;if(goal(1,s.ball[1]))return 1;return -1;}
// encoding = from*64+to + 4096 for pass; 0 is never a legal move.
static int gen(const State&s,int*out){if(terminal(s)>=0)return 0;int p=s.turn,n=0;U rs=reach(s,p,s.ball[p],s.b[p])&~bit(s.ball[p]);while(rs){int y=take(rs);out[n++]=4096+s.ball[p]*64+y;}U b=s.b[p]&~bit(s.ball[p]),occ=s.b[0]|s.b[1];while(b){int a=take(b);U dest=knight[a]&~occ;while(dest)out[n++]=a*64+take(dest);}return n;}
static State step(State s,int m){int p=s.turn,a=(m>>6)&63,b=m&63;if(m&4096)s.ball[p]=b;else s.b[p]^=bit(a)|bit(b);s.turn^=1;return s;}
static bool threat(const State&s,int p){return (s.b[p]&rankmask[p])&&(reach(s,p,s.ball[p],s.b[p])&rankmask[p]);}
static int graphWeights[5]={5,-9,-12,8,-5};
static int side(const State&s,int p,int strategy){int ball=s.ball[p],best=adv(p,ball),sum=0,front=0,mob=0,links=0;U rs=reach(s,p,ball,s.b[p]),b=s.b[p],occ=s.b[0]|s.b[1],q=rs;while(q)best=mx(best,adv(p,take(q)));while(b){int x=take(b),v=adv(p,x);sum+=v;front=mx(front,v);if(x!=ball)mob+=pop(knight[x]&~occ);U rem=b;while(rem)links+=can(s,p,x,take(rem));}int v=40*adv(p,ball)+36*best+9*front+5*sum+2*mob+3*links+2*(3-ab(3-ball%7))+3*(pop(rs)-1)+(best==7?420:0);
 if(strategy){int redundancy=0,art=0,goalDist=99,forward=0,intercept=0;U t=rs&~bit(ball);while(t){int x=take(t);U without=reach(s,p,ball,s.b[p]&~bit(x));art+=pop(rs&~without&~bit(x));if(adv(p,x)>adv(p,ball))forward++;U neighbors=s.b[p]&~bit(x);int degree=0;while(neighbors)degree+=can(s,p,x,take(neighbors));redundancy+=mx(0,degree-1);}U pieces=s.b[p]&~bit(ball);while(pieces){int x=take(pieces);U g=rankmask[p]&~occ; if(goal(p,x))goalDist=0;while(g)goalDist=mn(goalDist,dist[x][take(g)]);}if(goalDist==99)goalDist=8;
 // Opposing knight destinations on the interior of a live pass line.
 U opp=s.b[1-p]&~bit(s.ball[1-p]),danger=0;while(opp)danger|=knight[take(opp)]&~occ;U a=rs;while(a){int x=take(a);U c=a;while(c){int y=take(c);if(can(s,p,x,y)&& (line[x][y]&danger))intercept++;}}
 v+=graphWeights[0]*redundancy+graphWeights[1]*art+graphWeights[2]*goalDist+graphWeights[3]*forward+graphWeights[4]*intercept;
 }return v;}
static int accum[2][WIDTH];static bool neuralMode=false;
static void adjust(int perspective,int channel,int square,int sign){int index=56*channel+(perspective?55-square:square);for(int j=0;j<WIDTH;j++)accum[perspective][j]+=sign*NW[index][j];}
static void seed_accum(const State&s){for(int p=0;p<2;p++){for(int j=0;j<WIDTH;j++)accum[p][j]=NB[j]+s.queen*NW[224][j];for(int c=0;c<2;c++){int owner=p^c;U b=s.b[owner];while(b)adjust(p,c,take(b),1);adjust(p,c+2,s.ball[owner],1);}}}
static void delta(const State&s,int m,int sign){if(!neuralMode)return;int a=(m>>6)&63,b=m&63;for(int p=0;p<2;p++){int c=(s.turn^p)+((m&4096)?2:0);adjust(p,c,a,-sign);adjust(p,c,b,sign);}}
struct AccGuard{const State&s;int m;AccGuard(const State&q,int a):s(q),m(a){delta(s,m,1);}~AccGuard(){delta(s,m,-1);}};
static int neural_value(int p){long long z=(long long)NVB*1024;for(int j=0;j<WIDTH;j++)z+=(long long)mn(1024,mx(0,accum[p][j]))*NV[j];double x=z/1048576.0;double y=x>=3?1:x<=-3?-1:x*(27+x*x)/(27+9*x*x);return (int)(800*y);}
static int eval(const State&s,int strategy){int v=side(s,s.turn,strategy)-side(s,1-s.turn,strategy);if(neuralMode)v=(3*v+2*neural_value(s.turn))/5;return v;}
struct Entry{U b0,b1;I meta,epoch;int depth,value,flag,move;I context;};static_assert(__is_trivial(Entry),"TT must not acquire WASM per-export constructors");static Entry tt[TS];static I epoch=0;static bool keepCache=false;static int lastMode=-1,lastWeights[5]={};static bool lastHistory=false;
static I meta(const State&s,int ext){return (I)(s.ball[0]|s.ball[1]<<6|s.turn<<12|s.queen<<13|ext<<14);}
static U mix(U x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
static U state_hash(const State&s,int ext=0){return mix(s.b[0])^mix(s.b[1]+0x9e3779b97f4a7c15ULL)^mix(meta(s,ext));}
static Entry& slot(const State&s,int ext,I context=0){return tt[(state_hash(s,ext)^mix(context))&(TS-1)];}
static bool match(const Entry&e,const State&s,int ext,I context=0){return e.epoch==epoch&&e.b0==s.b[0]&&e.b1==s.b[1]&&e.meta==meta(s,ext)&&e.context==context;}
static int enc(int v,int ply){return v>99000?v+ply:v< -99000?v-ply:v;}static int dec(int v,int ply){return v>99000?v-ply:v< -99000?v+ply:v;}
static int input[14],output[80],legalbuf[40];
static int historyInput[10001*14];static State historyStates[10001];static int historyCount=-1;
static bool equal(const State&a,const State&b){return a.b[0]==b.b[0]&&a.b[1]==b.b[1]&&meta(a,0)==meta(b,0);}
// Exact-key repetition counts. Base history is loaded once per search; the
// DFS stack inserts/removes at bucket heads in LIFO order. No hash-only identity.
constexpr int REP_BUCKETS=1<<14,REP_CAP=10001+1+96;
struct RepEntry{State s;int count,next;};static RepEntry rep[REP_CAP+1];static int repHead[REP_BUCKETS],repUsed;
static int rep_bucket(const State&s){return int(state_hash(s)&(REP_BUCKETS-1));}
static void rep_reset(){for(int&i:repHead)i=0;repUsed=0;}
static int rep_push(const State&s){int b=rep_bucket(s);for(int i=repHead[b];i;i=rep[i].next)if(equal(rep[i].s,s)){++rep[i].count;return i;}int i=++repUsed;rep[i]={s,1,repHead[b]};repHead[b]=i;return i;}
static void rep_pop(int i){if(--rep[i].count==0){repHead[rep_bucket(rep[i].s)]=rep[i].next;--repUsed;}}
struct RepGuard{int i;explicit RepGuard(const State&s):i(historyCount>=0?rep_push(s):0){}~RepGuard(){if(i)rep_pop(i);}bool draw()const{return i&&rep[i].count>=3;}};
// Exact interned ordered prefixes, deliberately more conservative than a
// multiset equivalence. IDs never alias within an epoch. A saturated pool
// fails closed (no score reuse) and is cleared with the TT next search.
constexpr I CT_SIZE=1<<17,CT_LIMIT=CT_SIZE/2,CT_INVALID=~I(0);
struct Context{U b0,b1;I meta,parent,epoch;};static_assert(__is_trivial(Context),"context pool must remain trivially initialized");static Context contexts[CT_SIZE];static I contextUsed=0;static bool contextFull=false;
static I context_add(I parent,const State&s){if(parent==CT_INVALID)return CT_INVALID;I i=I(state_hash(s)^mix(parent))&(CT_SIZE-1);for(;;i=(i+1)&(CT_SIZE-1)){Context&c=contexts[i];if(c.epoch!=epoch){if(contextUsed>=CT_LIMIT){contextFull=true;return CT_INVALID;}c={s.b[0],s.b[1],meta(s,0),parent,epoch};++contextUsed;return i+1;}if(c.parent==parent&&c.b0==s.b[0]&&c.b1==s.b[1]&&c.meta==meta(s,0))return i+1;}}
static I root_context(const State&s,bool selective=false){I context=0;if(historyCount<0)return context;if(selective)context=CT_INVALID;rep_reset();for(int i=0;i<historyCount;i++){rep_push(historyStates[i]);context=context_add(context,historyStates[i]);}if(historyCount==0||!equal(s,historyStates[historyCount-1])){rep_push(s);context=context_add(context,s);}return context;}
static bool root_draw(const State&s){for(int i=repHead[rep_bucket(s)];i;i=rep[i].next)if(equal(s,rep[i].s))return rep[i].count>=3;return false;}
// Reproducible search ablations: 1=root PVS, 2=two killers,
// 4=bounded history gravity, 8=countermove. Default is held-out winner.
// Selective LMR retains its original order, since order affects reductions.
#ifndef ORDER_VARIANT
#define ORDER_VARIANT 15
#endif
static int hist[2][8192],killer[96],killer2[96],countermove[2][8192];static int nodes,hits,cutoffs,stopped,maxnodes,strategy,extensions,lmr,extCount,researches;static double deadline;
static bool stop(){if(nodes>=maxnodes||clock_ms()>=deadline){stopped=1;return true;}return false;}
static int priority(const State&s,int m,int ttmove,int ply,int previous=0){int p=s.turn,a=(m>>6)&63,b=m&63,v=(m&4096)?(goal(p,b)?500000:100+35*(adv(p,b)-adv(p,a))):8*(adv(p,b)-adv(p,a))+12*adv(p,b);if(lmr)return v+(ttmove==m?100000000:0)+(killer[ply]==m?80:0)+mn(500,hist[p][m]);
 return v+(ttmove==m?100000000:0)+(killer[ply]==m?((ORDER_VARIANT&2)?220:80):((ORDER_VARIANT&2)&&killer2[ply]==m?140:0))+((ORDER_VARIANT&8)&&previous&&countermove[p][previous]==m?100:0)+((ORDER_VARIANT&4)?hist[p][m]/8:mn(500,hist[p][m]));}
static void order(const State&s,int*m,int n,int ttmove,int ply,int previous=0){int score[40];for(int i=0;i<n;i++)score[i]=priority(s,m[i],ttmove,ply,previous);for(int i=1;i<n;i++){int x=m[i],v=score[i],j=i;while(j&&score[j-1]<v){m[j]=m[j-1];score[j]=score[j-1];j--;}m[j]=x;score[j]=v;}}
static int neg(const State&s,int d,int a,int b,int ply,int ext,I parent=0,int previous=0){if(nodes>=maxnodes){stopped=1;return 0;}nodes++;if((nodes&255)==0&&stop())return 0;int w=terminal(s);if(w>=0)return w==s.turn?MATE-ply:-MATE+ply;int ms[40],n=gen(s,ms);if(!n)return -MATE+ply;RepGuard repetition(s);if(repetition.draw())return 0;if(threat(s,s.turn))return MATE-ply-1;
 // Only extend the frontier when the opponent can win on its next turn.
 if(!d&&ext&&extensions&&threat(s,1-s.turn)){d=1;ext--;extCount++;}if(!d)return eval(s,strategy);
 I context=historyCount<0?0:context_add(parent,s);bool cacheable=context!=CT_INVALID&&(historyCount<0||!lmr);Entry &e=slot(s,ext,context);bool found=cacheable&&match(e,s,ext,context);int tm=found?e.move:0,aa=a,bb=b;
 // Exact extension budget is in the key; LMR is selective, so use only move ordering there.
 bool exactTT=!lmr&&cacheable;
 if(exactTT&&found&&e.depth==d){int v=dec(e.value,ply);if(!e.flag||(e.flag==1&&v>=b)||(e.flag==-1&&v<=a)){hits++;return v;}}
 order(s,ms,n,tm,ply,previous);int v=-INF,bm=ms[0];for(int i=0;i<n;i++){int m=ms[i],z;State q=step(s,m);AccGuard guard(s,m);if(i==0)z=-neg(q,d-1,-b,-a,ply+1,ext,context,m);else{int reduction=lmr&&d>=4&&i>=5&&!(m&4096)&&!threat(s,1-s.turn)&&!threat(q,s.turn)?1:0;z=-neg(q,d-1-reduction,-a-1,-a,ply+1,ext,context,m);if(reduction&&z>a)z=-neg(q,d-1,-a-1,-a,ply+1,ext,context,m);if(z>a&&z<b){researches++;z=-neg(q,d-1,-b,-a,ply+1,ext,context,m);}}if(stopped)return 0;if(z>v){v=z;bm=m;}a=mx(a,v);if(a>=b){cutoffs++;if(!lmr&&(ORDER_VARIANT&2)&&killer[ply]!=m)killer2[ply]=killer[ply];killer[ply]=m;
 if(!lmr&&(ORDER_VARIANT&8)&&previous)countermove[s.turn][previous]=m;
 // Signed bounded history: reward cutoff and penalize earlier failed moves.
 // |h| <= 4096 by construction; bonus <= 1024, product fits int.
 if(!lmr&&(ORDER_VARIANT&4)){int bonus=mn(1024,32*d*d);auto update=[&](int move,int b){int &h=hist[s.turn][move];h+=b-h*ab(b)/4096;};update(m,bonus);for(int j=0;j<i;j++)update(ms[j],-bonus/2);}else hist[s.turn][m]=mn(100000,hist[s.turn][m]+d*d);break;}}
 // Bound is valid only for this exact search profile; key compares entire state.
 if(cacheable&&(!match(e,s,ext,context)||e.depth<=d)){e={s.b[0],s.b[1],meta(s,ext),epoch,d,enc(v,ply),v<=aa?-1:v>=bb?1:0,bm,context};}return v;}
static State readstate(const int* in=input){State s{};for(int p=0;p<2;p++)for(int i=0;i<5;i++)s.b[p]|=bit(in[5*p+i]);s.ball[0]=in[10];s.ball[1]=in[11];s.turn=in[12];s.queen=in[13];return s;}
static bool valid(const int* input=::input){U b=0;for(int i=0;i<10;i++){int x=input[i];if(x<0||x>=56||(b&bit(x)))return false;b|=bit(x);}for(int p=0;p<2;p++){bool f=false;for(int i=0;i<5;i++)f|=input[5*p+i]==input[10+p];if(!f)return false;}return (input[12]==0||input[12]==1)&&(input[13]==0||input[13]==1)&&!(goal(0,input[10])&&goal(1,input[11]));}
extern "C" void km_set_cache(int on){keepCache=on!=0;}
extern "C" int* km_weights(){return graphWeights;}
extern "C" int* km_history(){return historyInput;}
extern "C" int km_set_history(int n){historyCount=-1;if(n< -1||n>10001)return -1;for(int i=0;i<n;i++){int* p=historyInput+14*i;if(!valid(p))return -1;historyStates[i]=readstate(p);}historyCount=n;return 0;}
extern "C" int* km_input(){return input;}extern "C" int* km_output(){return output;}extern "C" int* km_moves(){return legalbuf;}extern "C" int km_legal(){init();return valid()?gen(readstate(),legalbuf):-1;}extern "C" int km_eval(int mode){init();if(!valid()||mode<0||mode>4)return 0;for(int w:graphWeights)if(w< -100||w>100)return 0;State s=readstate();neuralMode=mode==4;if(neuralMode)seed_accum(s);return eval(s,mode!=0);}
static int search_partition(int depth,int ms,int budget,int mode,int part,int parts,int preferred,int lower){init();for(int&i:output)i=0;if(!valid()||depth<1||depth>32||ms<1||ms>600000||budget<1||mode<0||mode>4||parts<1||parts>32||part<0||part>=parts||(parts>1&&(mode==2||mode==3))||lower< -INF||lower>MATE||(parts==1&&lower!= -INF))return -1;for(int w:graphWeights)if(w< -100||w>100)return -1;State s=readstate();double start=clock_ms();deadline=start+ms;maxnodes=budget;strategy=mode>0;extensions=(mode==2||mode==3)?2:0;lmr=mode==3;neuralMode=mode==4;if(neuralMode)seed_accum(s);nodes=hits=cutoffs=stopped=extCount=researches=0;bool reused=keepCache&&!contextFull&&mode!=3&&lastMode==mode&&lastHistory==(historyCount>=0);for(int i=0;i<5;i++)reused&=lastWeights[i]==graphWeights[i];if(!reused){contextUsed=0;contextFull=false;if(++epoch==0){for(auto&e:tt)e.epoch=0;for(auto&c:contexts)c.epoch=0;epoch=1;}}output[43]=reused;lastMode=mode!=3?mode:-1;lastHistory=historyCount>=0;for(int i=0;i<5;i++)lastWeights[i]=graphWeights[i];for(auto&r:hist)for(int&i:r)i=0;for(int&i:killer)i=0;for(int&i:killer2)i=0;for(auto&r:countermove)for(int&i:r)i=0;int root[40],n=gen(s,root),w=terminal(s);if(!n){output[1]=w==s.turn?MATE:-MATE;return 0;}I rootContext=root_context(s,lmr);if(historyCount>=0&&root_draw(s))return 0;if(parts>1){int k=0;for(int i=part;i<n;i+=parts)root[k++]=root[i];n=k;if(!n)return -1;}order(s,root,n,0,0);int best=root[0],score=0,done=0;for(int i=0;i<n;i++)if(root[i]==preferred)best=preferred;
 for(int d=parts>1?depth:1;d<=depth;d++){if(stop())break;order(s,root,n,best,0);int v=-INF,bm=best;int low=(parts==1&&mode&&d>=3)?mx(-INF,score-120):lower,high=(parts==1&&mode&&d>=3)?mn(INF,score+120):INF;
 for(int retry=0;retry<2;retry++){v=-INF;bm=best;int alpha=low;for(int i=0;i<n;i++){if(stop())break;AccGuard guard(s,root[i]);// First root move uses the full window; later moves scout and re-search on improvement.
 int z;if(!lmr&&(ORDER_VARIANT&1)&&i){z=-neg(step(s,root[i]),d-1,-alpha-1,-alpha,1,extensions,rootContext,root[i]);if(!stopped&&z>alpha&&z<high){researches++;z=-neg(step(s,root[i]),d-1,-high,-alpha,1,extensions,rootContext,root[i]);}}else z=-neg(step(s,root[i]),d-1,-high,-alpha,1,extensions,rootContext,root[i]);if(stopped)break;if(z>v){v=z;bm=root[i];}alpha=mx(alpha,v);if(alpha>=high)break;}if(stopped||parts>1||(v>low&&v<high))break;low=-INF;high=INF;researches++;}if(stopped)break;best=bm;score=v;done=d;output[10]=best;State q=step(s,best);int len=1,repPath[96],repLen=0;I pvContext=rootContext;for(int i=1;i<d;i++){if(terminal(q)>=0)break;if(historyCount>=0){int ri=rep_push(q);repPath[repLen++]=ri;if(rep[ri].count>=3)break;pvContext=context_add(pvContext,q);}if(pvContext==CT_INVALID)break;Entry&e=slot(q,extensions,pvContext);if(!match(e,q,extensions,pvContext)||!e.move||e.depth!=d-i)break;int a[40],k=gen(q,a);bool ok=false;for(int j=0;j<k;j++)ok|=a[j]==e.move;if(!ok)break;output[10+len++]=e.move;q=step(q,e.move);}while(repLen)rep_pop(repPath[--repLen]);output[9]=len;if(ab(score)>99000&&!lmr)break;}
 output[0]=best;output[1]=score;output[2]=done;output[3]=nodes;output[4]=hits;output[5]=cutoffs;output[6]=stopped;output[7]=extCount;output[8]=researches;if(!output[9]){output[9]=1;output[10]=best;}return 0;}
extern "C" int km_search(int depth,int ms,int budget,int mode){return search_partition(depth,ms,budget,mode,0,1,0,-INF);}
extern "C" int km_search_partition(int depth,int ms,int budget,int mode,int part,int parts,int preferred,int lower){return search_partition(depth,ms,budget,mode,part,parts,preferred,lower);}
#ifndef __wasm__
int main(){// batch protocol: 14 position integers then depth ms nodes mode; one JSON array per line.
 bool rejected=false;std::string line;
 while(std::getline(std::cin,line)){
  if(line.find_first_not_of(" \t\r\n")==std::string::npos)continue;
  std::istringstream row(line);int values[18];bool parsed=true;
  for(int &v:values){std::string token;if(!(row>>token)){parsed=false;break;}auto [end,ec]=std::from_chars(token.data(),token.data()+token.size(),v);if(ec!=std::errc{}||end!=token.data()+token.size()){parsed=false;break;}}
  if(parsed){row>>std::ws;parsed=row.eof();}
  double t=clock_ms();int rc=-1;
  if(parsed){for(int i=0;i<14;i++)input[i]=values[i];rc=km_search(values[14],values[15],values[16],values[17]);}
  else for(int &v:output)v=0;
  rejected|=rc<0;std::cout<<'['<<rc;for(int i=0;i<10+output[9];i++)std::cout<<','<<output[i];std::cout<<','<<clock_ms()-t<<"]\n";
 }
 return rejected||std::cin.bad()?2:0;
}
#endif
