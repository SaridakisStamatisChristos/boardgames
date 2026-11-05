# The Encyclopedia of Chess Strategy
## Volume IV: Structure, Constraint, Plans and Resistance

*Chess Codex — Original instructional monograph and computational study companion, working critical edition.*

### Editorial preface — A chessboard is a system of constraints

Strategy in chess is often explained as the construction of a long-term plan. That formulation has a weakness: plans become plausible only after the player understands which features of the position permit them, which features obstruct them, and how an opponent can change those features. A player who sees an isolated pawn and decides to attack it may be acting sensibly, yet the opposing side may possess a forcing central break that makes a slow blockade impossible. A player who controls an open file may have nowhere useful to enter. A passed pawn may distract the opponent's king without ever being meant to promote.

The central claim of this volume is that strategic thought requires a dialogue among relatively durable features and concrete, often temporary, tactical facts. A plan is not simply the repetition of a principle; it is an ordered set of decisions whose success depends on the opposition's best available choices. There is no automatic evaluation of a pawn structure separate from the pieces that use it, the kings that must be protected, and the tactical operations that can transform it.

This is both a chess book and a study of evidence. The computational atlas uses real games published by Lichess under the CC0 dedication, replays their moves to obtain legal middlegame positions, and applies explicit structural predicates. These predicates can prove, under their stated definitions, that a certain pawn is isolated or that a rook stands on a file lacking friendly pawns. They cannot prove, without additional analysis, that attacking this pawn or occupying that file is the correct plan.

Accordingly, each register of knowledge is reported separately. Real-game provenance establishes where a position was encountered. The geometric feature witness establishes what is visible and mechanically testable. A Stockfish calculation, if actually run, provides bounded candidate moves and responses. Independent instructional prose offers possible mechanisms and questions. Human specialist review is required before the last category becomes a publication-approved annotation to a particular example.

The goal is a systematic and adaptable discipline, not a catalogue of slogans.

### Chapter 1 — Strategy, tactics and temporal scale

A tactical sequence is usually characterized by forcing operations—checks, captures, threats, and precise responses. Strategic assessment concerns the durable capacities of the position: where a piece can operate, which pawn structure is likely to persist, where one side can create a passed pawn, and which exchanges improve a long-term balance. Neither scale can function without the other. The apparently positional exchange of a bishop may be unsound because of a direct tactic; a tactical sacrifice may be justified because it creates a strategically overwhelming passer.

The difference is best treated as a difference of *questions*. A tactical question asks whether a specific sequence works against the strongest reply. A strategic question asks which long-term objective is worth pursuing and which of several concrete implementations has the best prospects. A full solution to the second needs some work on the first.

There is also a third scale: transitions. A player may seek a favorable middlegame transformation into an endgame, or an exchange of one kind of imbalance for another. The value of an isolated pawn changes dramatically when major pieces disappear. The owner of a bishop pair may welcome opening a blocked center. A player with a safer king may favor simplifying the queens rather than increasing material tension.

An encyclopedia of strategy should therefore avoid dividing tactics and plans into sealed compartments. A useful answer must say which durable feature suggests the plan and which tactical or move-order fact makes it viable now.

### Chapter 2 — The role of irreversible choices

Pawn moves, captures and exchanges reshape the position in ways that often cannot be undone. A pawn advanced beyond the support of its neighbor may become a permanent weakness. A bishop exchanged for a knight can change the color-complex balance for the rest of the game. A capture on a central square may open a file that was previously blocked. These decisions turn possibilities into commitments.

That does not imply that preserving every possibility is wise. Flexibility is only valuable if there are meaningful alternative plans to preserve. In a position where a direct pawn break wins time or material, waiting may surrender the advantage. Conversely, the player who resolves central tension too early may release the opponent's pieces without compensation.

To evaluate an irreversible choice, name the resources before and after it. Which lines open? Which squares become harder to defend? What pawn majority remains? Which minor piece gains or loses mobility? Which king becomes more exposed? Then calculate the opponent's strongest forcing answer.

A computational exercise can identify the structural change, but it cannot pronounce the exchange wise solely because the resulting pawns are more attractive. The strategic decision rests on both the gained resource and the cost of achieving it.

### Chapter 3 — Isolated pawns: weakness, activity, and blockade

An isolated pawn has no friendly pawn on either adjacent file. Because a pawn cannot be supported by another pawn, its owner must often defend it with pieces or rely on active operations that make direct attack ineffective. The defender may try to blockade the square immediately in front of the pawn, preventing its advance while attacking supporting pieces. These are familiar ideas, but each admits exceptions.

An isolated queen pawn can grant the owner open or half-open files, active minor pieces and a possible central break. The pawn may be weak in a simplified endgame and a source of energy in the middlegame. The relevant question is not whether the pawn is isolated but whether its owner can use the activity it offers before the opposing side successfully blockades and exchanges into a favorable ending.

When the isolated pawn's opponent can maintain a knight on a secure blockade square, the pawn often restricts its owner's own operations. When the owner can advance the pawn with tempo, opening files and diagonals, the weakness may disappear or become an active passed pawn.

The exercise atlas labels an isolated pawn by an explicit file-neighbor test, and reports the witnessing square. It does not call the position good or bad for the pawn's owner. For every identified example, ask which side can control the blockade square and what concrete advance, exchange or tactical operation could change that fact.

### Chapter 4 — Doubled pawns and the economics of files

Doubled pawns occur when one player has two or more pawns on a single file. They can be awkward because one pawn obstructs the other, the rear pawn may lack mobility, and a file with clustered pawns may be hard to defend. Yet the same exchange that creates doubled pawns may grant the bishop pair, open a neighboring file, or improve central control.

A doubled pawn structure may be stable, especially when the front pawn controls an important square and the rear pawn secures central support. It may be vulnerable when the pawns cannot advance and the opponent can combine a blockade with invasion down an open file. Their value changes with the position of the kings and the available pawn breaks.

A good student distinguishes doubled pawns as a *description* from doubled pawns as a *liability*. Consider whether the opponent can attack them in practice, whether an undoubling capture is possible, and which piece has been exchanged to produce the structure.

The atlas computes pawn counts file by file. The answer book can reproduce those counts exactly, but the conclusion that the doubled structure should be targeted requires an examination of major pieces, available pawn breaks and the defender's tactical resources.

### Chapter 5 — Passed pawns and the art of restraint

A passed pawn has no opposing pawns on its file or the adjacent files ahead of it toward promotion. This condition makes the pawn potentially dangerous because it cannot be stopped by an opposing pawn on those files. But a king, rook, bishop or knight may blockade it, capture it, or force its owner into a worse position by attacking elsewhere.

There is a difference between possession and utility. An advanced passer that cannot move may immobilize a rook behind it or tie its king to its defense. A less advanced passer may instead function as a decoy, demanding the defender's attention and granting the attacking king access to the other side of the board. The question becomes one of constrained choices: what must the opponent do because the pawn exists?

The most reliable strategy often involves improving the pawn's supporting pieces before advancing it. Pushing prematurely can surrender the square in front of the pawn or create an immediate blockade. Waiting too long can allow the opponent to organize an attack on the pawn's base.

The computational predicate checks the pawn-file geometry but not whether a pawn is genuinely unstoppable. The answer key therefore presents a passed-pawn witness and asks how the opposing side can restrain it. A precise conversion plan requires move calculation or exact tablebase evidence, not just the name of the feature.

### Chapter 6 — Majorities and pawn islands

A wing majority is a numerical advantage in pawns on a group of neighboring files. For example, three pawns against two on the queenside may allow the stronger side, under favorable conditions, to create a passed pawn through exchanges. A majority does not guarantee a passer: pawn arrangement, king activity, fixed weaknesses and opposing pieces affect whether the plan is feasible.

Pawn islands count contiguous stretches of occupied pawn files. Several pawns on one file form one part of an island; separated groups form additional islands. A fragmented pawn structure can create multiple targets and difficulties of mutual defense. Yet a player can have more islands and still command the more active pieces or possess a remote passed pawn that matters more than nominal structural coherence.

Both majority and island count are especially useful because they make two different properties visible: *resource distribution* and *resource connectivity*. The first asks where pawns are numerous; the second asks whether the groups can support one another or impose dispersed defensive duties on a king.

In strategic exercises, count the pawns and mark the files before proposing a plan. Ask what actual exchange sequence could produce a passer, which pieces would then be tied to its defense, and whether a minority attack could transform the majority's apparent advantage into a structural weakness.

### Chapter 7 — Open files, semi-open files, and rooks

Rooks are long-range pieces whose influence is often strongest on files free of blocking pawns. A file without pawns for either color is open; a file lacking one side's pawns is semi-open for that side. A rook placed there may gain mobility and pressure, but its mere location on such a file does not guarantee useful action.

The key distinction is between **access** and **penetration**. A rook can occupy an open file and remain unable to cross the opponent's seventh rank. It may be exchanged before creating a threat, or its entry squares may be defended by minor pieces. A rook on a seemingly less attractive file might support a pawn break that opens decisive new lines.

Doubled rooks, outposts on the seventh rank and lateral mobility can all matter, but they are contingent on the opponent's active defense. The strategy of seizing the only open file is rational when doing so creates threats or denies the opponent's own entry; it is less compelling when queenside pawn play or king safety requires immediate attention.

The atlas identifies a rook on a file with no friendly pawn and marks whether enemy pawns are also absent. That objective statement is a starting point. The strategic problem asks what entry square could be achieved and which defensive move prevents it.

### Chapter 8 — Outposts and weak squares

An outpost is often described as an advanced square where a piece, usually a knight, is well supported and difficult to dislodge with pawns. For an exact computational witness, the Codex narrows the notion to a knight on the opponent's half, supported by a friendly pawn and not presently susceptible to an attack from any remaining opposing pawn by normal capture geometry. This is an *outpost candidate*, not a full strategic certification.

The distinction matters. An enemy bishop may exchange the knight. A rook may pin it. A pawn advance elsewhere may change the support square or open a line that forces the knight to retreat. The real advantage of the outpost lies in the threats it supports and the cost of removing the piece, not merely in the fact that enemy pawns cannot chase it directly.

Weak squares are often created by pawn moves and become especially important when pieces can occupy them without being attacked by opposing pawns. They may also be irrelevant if no piece can use them. The geometry of a pawn chain creates a lattice of square control, but piece activity and king safety determine its strategic meaning.

When studying an outpost candidate, enumerate the friendly pawn supporters, opposing pawn attack routes and enemy pieces that could exchange the knight. Then ask what the knight actually threatens from that square. An outpost that attacks nothing important may be more decorative than decisive.

### Chapter 9 — The bishop pair and other material imbalances

The bishop pair can be powerful when open diagonals and multiple pawn wings allow each bishop to coordinate with the other. Two bishops of opposite square colors can pressure targets a single bishop cannot cover alone. Yet the pair can be less valuable when pawn chains block the diagonals or when one bishop has no constructive duties.

The important word is *imbalance*. A player who exchanges bishop for knight may obtain doubled enemy pawns, a favorable blockade or direct control of a color complex. The owner of the bishops may gain flexibility but incur fixed weaknesses. The correct plan depends on what was traded for the pair and what exchanges remain possible.

The Codex marks positions in which one side has both bishops while the other does not. That predicate does not automatically confer an evaluative bonus. It instructs the reader to inspect the bishops' diagonals, the pawn chains that obstruct them, and any available transformation of the center.

A position-specific solution should identify at least one credible exchange plan for each side. It is often in the weaker pair's interest to maintain a stable blockaded structure, and in the pair owner's interest to open lines, but neither statement is universally binding.

### Chapter 10 — King shelter and the limits of geometric scoring

King safety is a central strategic variable, but it cannot be reduced to the number of pawns in front of a king. A king with fewer nearby pawns may be completely safe if files are closed and the opponent's pieces are remote. Another king may appear to have a full pawn shield yet face an immediate sacrifice on an exposed diagonal.

The atlas uses a deliberately narrow measure: it counts friendly pawns in specified squares immediately ahead of and near the king, recording the exact squares and count. This is a *local pawn-shelter signal*. It is not a universal king-safety evaluation, an attack prediction, or a basis for declaring one side better.

The learner must add the missing causal variables. Which files are open? Can the opponent give checks? Are defenders positioned to interpose or exchange attacking pieces? Can the center open while the king is still vulnerable? Is a queen trade advantageous because it reduces the importance of pawn shelter?

The strongest strategic conclusion about king safety typically follows a calculation of specific attacking resources. A positional weakness is a potential source of play only when the other side can mobilize forces to use it.

### Chapter 11 — Central pawn tension and the problem of timing

Central pawn tension arises when opposing central pawns confront one another and exchanges are possible. Capturing immediately may open a file or remove a defender; maintaining the tension may constrain the opponent's pieces and preserve the possibility of a better capture later.

Both choices have costs. An early exchange may simplify the position at a moment favorable to the opponent. Declining an exchange can allow the opponent to advance and fix the structure on unfavorable squares. A pawn break can be strategically brilliant yet tactically impossible because of a pinned piece or a king in the center.

The volume's computational tension detector lists legal central pawn captures at the selected position and identifies the involved pawn squares. That is a precise observation. It does not certify the merits of the capture or the consequences of preserving the tension.

The question for the solver is to formulate both plans: one that releases or transforms the center and another that maintains the existing structure. Then identify a serious defensive resource for the opponent. Without that comparison, the concept of tension is only a descriptive label.

### Chapter 12 — Prophylaxis, opponent plans, and reciprocal thinking

Prophylaxis is the deliberate identification and prevention of an opponent's intended operation. It can take the form of guarding an entry square, restricting a knight, preventing a pawn break, or preparing a simplifying exchange. It is one of the strongest links between structural evaluation and actual decision-making.

A plan formulated only from one's own resources is incomplete. The opponent's best answer may transform the positional features that justified the plan. For example, preparing an open-file invasion is useless if the opponent can force the file closed or exchange the attacking rook at a favorable time. Building an attack on an isolated pawn is doubtful if the owner can advance it by force.

The practical procedure is to formulate a candidate plan and a counterplan simultaneously. What is the opponent trying to achieve? Which of those objectives is easiest to execute? Which preventive move also improves one's own position? Prophylaxis is not synonymous with passivity; the best preventive move can create a direct threat.

An exercise's answer should include the alternative plans and their costs, not only a single engine move. An engine principal variation can supply a possible response, but a finite-depth line does not prove that the response captures the most meaningful long-term defense.

### Chapter 13 — Exchanges, transformation, and transitions to endgames

Material exchanges are often strategically irreversible transitions. Exchanging queens can make an exposed king much less vulnerable. Exchanging a defender can expose a weak square or pawn. Exchanging rooks can change whether an isolated pawn can be attacked. One often chooses an exchange because of the structure that will remain, not because equal material values are mechanically substituted.

In assessing a favorable transition, identify the final position's winning or defensive mechanisms. A pawn majority may become more valuable when pieces disappear and the king can advance. A bishop pair may lose significance after the center is fixed and only one wing remains. A rook on an open file may become less relevant if the opponent can safely exchange rooks.

The highest-quality strategic analysis does not stop with "White has the better ending." It shows a sequence of legally relevant exchanges, a concrete resulting structure, and why the defender's resources there are insufficient or difficult to use. For small endings, exact tablebase evidence can test claims; for larger endings, uncertainty must remain visible.

This chapter bridges the analytical concerns of the strategy encyclopedia and the endgame encyclopedia: plans must be judged not only by immediate evaluation but also by the kind of position they bring about.

### Chapter 14 — Engines, evidence, and the limits of labels

Machine analysis has transformed chess study. It can expose tactical faults in familiar positional rules, compare several candidate plans, and identify previously overlooked resources. But even a strong engine does not automatically produce a human explanation. It returns a bounded search result for a precisely defined chess state, under a particular hardware and software setting.

A numerical evaluation is not a theorem and cannot substitute for describing causal mechanism. A top move at depth ten may differ from a top move at depth twenty; a move that scores well may be nearly impossible for a human to execute accurately; and the engine's preferred line may depend on a sharp tactical detail rather than an intuitively portable strategic concept.

This volume therefore separates three evidence registers. The **structural register** contains mathematically specified features such as pawn isolation, files, and piece location. The **search register** contains time- or depth-bounded engine candidates, scores and defensive replies. The **editorial register** contains explanatory hypotheses about why a move serves a long-term plan and which alternatives or opponent counterplans matter.

The three registers can correct each other. A source position may carry several structural motifs. A purported knight outpost can be secure against enemy pawns yet tactically lose material. An engine's preferred move may not address the most obvious pawn weakness because a different operation is more urgent. This is precisely the kind of counterexample a serious strategic education should preserve.

The mechanical atlas reports factual observations for every selected position and engine evidence only where actually computed. It does not claim that a theme label proves the engine move, or that the engine move proves the theme's strategic value. Its purpose is to make the reader's reasoning more disciplined and testable.

### Afterword — Learning to see the opponent's plan

The practical measure of strategic competence is not how many terms one knows but how reliably one can locate consequential features, formulate achievable objectives, and respond to an opponent's best attempt to prevent them. The vocabulary of isolated pawns, majorities, open files and outposts is indispensable only when it leads to those concrete judgments.

For every study position, begin by identifying the active side and the verified structural witness. State a candidate plan in one sentence. Then state the opponent's best plan in one sentence. Ask what would have to change for your plan to become wrong: a file closing, a defender exchange, a passed pawn appearing, a king becoming exposed, or a direct tactical threat.

Only after answering those questions should you inspect the actual played move and any available engine continuations. The distinction among history, calculation and explanation preserves the kind of understanding that is useful when the next game departs from familiar patterns.

---

## Suggested study protocol

1. Reconstruct the board from its full FEN; identify whose turn it is and any immediately forcing threat.
2. Verify the named structural feature without looking at the witness list.
3. Choose a plan and explain which squares, pawns or pieces it aims to improve.
4. Formulate the strongest obvious counterplan for the opponent; check legality, tempo and tactical side effects.
5. Compare the source player's historical move with your plan, taking care not to assume that recorded play was optimal.
6. If finite-depth engine evidence is supplied, replay both candidates and their first defensive replies; explain any conflict with your original plan.
7. Write down a condition under which the same feature would support a completely different plan. That counterexample prevents a useful principle from becoming dogma.

## Editorial bibliography statement

The historical and critical reading programme is recorded in SOURCES_AND_METHOD.md. That list does not purport to verify page-level claims or authorize reproduction of commercially published game annotations. All conceptual prose here is original, and machine-derived position annotations are explicitly distinguished from specialist-reviewed chess analysis.

**Status:** independently written teaching manuscript; computational feature witnesses require real-world source and CI verification; position-specific expert annotations and publisher print proofs remain outstanding.


---

# Volume IV — Ten editorial curricula and what the algorithms can prove

**Each book asks for a strategic choice and a serious counterplan. The algorithm verifies the stated structural fact, not its best strategic exploitation.**

## Book 01 — Isolated pawns
An isolated pawn has no pawn of the same color on either neighboring file. This is a feature, not a verdict. It can offer a semi-open file, piece activity, and possible central breaks even as it becomes a blockadable fixed target. The solver identifies the pawn, the reachable blockade square, defending pieces and possible pawn breaks. The source position may contain isolated pawns for both players; the witness lists each rather than pretending that one color has the only weakness.

## Book 02 — Doubled pawns
Two or more friendly pawns on one file can create weak front/rear pawns but also open neighboring files and control useful squares. The solver must identify the file and calculate whether the structure is stable or can be undoubled. Mere doubled-pawn detection does not justify the judgement "bad pawns"; engine evidence, piece activity and pawn exchanges determine the practical merits.

## Book 03 — Passed pawns
A passed pawn has no enemy pawns ahead of it on its own file or the neighboring files. The definition is independent of whether the pawn can advance safely. The solver identifies each passer, blockaders, nearby enemy king and rook placement. A passed pawn can be a decoy, a genuine promotion threat or a positional liability; identifying its status is the first step, not the answer.

## Book 04 — Wing majorities
A pawn majority on the kingside or queenside changes the ability to create a passer if the pieces cooperate and no tactical blockade is decisive. The algorithm compares three files per wing and reports the counts. It does not assert that a majority can be converted. The solver's task is to identify a possible liquidation and the opponent's most plausible restraining plan.

## Book 05 — Rooks on open or semi-open files
A rook has a possible line when its file is free of friendly pawns (semi-open); it is fully open when neither side has pawns on that file. Access to a file may matter less than the ability to penetrate a square on that file. The solver examines entry squares, counter-occupation and whether a rook exchange is a useful simplifying decision.

## Book 06 — Advanced, pawn-supported knight outposts
A pawn-supported knight on the opponent's half that cannot be attacked by remaining enemy pawns is a useful *outpost candidate*. A pawn may be able to move to challenge it only after structural changes, and a bishop can sometimes exchange it. The witness says exactly which pawn supports the knight and which pawn attacks were evaluated; the label is not proof the outpost survives every exchange.

## Book 07 — Bishop-pair material imbalance
The presence of two bishops for one side and fewer than two for the other is a verifiable imbalance. It may be decisive in an open position and unimportant in a blocked pawn chain. The solver identifies the bishop color complexes, pawn fixedness and prospective exchange candidates. No point value for the pair is asserted absent evidence.

## Book 08 — Local king pawn shelter
A deficient immediate pawn screen near a king is a measurable geometric signal, not a proof of an attack. The algorithm records a defined local shield count. The solver must check whether lines are open, checks are available and central play may be a more important priority. The score is deliberately not called a universal king-safety evaluation.

## Book 09 — Central pawn tension
Central pawn tension means that a central-file pawn can legally capture an enemy pawn or remains in an unresolved contact. A capture may release long-term pressure or transform the center; the solver compares retaining tension to taking or reinforcing the pawn. The algorithm reports immediate legal pawn-capture witnesses only, avoiding invented latent threats.

## Book 10 — Pawn islands
A pawn island is a contiguous run of files occupied by one side's pawns; two separated runs are two islands even if several pawns occupy one file. Extra islands can mean additional targets but may be offset by piece activity or a healthy majority. The solver identifies each island and considers ways to unite, simplify or induce a new isolated pawn.

## Publication standard

For all ten books, the final critical edition must describe the feature's causal role in the **specific position**, a strong plan for each player, a defensive resource, the tactical limitations of the proposed plan, and any transition into a meaningful endgame. Structural witness data alone is not a scholarly annotation. Never conflate a chess-engine score, a game outcome, or the popularity of a source move with a proof of its strategic necessity.


---

# Volume IV — Provenance, research protocol, and rights

## Primary game source

The official Lichess open database states that standard rated game exports are released under **Creative Commons CC0**: https://database.lichess.org/ . The chosen first historical snapshot is:
https://database.lichess.org/standard/lichess_db_standard_rated_2013-01.pgn.zst

Official index: https://database.lichess.org/standard/ . Published size: 17,761,302 compressed bytes, 121,332 standard-rated chess games. The build computes the actual input SHA-256, which is the authoritative snapshot identifier. Its publication date is **not** treated as the playing date; the games' PGN UTCDate/Date are recorded if available. Lichess usernames or IDs in raw PGNs are preserved only as necessary for reproducibility; selected exercise JSONL stores the game URL and game ID, not individuals' usernames.

## Engine and source standards

- python-chess (pinned in the root chess requirements) is responsible for PGN legality and move reconstruction.
- Stockfish executable obtained by the GitHub runner: exact binary SHA-256 and engine name/version captured at run time.
- **No Stockfish evaluation is a tablebase proof**. Score is point-in-time bounded evidence, with depth, MultiPV, engine settings and principal variation encoded in the exercise record.
- A recorded game move must be labeled "played move", and a Stockfish PV "engine candidate"; neither is automatically an appropriate human strategic plan.
- Every strategic theme uses a deterministic computational predicate and a witness (which piece/pawn/square/files justify the claim). Motif names are not sourced historical facts; they are testable observations about an actual board.
- King shelter is particularly ambiguous: a local pawn-shield count does NOT establish that the king is in danger, nor that the stronger or weaker side should attack.
- All extracted exercises retain complete FEN, active color, game ID, date, actual following move UCI and SAN, source archive SHA-256, real-game ply, motif evidence, machine-vs-editorial status and move legality.
- Avoid use of third-party annotated master games whose commentary may be protected by copyright. The game-score and open-database data are used under CC0, and all commentary is newly written.

## What is validated and what is not

Legal playback and structural predicates are machine-verifiable. A strategic explanation should contain the position's enabling and obstructing conditions, an actual candidate move and its likely defensive reply, and the transition to a materially different position. An engine's strongest move is not a synonym for the clearest long-term plan, and a game-result label says little about objective correctness at an earlier position.

We distinguish:
1. Source-integrity evidence: file hash, PGN metadata, game ID, legal replay and provenance.
2. Predicate evidence: pawn coordinates/files, king/piece placement, relative attack geometry; pure deterministic rules.
3. Search evidence: finite-depth multi-PV Stockfish move and counterplan (explicit sampling protocol; no claimed full-coverage analysis unless actually run).
4. Editorial explanation: specific human-reviewed causal statements about strategic plans, defenses, tactical boundary cases and sources.
5. Publication proofing: all PDFs, pagination, duplex orientation and rights checked.

## Critical study bibliography (not a verified pinpoint citation list)

- Aron Nimzowitsch, *My System*, original publication 1925; edition/translation verification required.
- Hans Kmoch, *Pawn Power in Chess*, original edition 1959; edition-specific citations required.
- Luděk Pachman, *Modern Chess Strategy*; multiple editions and translations, do not conflate pagination.
- Jeremy Silman, *How to Reassess Your Chess*, 4th edition (2010).
- John Watson, *Secrets of Modern Chess Strategy* (1998).
- Mark Dvoretsky, *Dvoretsky's Analytical Manual* (2008).
- Mauricio Flores Rios, *Chess Structures: A Grandmaster Guide* (2015).
- Jonathan Rowson, *Chess for Zebras* (2005).

These works inform the reading agenda, **not** quotations or claims already verified against actual page numbers. No copyrighted prose or annotated game collection is copied.

