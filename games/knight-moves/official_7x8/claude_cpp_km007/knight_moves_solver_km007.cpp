// knight_moves_solver_km007.cpp — preserved and independently audited Claude variant
// Solver / engine for "Knight Moves" (Family Games America, Donald Green).
//
// Build:  g++ -O3 -march=native -std=c++17 -o knight_moves knight_moves_solver.cpp
// Usage:  ./knight_moves selftest
//         ./knight_moves solve  [--pos "<position>"] [--depth N] [--time SEC] [--hash MB]
//         ./knight_moves play   [--pos "<position>"] [--human w|b] [--time SEC]
//         ./knight_moves perft N [--pos "<position>"]
//         ./knight_moves show   [--pos "<position>"]
//
// RULES (from the official sheet)
//   * Board 7 columns x 8 rows (measured from Fig. 1). Each side starts with 5 wooden
//     blocks on its back row (columns b..f) and the metal sphere sits on the middle block (d).
//   * A turn is EITHER
//       (1) move one of your blocks (not the one holding the sphere) like a chess knight
//           to an EMPTY square (blocks may jump over anything), OR
//       (2) pass the sphere along straight lines (orthogonal or diagonal, any distance)
//           from block to block, as many hops as you like, never landing on a block twice.
//           The sphere may not pass over an opponent's block (own blocks are fine).
//   * First sphere to land on a block on the opposite edge row wins.
//
// KEY FACT USED BY THE ENGINE
//   "Line of sight between two own blocks" is symmetric, so the set of blocks the sphere can
//   reach in one turn is simply the connected component of the sphere's block in the graph
//   whose edges are "own blocks with no opponent block between them on a line".
//   Passing over own blocks never changes the reachable set (A->C over B == A->B->C), so
//   that ambiguity in the rules does not matter.
//
// POSITION FORMAT  (rank 8 first, '/' between ranks, then side to move)
//   '.' empty, 'w'/'b' block, 'W'/'B' block carrying that side's sphere
//   start: ".bbBbb./......./......./......./......./......./......./.wwWww. w"
//   Squares are named a1..g8 (a-g = columns, rank 1 = White's back row, bottom).
//   White (bottom) goes toward rank 8, Black (top) toward rank 1.
//   Moves: block jump "c1-b3", sphere pass "S>f8" (final block; hop route is shown).
//
// SEARCH: iterative-deepening negamax / alpha-beta with transposition table, PVS,
//   killer + history ordering, mate-distance scores, repetition = draw, and a
//   "must-evade" extension (when the opponent threatens an immediate win only block
//   moves are generated, and the search extends through such forced sequences).
//   A forced win/loss it reports is a genuine proof; "no forced result" is NOT a proof of a draw.
//   Needs GCC/Clang (uses __builtin_ctzll etc.).

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
using u64 = uint64_t;

constexpr int W = 7, H = 8, N = W * H;
constexpr int WHITE = 0, BLACK = 1;
constexpr int WIN = 30000, MATE_BOUND = WIN - 400, MAXPLY = 120, INF = 32000;
constexpr int EXT_LIMIT = 10;  // max extra plies for forced-evasion sequences

static const char* START_POS = ".bbBbb./......./......./......./......./......./......./.wwWww. w";

// ---------------------------------------------------------------- tables
static u64 RAY[N][8], KNIGHT[N], GOAL[2], ZB[2][N], ZS[2][N], ZSTM;
static u64 BETWEEN[N][N];
static bool anyLine = true; // alternate queen geometry selectable via --geometry queen
static bool DIRPOS[8];
static const int DR[8] = {-1, -1, -1, 0, 0, 1, 1, 1};
static const int DC[8] = {-1, 0, 1, -1, 1, -1, 0, 1};

static void initTables() {
    for (int s = 0; s < N; s++) {
        int r = s / W, c = s % W;
        for (int d = 0; d < 8; d++) {
            DIRPOS[d] = (DR[d] * W + DC[d]) > 0;
            u64 m = 0;
            for (int rr = r + DR[d], cc = c + DC[d]; rr >= 0 && rr < H && cc >= 0 && cc < W; rr += DR[d], cc += DC[d])
                m |= 1ULL << (rr * W + cc);
            RAY[s][d] = m;
        }
        static const int KR[8] = {-2, -2, -1, -1, 1, 1, 2, 2}, KC[8] = {-1, 1, -2, 2, -2, 2, -1, 1};
        u64 k = 0;
        for (int i = 0; i < 8; i++) {
            int rr = r + KR[i], cc = c + KC[i];
            if (rr >= 0 && rr < H && cc >= 0 && cc < W) k |= 1ULL << (rr * W + cc);
        }
        KNIGHT[s] = k;
    }
    GOAL[WHITE] = GOAL[BLACK] = 0;
    for (int c = 0; c < W; c++) {
        GOAL[WHITE] |= 1ULL << c;                  // row 0  = rank 8
        GOAL[BLACK] |= 1ULL << ((H - 1) * W + c);  // row 7  = rank 1
    }
    for (int a=0;a<N;++a) for (int b=0;b<N;++b) {
        int ar=a/W,ac=a%W,br=b/W,bc=b%W;
        int dr=br-ar,dc=bc-ac,steps=std::gcd(abs(dr),abs(dc));
        u64 bits=0;
        if(steps)for(int k=1;k<steps;++k)
            bits|=1ULL<<((ar+k*dr/steps)*W+ac+k*dc/steps);
        BETWEEN[a][b]=bits;
    }
    mt19937_64 rng(0x4B4E49474854ULL);
    for (int s = 0; s < 2; s++)
        for (int i = 0; i < N; i++) { ZB[s][i] = rng(); ZS[s][i] = rng(); }
    ZSTM = rng();
}

// ---------------------------------------------------------------- position
struct Move { int8_t type, from, to; };  // type 0 = block jump, 1 = sphere pass (from = sphere block)
static const Move NOMOVE = {-1, 0, 0};
static inline bool same(const Move& a, const Move& b) { return a.type == b.type && a.from == b.from && a.to == b.to; }

struct Pos {
    u64 bb[2];
    int8_t sph[2];
    int stm;
    u64 hash;
};

static inline int progress(int side, int sq) { return side == WHITE ? (H - 1 - sq / W) : (sq / W); }

static u64 computeHash(const Pos& p) {
    u64 h = p.stm ? ZSTM : 0;
    for (int s = 0; s < 2; s++) {
        for (u64 b = p.bb[s]; b; b &= b - 1) h ^= ZB[s][__builtin_ctzll(b)];
        h ^= ZS[s][p.sph[s]];
    }
    return h;
}

static string sqName(int s) { string r; r += char('a' + s % W); r += char('0' + (H - s / W)); return r; }

static bool parsePos(const string& str, Pos& p) {
    p.bb[0] = p.bb[1] = 0; p.sph[0] = p.sph[1] = -1; p.stm = WHITE;
    int r = 0, c = 0;
    size_t i = 0;
    for (; i < str.size() && str[i] != ' '; i++) {
        char ch = str[i];
        if (ch == '/') { if (c != W) return false; r++; c = 0; continue; }
        if (r >= H || c >= W) return false;
        int s = r * W + c;
        if (ch == '.') {}
        else if (ch == 'w' || ch == 'W') { p.bb[WHITE] |= 1ULL << s; if (ch == 'W') { if (p.sph[WHITE] >= 0) return false; p.sph[WHITE] = s; } }
        else if (ch == 'b' || ch == 'B') { p.bb[BLACK] |= 1ULL << s; if (ch == 'B') { if (p.sph[BLACK] >= 0) return false; p.sph[BLACK] = s; } }
        else return false;
        c++;
    }
    if (r != H - 1 || c != W || p.sph[0] < 0 || p.sph[1] < 0) return false;
    while (i < str.size() && str[i] == ' ') i++;
    if (i < str.size()) { if (str[i] == 'b') p.stm = BLACK; else if (str[i] != 'w') return false; }
    p.hash = computeHash(p);
    return true;
}

static void printPos(const Pos& p) {
    for (int r = 0; r < H; r++) {
        printf(" %d  ", H - r);
        for (int c = 0; c < W; c++) {
            int s = r * W + c; char ch = '.';
            if ((p.bb[WHITE] >> s) & 1) ch = (p.sph[WHITE] == s) ? 'W' : 'w';
            if ((p.bb[BLACK] >> s) & 1) ch = (p.sph[BLACK] == s) ? 'B' : 'b';
            printf("%c ", ch);
        }
        printf("\n");
    }
    printf("    ");
    for (int c = 0; c < W; c++) printf("%c ", 'a' + c);
    printf("\n %s to move   (W/B = block carrying the sphere)\n", p.stm == WHITE ? "White" : "Black");
}

// ---------------------------------------------------------------- rules core
static inline int firstHit(u64 occ, int s, int d) {
    u64 b = RAY[s][d] & occ;
    if (!b) return -1;
    return DIRPOS[d] ? __builtin_ctzll(b) : 63 - __builtin_clzll(b);
}

// all blocks the sphere of `side` can reach this turn (includes its own block)
static inline bool onGoal(const Pos& p,int side) {
    return (GOAL[side] & (1ULL<<p.sph[side])) != 0;
}
static u64 reach(const Pos& p,int side) {
    u64 own=p.bb[side],enemy=p.bb[side^1],occ=own|enemy;
    u64 seen=1ULL<<p.sph[side],todo=seen;
    while(todo) {
        int s=__builtin_ctzll(todo);todo&=todo-1;
        if(s!=p.sph[side] && (GOAL[side]&(1ULL<<s))) continue;
        if(anyLine) {
            for(u64 b=own&~seen;b;b&=b-1) {
                int t=__builtin_ctzll(b);
                if(!(BETWEEN[s][t]&enemy)){seen|=1ULL<<t;todo|=1ULL<<t;}
            }
        } else {
            for(int d=0;d<8;++d) {
                int t=firstHit(occ,s,d);
                if(t>=0 && ((own>>t)&1) && !((seen>>t)&1))
                    {seen|=1ULL<<t;todo|=1ULL<<t;}
            }
        }
    }
    return seen;
}

static int genMoves(const Pos& p, Move* out, bool blocksOnly, u64 comp) {
    int me = p.stm, n = 0;
    u64 occ = p.bb[0] | p.bb[1];
    for (u64 b = p.bb[me] & ~(1ULL << p.sph[me]); b; b &= b - 1) {
        int f = __builtin_ctzll(b);
        for (u64 t = KNIGHT[f] & ~occ; t; t &= t - 1) out[n++] = {0, (int8_t)f, (int8_t)__builtin_ctzll(t)};
    }
    if (!blocksOnly)
        for (u64 t = comp & ~(1ULL << p.sph[me]); t; t &= t - 1) out[n++] = {1, p.sph[me], (int8_t)__builtin_ctzll(t)};
    return n;
}

static Pos makeMove(const Pos& p, const Move& m) {
    Pos q = p; int s = p.stm;
    if (m.type == 0) { q.bb[s] ^= (1ULL << m.from) | (1ULL << m.to); q.hash ^= ZB[s][m.from] ^ ZB[s][m.to]; }
    else { q.hash ^= ZS[s][p.sph[s]] ^ ZS[s][m.to]; q.sph[s] = m.to; }
    q.stm ^= 1; q.hash ^= ZSTM;
    return q;
}

static bool movedToGoal(const Pos& before, const Move& m) {
    return m.type == 1 && ((GOAL[before.stm] >> m.to) & 1);
}

static vector<int> sphPath(const Pos& p,int target) {
    int me=p.stm,par[N];fill(par,par+N,-2);
    u64 own=p.bb[me],enemy=p.bb[me^1],occ=own|enemy;
    vector<int> q{p.sph[me]};par[p.sph[me]]=-1;
    for(size_t i=0;i<q.size();++i){
        int s=q[i];
        if(s!=p.sph[me] && (GOAL[me]&(1ULL<<s)))continue;
        if(anyLine){
            for(u64 b=own;b;b&=b-1){
                int t=__builtin_ctzll(b);
                if(par[t]==-2 && !(BETWEEN[s][t]&enemy)){par[t]=s;q.push_back(t);}
            }
        }else{
            for(int d=0;d<8;++d){
                int t=firstHit(occ,s,d);
                if(t>=0 && ((own>>t)&1) && par[t]==-2){par[t]=s;q.push_back(t);}
            }
        }
    }
    if(par[target]==-2)return {};
    vector<int> path;
    for(int t=target;t>=0;t=par[t])path.push_back(t);
    reverse(path.begin(),path.end());return path;
}

static string moveStr(const Pos& p, const Move& m, bool route = false) {
    if (m.type == 0) return sqName(m.from) + "-" + sqName(m.to);
    string s = "S>" + sqName(m.to);
    if (route) {
        auto path = sphPath(p, m.to);
        if (path.size() > 2) { s += " (hops "; for (size_t i = 0; i < path.size(); i++) { if (i) s += ">"; s += sqName(path[i]); } s += ")"; }
    }
    return s;
}

static bool parseMove(const Pos& p, string t, Move& out) {
    string u;
    for (char ch : t) if (ch != '-' && ch != '>' && ch != ':' && ch != ' ') u += (char)tolower(ch);
    auto sq = [&](size_t i) -> int {
        if (i + 1 >= u.size()) return -1;
        int c = u[i] - 'a', rk = u[i + 1] - '0';
        if (c < 0 || c >= W || rk < 1 || rk > H) return -1;
        return (H - rk) * W + c;
    };
    Move mv[512]; u64 comp = reach(p, p.stm);
    int n = genMoves(p, mv, false, comp);
    Move want = NOMOVE;
    if (u.size() == 3 && u[0] == 's') { int to = sq(1); if (to < 0) return false; want = {1, p.sph[p.stm], (int8_t)to}; }
    else if (u.size() == 4) { int f = sq(0), to = sq(2); if (f < 0 || to < 0) return false; want = {0, (int8_t)f, (int8_t)to}; }
    else return false;
    for (int i = 0; i < n; i++) if (same(mv[i], want)) { out = want; return true; }
    return false;
}

// ---------------------------------------------------------------- search
struct TTE { u64 key; int16_t score; int8_t depth; uint8_t flag; Move move; };
enum { EXACT = 0, LOWER = 1, UPPER = 2 };

static int sideScore(const Pos& p, int side, u64 comp) {
    int best = 0, sum = 0;
    for (u64 b = p.bb[side]; b; b &= b - 1) {
        int s = __builtin_ctzll(b), pr = progress(side, s);
        sum += pr;
        if ((comp >> s) & 1) best = max(best, pr);
    }
    return 40 * best + 3 * sum + 2 * __builtin_popcountll(comp);
}

struct Searcher {
    vector<TTE> tt; u64 ttMask = 0;
    int hist[2][2][N][N];
    Move killers[MAXPLY + 20][2];
    u64 pathHash[MAXPLY + 20];
    u64 nodes = 0; bool stop = false; int rootDepth = 0;
    chrono::steady_clock::time_point t0; double timeLimit = 1e18;
    Move rootBest = NOMOVE;

    explicit Searcher(int mb) {
        size_t n = 1; while (n * sizeof(TTE) < (size_t)mb * 1024 * 1024) n <<= 1;
        tt.assign(n, TTE{0, 0, -1, 0, NOMOVE}); ttMask = n - 1;
        memset(hist, 0, sizeof hist);
        for (auto& k : killers) k[0] = k[1] = NOMOVE;
    }
    double elapsed() const { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }
    static int toTT(int s, int ply) { return s >= MATE_BOUND ? s + ply : (s <= -MATE_BOUND ? s - ply : s); }
    static int fromTT(int s, int ply) { return s >= MATE_BOUND ? s - ply : (s <= -MATE_BOUND ? s + ply : s); }

    int search(const Pos& p, int depth, int alpha, int beta, int ply) {
        if (stop) return 0;
        if ((++nodes & 4095) == 0 && elapsed() > timeLimit) { stop = true; return 0; }
        int me = p.stm, opp = me ^ 1;
        if(onGoal(p,opp)) return -WIN+ply;
        if(onGoal(p,me)) return WIN-ply;
        u64 comp=reach(p,me);
        if(comp&GOAL[me])return WIN-(ply+1);          // I can finish right now
        if (ply >= MAXPLY) return sideScore(p, me, comp) - sideScore(p, opp, reach(p, opp));
        pathHash[ply] = p.hash;
        for (int i = ply - 2; i >= 0; i -= 2) if (pathHash[i] == p.hash) return 0;  // repetition = draw
        alpha = max(alpha, -WIN + ply); beta = min(beta, WIN - ply - 1);              // mate-distance pruning
        if (alpha >= beta) return alpha;

        bool threat = (reach(p, opp) & GOAL[opp]) != 0;       // opponent wins next move unless I cut a line
        if (depth <= 0) {
            if (threat && ply < rootDepth + EXT_LIMIT) depth = 1;
            else return sideScore(p, me, comp) - sideScore(p, opp, reach(p, opp)) + 6;
        }

        int origAlpha = alpha;
        TTE& e = tt[p.hash & ttMask];
        Move ttm = NOMOVE;
        if (e.key == p.hash) {
            ttm = e.move;
            if (ply > 0 && e.depth >= depth) {
                int sc = fromTT(e.score, ply);
                if (e.flag == EXACT) return sc;
                if (e.flag == LOWER && sc >= beta) return sc;
                if (e.flag == UPPER && sc <= alpha) return sc;
            }
        }

        Move mv[512]; int sc[512];
        int n = genMoves(p, mv, threat, comp);                // under threat only block moves can help
        if (n == 0) return 0;
        for (int i = 0; i < n; i++) {
            const Move& m = mv[i];
            int s;
            if (same(m, ttm)) s = 1 << 30;
            else if (same(m, killers[ply][0])) s = 1 << 28;
            else if (same(m, killers[ply][1])) s = 1 << 27;
            else {
                s = hist[me][m.type][m.from][m.to];
                s += (m.type == 0) ? 6 * (progress(me, m.to) - progress(me, m.from)) : 2 * progress(me, m.to);
            }
            sc[i] = s;
        }

        int best = -INF; Move bestMove = mv[0];
        for (int i = 0; i < n; i++) {
            int k = i;
            for (int j = i + 1; j < n; j++) if (sc[j] > sc[k]) k = j;
            swap(sc[i], sc[k]); swap(mv[i], mv[k]);
            const Move m = mv[i];
            Pos q = makeMove(p, m);
            int v;
            if (i == 0) v = -search(q, depth - 1, -beta, -alpha, ply + 1);
            else {
                v = -search(q, depth - 1, -alpha - 1, -alpha, ply + 1);
                if (v > alpha && v < beta) v = -search(q, depth - 1, -beta, -alpha, ply + 1);
            }
            if (stop) return 0;
            if (v > best) { best = v; bestMove = m; if (ply == 0) rootBest = m; }
            if (v > alpha) alpha = v;
            if (alpha >= beta) {
                if (!same(killers[ply][0], m)) { killers[ply][1] = killers[ply][0]; killers[ply][0] = m; }
                hist[me][m.type][m.from][m.to] += depth * depth;
                break;
            }
        }
        if (e.key != p.hash || e.depth <= depth) {
            e.key = p.hash; e.depth = (int8_t)max(depth, 0);
            e.score = (int16_t)toTT(best, ply);
            e.flag = best <= origAlpha ? UPPER : (best >= beta ? LOWER : EXACT);
            e.move = bestMove;
        }
        return best;
    }

    vector<Move> pv(Pos p, int maxLen) {
        vector<Move> out; vector<u64> seen;
        for (int i = 0; i < maxLen; i++) {
            const TTE& e = tt[p.hash & ttMask];
            if (e.key != p.hash || e.move.type < 0) break;
            if (find(seen.begin(), seen.end(), p.hash) != seen.end()) break;
            seen.push_back(p.hash);
            Move mv[512]; int n = genMoves(p, mv, false, reach(p, p.stm)); bool ok = false;
            for (int j = 0; j < n; j++) if (same(mv[j], e.move)) ok = true;
            if (!ok) break;
            out.push_back(e.move);
            if (movedToGoal(p, e.move)) break;
            p = makeMove(p, e.move);
        }
        return out;
    }

    struct Result { int score = 0; Move move = NOMOVE; int depth = 0; };

    Result think(const Pos& root, int maxDepth, double seconds, bool verbose) {
        t0 = chrono::steady_clock::now(); timeLimit = seconds; stop = false; nodes = 0;
        Result res;
        {   // immediate win?
            u64 comp = reach(root, root.stm);
            if (comp & GOAL[root.stm]) {
                for (u64 t = comp & GOAL[root.stm]; t; t &= t - 1) { res.move = {1, root.sph[root.stm], (int8_t)__builtin_ctzll(t)}; break; }
                res.score = WIN - 1; res.depth = 0;
                if (verbose) printf("  immediate win: %s\n", moveStr(root, res.move, true).c_str());
                return res;
            }
        }
        for (int d = 1; d <= maxDepth; d++) {
            rootDepth = d; rootBest = NOMOVE;
            int sc = search(root, d, -INF, INF, 0);
            if (stop) break;
            res.score = sc; res.move = rootBest; res.depth = d;
            if (verbose) {
                auto line = pv(root, 40);
                string txt; Pos q = root;
                for (auto& m : line) { txt += moveStr(q, m) + " "; q = makeMove(q, m); }
                char sbuf[40];
                if (sc >= MATE_BOUND) snprintf(sbuf, sizeof sbuf, "WIN in %d plies", WIN - sc);
                else if (sc <= -MATE_BOUND) snprintf(sbuf, sizeof sbuf, "LOSS in %d plies", WIN + sc);
                else snprintf(sbuf, sizeof sbuf, "eval %+d", sc);
                printf("  depth %2d  %-18s nodes %-11llu %6.1fs  pv %s\n", d, sbuf, (unsigned long long)nodes, elapsed(), txt.c_str());
                fflush(stdout);
            }
            if (abs(sc) >= MATE_BOUND) break;  // proven result
        }
        return res;
    }
};

// ---------------------------------------------------------------- perft / selftest / play
static u64 perft(const Pos& p, int d) {
    if (d == 0) return 1;
    if (onGoal(p,WHITE) || onGoal(p,BLACK)) return 0;
    Move mv[512]; int n = genMoves(p, mv, false, reach(p, p.stm)); u64 t = 0;
    for (int i = 0; i < n; i++) t += perft(makeMove(p, mv[i]), d - 1);
    return t;
}

static int selftest() {
    int fails = 0;
    auto check = [&](bool ok, const char* what) { printf("  [%s] %s\n", ok ? "ok" : "FAIL", what); if (!ok) fails++; };
    Pos s; check(parsePos(START_POS, s), "parse start position");
    Move mv[512];
    check(genMoves(s, mv, false, reach(s, WHITE)) == 18, "start position has 18 legal moves (14 block jumps + 4 sphere passes)");
    check(__builtin_popcountll(reach(s, WHITE)) == 5 && __builtin_popcountll(reach(s, BLACK)) == 5, "start: sphere reaches all 5 own blocks");
    check(perft(s, 2) == 18ULL * 18ULL, "perft(2) == 324");
    check(perft(s, 3) == 6264ULL, "perft(3) == 6264");
    anyLine=false; // Old Figure 3 nonconnection fixture is queen-line-specific.
    // Fig. 3: white sphere on c5 travels c5>a3>d3>f5>f8 and wins
    Pos f3; bool okp = parsePos("..b..w./......./...b.../..W.bw./.....B./w..w.../......./....wb. w", f3);
    check((reach(f3, WHITE) & GOAL[WHITE]) != 0, "Fig.3 route reaches the far edge (win)");
    Pos f3b; okp &= parsePos("..b..w./......./...b.../..W.bw./.....B./...w.../......./....wb. w", f3b);
    check((reach(f3b, WHITE) & GOAL[WHITE]) == 0, "Fig.3 without the a3 block: no connection");
    Pos f4; okp &= parsePos("..b..w./......./...b.../..W..../.....B./......./......./.....b. w", f4);
    check(okp, "parse figure positions");
    check((reach(f4, WHITE) & (1ULL << 5)) == 0, "Fig.4: sphere may not pass over an opponent's block");
    Searcher se(16);
    auto r = se.think(f3, 4, 5, false);
    check(r.score == WIN - 1 && r.move.type == 1, "engine finds the win-in-1 from Fig.3");
    Pos pwin;bool valid=parsePos("wbbBbb./w....../......./w....../......./w....../......./W...... w",pwin);
    check(valid && __builtin_popcountll(pwin.bb[WHITE])==5 && __builtin_popcountll(pwin.bb[BLACK])==5,
          "valid 5+5-block terminal-state witness");
    Move winning={1,pwin.sph[WHITE],(int8_t)0};
    Pos after=makeMove(pwin,winning);
    Searcher se2(16);se2.t0=chrono::steady_clock::now();se2.rootDepth=3;
    check(movedToGoal(pwin,winning)&&onGoal(after,WHITE),"goal reached");
    check(se2.search(after,2,-INF,INF,1)==-WIN+1 && se2.nodes==1,
          "search terminates immediately after a win");
    check(perft(after,1)==0,"perft stops after terminal move");
    Move all[512];
    int n=genMoves(pwin,all,false,reach(pwin,WHITE));
    check(perft(pwin,1)==(u64)n,"perft includes legal nonwinning choices in a winning position");
    Pos offaxis;
    check(parsePos(".bB.bb./......w/...w.../.....w./..w..../......./.b...../W...... w",offaxis),
          "parse arbitrary-line fixture");
    anyLine=true;
    check((reach(offaxis,WHITE)&(1ULL<<((H-4)*W+2)))!=0,"arbitrary straight-line a1 to c4 pass");
    anyLine=false;
    check((reach(offaxis,WHITE)&(1ULL<<((H-4)*W+2)))==0,"queen-only mode excludes off-axis pass");
    anyLine=true;
    printf("%s\n", fails ? "SELFTEST FAILED" : "all selftests passed");
    return fails;
}

static void play(Pos p, int human, double secs, int hashMb) {
    Searcher se(hashMb);
    printPos(p);
    while (true) {
        if (onGoal(p, WHITE) || onGoal(p, BLACK)) {
            printf("\nGAME OVER: %s already won.\n", onGoal(p, WHITE) ? "White" : "Black");
            return;
        }
        Move legal[512];
        if (genMoves(p, legal, false, reach(p, p.stm)) == 0) {
            printf("\nNo legal moves; manufacturer has not specified the outcome. Ending session.\n");
            return;
        }
        if (p.stm == human) {
            printf("\nyour move (e.g. c1-b3 or S>f8; 'moves', 'quit'): "); fflush(stdout);
            string line; if (!getline(cin, line)) return;
            if (line == "quit") return;
            if (line == "moves") {
                Move mv[512]; int n = genMoves(p, mv, false, reach(p, p.stm));
                for (int i = 0; i < n; i++) printf("%s ", moveStr(p, mv[i]).c_str());
                printf("\n"); continue;
            }
            Move m;
            if (!parseMove(p, line, m)) { printf("illegal or unreadable move\n"); continue; }
            bool win = movedToGoal(p, m);
            printf("you: %s\n", moveStr(p, m, true).c_str());
            p = makeMove(p, m); printPos(p);
            if (win) { printf("\nYou win!\n"); return; }
        } else {
            auto r = se.think(p, 40, secs, false);
            if (r.move.type < 0) { printf("engine has no move\n"); return; }
            bool win = movedToGoal(p, r.move);
            printf("\nengine: %s   (depth %d, %s)\n", moveStr(p, r.move, true).c_str(), r.depth,
                   r.score >= MATE_BOUND ? "engine sees a forced win" : r.score <= -MATE_BOUND ? "engine sees it is lost" : "no forced result");
            p = makeMove(p, r.move); printPos(p);
            if (win) { printf("\nEngine wins.\n"); return; }
        }
    }
}

int main(int argc, char** argv) {
    initTables();
    if (argc < 2) { fprintf(stderr, "usage: %s selftest|solve|play|perft N|show [--pos P] [--depth N] [--time S] [--hash MB] [--human w|b]\n", argv[0]); return 1; }
    string cmd = argv[1], posStr = START_POS; int depth = 40, hashMb = 256, human = WHITE, perftN = 0; double secs = -1;
    for (int i = 2; i < argc; i++) {
        string a = argv[i];
        if (a == "--pos" && i + 1 < argc) posStr = argv[++i];
        else if (a == "--depth" && i + 1 < argc) depth = atoi(argv[++i]);
        else if (a == "--time" && i + 1 < argc) secs = atof(argv[++i]);
        else if (a == "--hash" && i + 1 < argc) hashMb = atoi(argv[++i]);
        else if (a == "--human" && i + 1 < argc) human = (argv[++i][0] == 'b') ? BLACK : WHITE;
        else if (a == "--geometry" && i + 1 < argc) {
            string geometry=argv[++i];
            if(geometry=="any")anyLine=true;
            else if(geometry=="queen")anyLine=false;
            else {fprintf(stderr,"--geometry must be any or queen\n");return 1;}
        }
        else if (cmd == "perft" && perftN == 0) perftN = atoi(argv[i]);
    }
    if (secs < 0) secs = (cmd == "play") ? 5.0 : 60.0;
    if (cmd == "selftest") return selftest();
    Pos p;
    if (!parsePos(posStr, p)) { fprintf(stderr, "bad position string\n"); return 1; }
    if(__builtin_popcountll(p.bb[WHITE])!=5 || __builtin_popcountll(p.bb[BLACK])!=5){
        fprintf(stderr,"invalid official inventory: five blocks per player required\n");return 1;
    }
    if(onGoal(p,WHITE)&&onGoal(p,BLACK)){
        fprintf(stderr,"invalid: both players already on goal squares\n");return 1;
    }
    if (cmd == "show") { printPos(p); return 0; }
    if(cmd=="moves"){
        if(onGoal(p,WHITE)||onGoal(p,BLACK))return 0;
        Move all[512];int n=genMoves(p,all,false,reach(p,p.stm));
        vector<string> lines;
        for(int k=0;k<n;++k)lines.push_back(moveStr(p,all[k]));
        sort(lines.begin(),lines.end());
        for(const auto& x:lines)printf("%s\n",x.c_str());
        return 0;
    }
    if (cmd == "perft") {
        for (int d = 1; d <= max(perftN, 1); d++) printf("perft(%d) = %llu\n", d, (unsigned long long)perft(p, d));
        return 0;
    }
    if (cmd == "play") { play(p, human, secs, hashMb); return 0; }
    if (cmd == "solve") {
        printPos(p);
        if(onGoal(p,WHITE)||onGoal(p,BLACK)){
            printf("GAME OVER: %s already won.\n",onGoal(p,WHITE)?"White":"Black");
            return 0;
        }
        printf("\nsearching (max depth %d, %.0fs, hash %d MB)...\n", depth, secs, hashMb);
        Searcher se(hashMb);
        auto r = se.think(p, depth, secs, true);
        const char* who = p.stm == WHITE ? "White" : "Black";
        const char* other = p.stm == WHITE ? "Black" : "White";
        printf("\nRESULT: ");
        if (r.move.type < 0) printf("no result (time too short)\n");
        else if (r.score >= MATE_BOUND) printf("PROVEN: %s (side to move) wins by force in %d plies. Best: %s\n", who, WIN - r.score, moveStr(p, r.move, true).c_str());
        else if (r.score <= -MATE_BOUND) printf("PROVEN: %s wins by force in %d plies against best defence. Best try: %s\n", other, WIN + r.score, moveStr(p, r.move, true).c_str());
        else printf("no forced win/loss within depth %d (this is not a proof of a draw). Best move: %s, eval %+d\n", r.depth, moveStr(p, r.move, true).c_str(), r.score);
        printf("nodes %llu, %.1fs\n", (unsigned long long)se.nodes, se.elapsed());
        return 0;
    }
    fprintf(stderr, "unknown command\n");
    return 1;
}