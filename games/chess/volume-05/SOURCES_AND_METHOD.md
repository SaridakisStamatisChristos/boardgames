# Volume V: historical methodology and edition-specific caution

## What counts as evidence

**Level A: primary physical/digital edition inspected.** A catalogue can establish imprint, title, date and holding; claims about a page's contents additionally require examination of the relevant leaf. Original contemporary game score, chess book, tournament bulletin, or dated organizational act is preferred when available.

**Level B: direct institutional or developer report.** FIDE describes its own organizational histories; IBM describes Deep Blue; DeepMind describes AlphaZero; Stockfish developers announce their implementation. Their claims are attributable, but statements about supremacy, priority and scientific import invite independent corroboration.

**Level C: historical scholarship.** Qualified investigators and institutions synthesize sources. Their judgments can be contested, and a narrative should distinguish what they conclude from what the surviving contemporary documents independently show.

**Level D: inference / interpretation.** A writing about how pawn theory alters reasoning, whether hypermodern theory was a revolution, or what Soviet organizational pedagogy changed is an argument. It must be labeled analytical and supported by more than one slogan or biography.

The [JSON registry](research/SOURCES.json) sets full_original_text_read=false and edition_page_verified=false for everything in this initial pass. This accurately records the constraint: web catalogue records and institutional pages were researched, but hundreds of archival leaves were not individually audited. Later scholarly work may set these flags by specific source and page, with logged documentary evidence.

## Important historical errors to avoid

1. Philidor's treatise first appeared in **1749**, but the LOC's accessible listed edition is **1777**. A quotation from a later text must not be silently attributed verbatim to 1749. [H05, H06]
2. Nimzowitsch's *Mein System* is often reduced to **1925**. Edward Winter's edition research documents serial installments from 1925 and a bound book in **February 1927**. [H10]
3. FIDE's institutional material inconsistently labels founding **20 June 1924** in one museum timeline versus **20 July 1924** in another institutional article. The July 20 date is the one FIDE currently celebrates; verification against the original signed founding act remains open. [H11, H12]
4. The Persian Buzurjmihr story is a cultural narrative about chess's origins, not documentary eyewitness evidence for exactly where and when the game was invented. [H01, H03, H25]
5. Steinitz's first recognized title in **1886** should not suggest that a universal chess authority governed that match; FIDE was established later. [H08, H09]
6. Recognizing Women's World Championships in **1927** does not mean earlier women never played serious chess; avoid writing absence into history by extrapolating institutional lists. [H12–H14]
7. The 1997 Deep Blue match result was **3.5–2.5**, not a categorical statement that every human from that date onwards would lose against every computer. [H19, H20]
8. AlphaZero's results were published under particular match hardware and rules; network-driven evaluation and MCTS differ from, but do not render all alpha-beta search obsolete. [H21, H22]
9. An engine's modern preferred move is not a substitute for showing what historical writers actually argued in their own context.
10. Claiming a book's intellectual-historical argument is complete on the basis of a title-page scan or web summary alone is prohibited.

## Bibliographic and licensing standards

Original premodern books can be public domain while new scans may come with access terms; archive source URLs are cited rather than redistributing files. Modern essays, journal papers, corporate histories and museum photographs are copyrighted unless otherwise documented. All reproduced writing in the Codex is independent synthesis; no substantial quotations, copyrighted photos or facsimiles are embedded by default.

For a modern library catalogue, record the copy, imprint, holding identifier and accessible leaf. For translated books record translator, language, year and pagination; prefer source-language primary editions when dating conceptual innovations. For tournament records separately verify player, event, exact date, round, result and PGN provenance before introducing a game diagram.

No generated "expert annotation" or "verified primary quotation" will be asserted without the corresponding human and documentary work.
