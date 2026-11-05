# Book I — Chess as a Formal State Machine

*The Mathematics and Algorithms of Chess · Chess Codex VI · original technical research draft*

## 1. A game is more than a picture

An orthodox chessboard can be drawn as an eight-by-eight array of sixty-four squares, each empty or occupied by one of twelve colored piece types. That is a useful representation of geometry, but it is not a complete representation of a legally playable state. To decide which moves can happen next, a program also needs to know whose turn it is, what castling rights survive, and whether an en-passant capture is available. To settle certain draw claims, it needs part of the earlier move sequence. A diagram might identify a geometric configuration; a rules engine needs a *state*.

Define a play prefix as h=(m_1,...,m_t), starting from a specified legal initial position. A history-dependent state is s(h)=(B,t,c,e,r,k,H), where B is piece placement, t is side to move, c castling rights, e the en-passant right, r the halfmove clock, k the fullmove number, and H a sufficient representation of the relevant previous positions for repetition. The fields are not all independent; for example, B,t,c,e can be derived by legal replay from h. Keeping them separate is a software-design choice that facilitates efficient move generation.

The transition function T(s,m) is defined only when move m belongs to the legal-move set L(s). Unlike a permissive move function that might leave a king attacked, T enforces rules. Every legal transition switches the side to move. A checkmated player has no legal move and faces a loss; a stalemated player has no legal move but the game is drawn. That difference cannot be decided by the mere number of moves available unless the presence or absence of check is also established. [M01]

The reference implementation delegates L(s) to python-chess, itself independently developed and documented [M02]. This is an oracle for integration tests, not a claim that the Codex implements a fully independent move generator in Python.

## 2. Three distinct notions of identity

The first useful identity is *diagram identity*: two positions have identical colored pieces on the same squares. The second is *position identity under the rules*: side to move and relevant special rights must agree. The third is *game-history identity*: the past must also be sufficient to determine repetition and claimable-draw obligations. These equivalences must not be confused.

As a compact first approximation, the opening atlas may use the first four FEN fields: piece placement, side to move, castling rights, and the relevant en-passant field. The resulting key helps recognize transpositions. It intentionally omits the halfmove and fullmove counters and also does not encode the history of earlier repeated positions. Therefore it can unite two openings that reach a strategically equivalent configuration but are *not interchangeable* in a search algorithm that assesses the right to claim a draw.

**Counterexample.** Start from the initial position and repeat the four halfmoves Ng1-f3, Ng8-f6, Nf3-g1, Nf6-g8 twice. The diagram and position identity have returned to the initial state. However, the history has seen that position three times, giving the player to move a possible claim. A newly initialized board reconstructed solely from the same four-FEN key has no such history, and cannot establish that repetition. The two computational objects may have identical static key and different terminal/claim semantics. The CI test constructs both and compares their claim statuses.

This distinction is not merely philosophical. A transposition table that stores a claim-dependent score under a key insensitive to the history may retrieve it at an unrelated node with different draw rights. An engine may use safeguards, special repetition logic or exclusions. The reference search in this book deliberately avoids making an unsound caching assumption.

## 3. The duality of move legality and termination

The basic legal move relation is determined by current board geometry and rights, but a game terminal result may involve more than legal moves. The official FIDE Laws taking effect in January 2023 make an important distinction in Article 9: threefold repetition and 50-move situations are generally *claimable*, whereas fivefold repetition and a sequence of 75 moves by each player without pawn movement or capture produce an *automatic* draw, subject to checkmate precedence. [M01]

This has an immediate modeling consequence. Consider a position with a rook and kings, no checkmate, after 100 halfmoves without pawn move or capture. If the player makes no claim, a model of automatic endings cannot equate this unconditionally with a terminal draw. A parameter claim_draw=True may choose the simplified game model in which an available draw claim is assumed exercised; a parameter claim_draw=False treats only automatically declared outcomes as terminal. These are different optimization problems, even from the same board.

A strong implementation must separately account for what rules *permit*, what a player might *claim*, and what a software training environment *automatically declares*. The value function under one convention need not equal the value under another. Authors who announce a solved subgame without defining its draw convention have not fully specified the mathematical problem.

## 4. Formal properties of transitions

For an orthodox full state, a legal move transition is deterministic: if s and m are fully specified and m is legal, T(s,m) is uniquely determined. This follows from the rules prescribing one result for a chosen legal move, including promotion choice. Nondeterminism appears in the *opponent's choice* of the next move, not in execution of a given move.

Determinism does not mean reversibility. A push/pop implementation may reverse an action because it saved prior rights and captured pieces, but the physical action of a pawn advance is not invertible from the new diagram alone. A castling right forfeited by moving a king cannot be reconstructed from the resulting piece locations. Therefore reversible search code either stores a stack of change records or copies the full state.

A practical invariant is: for every legal sequence prefix h and a legal move m, if an implementation performs push(m), pop(), the original board state and history must be restored exactly. This includes en passant, castling, underpromotion, clocks and repetition stack. The test harness exercises legal move sequences and verifies the final FEN and move stack after exploration.

## 5. Formally defining a value

Let the terminal utility u(s) be 1 for a win for the player to move, 0 for draw, and -1 for loss, under a particular stated set of rules. A true game-theoretic value would require considering all possible legal continuations, including every opponent decision, under the specified draws. It is not obtained merely by evaluating a position with a heuristic.

In a practical finite-depth algorithm, we often instead return an arbitrary integer function E(s) at depth zero. Such an evaluation can count material, mobility, king safety or a learned network output. The recursive number is then a finite-horizon *model value*. The distinction between terminal game truth and heuristic score is foundational for every subsequent algorithm in this volume.

The executable reference uses a material count with positive values for white or black relative to the player to move: pawns 100, knights 320, bishops 330, rooks 500, queens 900. These coefficients are an explicitly chosen teaching heuristic and are not mathematical facts about chess. Checkmate is represented with a large signed integer for testability. Equal material alone does not imply a drawn position.

## 6. Critical thought experiments

A program merges two nodes because they show the same piece arrangement. Is that a valid merge for opening classification? Perhaps, if side and rights also agree. Is it a valid merge for legal move generation? Not unless special rights are preserved. Is it a valid merge for draw-sensitive search? Not unless the relevant history is included or independent draw handling makes the merge sound.

An analyst calls a 100-halfmove state a forced draw. Ask whether they mean an available claim, an automatic draw, a player-optimal decision to claim, or a program that always claims. These are not the same proposition. The technical quality of an argument often turns on naming its assumptions before doing any calculation.

## Exercises and verification

1. Specify the shortest complete state record sufficient for legal move generation without repetition claims. Defend every included field.
2. Give two different legal histories with identical opening-graph keys but different threefold-claim status. The included tests implement the knight-shuffle example.
3. Explain why a legal-ply counter and a halfmove clock measure different quantities.
4. Prove that a fully specified legal move has exactly one successor under fixed orthodox rules.
5. Identify a mistake made by storing history-sensitive exact search scores under a four-field FEN key.

**Source and proof status:** move and draw rules follow the FIDE handbook [M01]; python-chess APIs follow the independently maintained reference manual [M02]. The uniqueness argument for the deterministic transition is a short direct deduction from those rules, not a machine-formalized proof. Source-page auditing of scholarly articles is not claimed.
