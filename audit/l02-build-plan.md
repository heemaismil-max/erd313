# L02 rebuild, build plan (nothing applied yet)

Grid and narration approved by the parent on 29 Dec. Section 3 text is with the reviewer.

## What has to change

1. data/explain/L02.json
   - 11 sections in the approved grid; every slide 1 to 43 claimed once.
   - kept takes (sections 1, 4, 5, 9, 10): turns and text untouched, only each turn's `page` remapped to the PowerPoint page it discusses, and `pages` replaced by the new list.
   - sections 3, 6, 7, 8: text from audit/l02-narration-v2.json once the reviewer returns section 3 and the parent records. audio objects filled when the takes land (L02-s03.mp3, s06, s07, s08 - names to be confirmed against the files the parent sends).
   - section 4 gets a note block (type explanation, markdown) saying slide 25 continues the pituitary parts. Take stays untouched.
   - section 11: self-assessment becomes a question block from the handout's self-assessment page, `audio` removed (the L02-s10.mp3 take is retired).
   - coverage rebuilt from the grid, lecture.pages [1,43].
2. Catalogue entry (chunk-3HXJ6VQA.js): L02 pages [1,11] -> [1,43].
3. Slide arrays: the primary viewer must show the 43 PowerPoint pages. Today the primary array for L02 is the 11 handout images and the 43 PowerPoint pages sit in the PowerPoint block (Lecture chunk, `Ro.L02`, entries {src,text} with the slide text). Decide and verify how the primary array carries per-slide text before editing.
4. The 11 handout images stay on disk (parent's instruction), so they will show as unreferenced in pass 5.
5. Build bump: index.html main.js?v=NNN, sw.js erd313-vNNN, precache list, then push main and gh-pages together after the parent's go-ahead.
6. scripts/audit_integrity.py after the change: expect 0 mismatches, 0 dangling assets, unreferenced count up by 11.

## Mechanics, resolved

- Primary slide array: the Ne map exported from chunk-3HXJ6VQA.js (imported by the Lecture chunk as q). L02's entry there is the 11 handout images today and has to become the 43 PowerPoint paths. The 43 asset paths are declared in Lecture-7Q2XKD4M.js (var Fa = L02-pptx-36 etc), so they must be re-declared inside chunk-3HXJ6VQA.js for that map; the same asset file can be referenced from two chunks.
- Per-slide text: data/L02.csv is a JSON file with two keys, questions (73) and slideTexts (L02: 11 page strings today). slideTexts must become the 43 deck texts. They are already extracted in audit/l02-ppt-slides.json (43 entries, src and text, order verified 1 to 43 against the pptx file numbers; nine slides have no text because they are image-only, 1, 9, 15, 24, 28, 30, 32, 37, 43).
- The separate PowerPoint block comes from Ro[lecture] in the Lecture chunk (entries {src,text}); L02 there is complete with 43 entries. Once the 43 pages are the primary array the block duplicates them, so Ro.L02 is emptied. Its text lives on in slideTexts.
- Catalogue: L02 pages [1,11] to [1,43]. The pptx field on the catalogue entry is a display label only.

## Open question for the parent before the build

- One viewer or two. The instruction was to remove the handout and make the PowerPoint the main one, which I read as one viewer, so the PowerPoint block goes. If the parent wants the block kept as well, say so before the build.

## Auto-advance, next (parent's instruction, 29 Dec)

Timing files are committed: data/explain/timing/L02.json (5 sections, 789.6 s) and L20.json (6 sections, 728.9 s).
Shape: {lecture, sections:[{section, duration, turns:[{turn, speaker, slide, start, end}]}]}, seconds inside that section's mp3, measured from the recordings with the 0.35 s gaps included. slide is a string, coerce to number.

Rules to implement in ExplainTab-2S6FP3Z4.js:
- slide changes at the turn's start, not its end;
- one section's audio ends, the next section starts and its first turn sets the slide, no tap between sections;
- pause holds the current slide; scrub follows the audio position, not the last turn played;
- no timing file or no section timings: keep the current manual behaviour, never estimate.

Checks before reporting done:
1. play a whole lecture end to end without touching anything; the slide at the end must equal the last turn's slide;
2. play L02 section 1, whose turns all sit on slide 3, and confirm no flicker or repeated re-render of the same slide.

## Next after auto-advance

L11: read its deck first, then grid, then narration plan, then the parent records. Its timings come with its takes. Its eight handout images are deleted only after its rebuild is live and verified, and its PowerPoint block's first slide currently points at L02's calligraphy asset, which should point at L11's own file.

## Open, carried to the next run

- UNPUSHED in the working tree: ExplainTab now hides the player only when a section carries noRead:true, and L02 section 11 carries it (build bumped to 414, uncommitted). The synthesis sections get their button back.
  MUST VERIFY BEFORE PUSH: the first local test after the edit reported 0 .ex-sec after clicking الشرح, while the same click worked minutes earlier at 413. That is most likely the click landing before the tab was ready, but confirm the explain tab renders and lists the sections before pushing, and if the chunk is broken, git checkout ExplainTab-2S6FP3Z4.js.
- Ask the parent for timings for L02's five kept takes (s02, s04, s05, s09, s10) so all ten sections auto-advance; otherwise the build report must say five of ten still need a tap.
- New scope queued by the parent behind L11 and the class sweep: apply /downloads/review/<ID>.md defect lists as they arrive, verifying each fix on the live page; rewrite narration text to be spoken naturally in the same voice, no recording by me; report per batch with applied, rejected and why, and the build number.

## Order agreed with the parent (29 Dec, final message of the run)

1. 414: confirm the explain tab renders and lists the sections, then push the per-section noRead rule; if it does not render, revert the chunk and say so.
2. L11: read the deck, grid, narration plan, parent records.
3. The class sweep.
4. Review files at /downloads/review/<ID>.md as they arrive.

Timings: s02, s04, s05, s09, s10 are older takes with no per-turn boundaries and must not be approximated by proportional split. The L02 build report must say plainly that five of ten sections still need a tap; all ten advance once the natural-voice re-recording lands, since its timings come from the same pass.

## Register for the natural-voice rewrite (parent, 29 Dec, from the user)

The user approved the new delivery sample in these words: "الصوت التاني كويس، خليه بس كده متفائل وصوت يشد كده وطريقة حلوة في الشرح تخليني اركز معاه". Same voice, do not change it.

So every rewritten section follows this register:
- upbeat and encouraging, never flat; a rhythm that pulls the listener forward;
- short spoken sentences; no bookish connectors; no clause stacked on clause;
- no reading out symbols or numbers a lecturer would say in words;
- the explanation carried as a walk-through, not a read-out;
- each section ends on a point that makes the next section feel worth reaching.

## Review batch 1 (parent, 29 Dec 16:33) - queued, nothing applied yet

Files: L01.md, L02.md, L03.md and README.md arrive as ATTACHMENTS from the parent. /downloads/review/ is the reviewer's filesystem, not mine: never look for that directory, and a batch that has not arrived as an attachment has not arrived. Counts: L01 1 wrong / 4 weak, L02 5 wrong / 9 weak, L03 7 wrong / 5 weak.

Two parent calls on L02:
1. Where a recording says something the section text does not, the text gets it, not the audio. The five kept takes end by reading the key points aloud in English; those key points belong on screen, so add them to the text and re-check that section's timing against the longer text.
2. L02 section 11 has no text and no recording; section 4's title still carries the build note "(13 to 16, then 25 continues the parts)"; section 4's relations paragraph belongs to the anatomy handout, not this lecture. Fix all three in the same batch.

Separate defect outside the explanations: lecture numbers have two 61s and no 62 (R59 and R61 both carry 61, R62 carries 63). Fix wherever the number is shown and check no other number is duplicated or skipped.

Order unchanged: 414 first, then L11, then the class sweep, applying review files as they fit rather than dropping the queue.

## Review batch 2 (parent, 29 Dec 16:34) - stored at audit/review-batches/b2/

L04, L05, L06 (README already stored with batch 1). Counts: L04 1 wrong / 3 weak, L05 2 wrong / 6 weak, L06 1 wrong / 3 weak. Work in lecture order after batch 1.

Parent calls:
- L05: slides 9 to 14 carry a different doctor from slides 1 to 8. Do not overwrite either name; show each slide's own doctor as the slide states it, and where the lecture shows one doctor make it clear the second half is another doctor's file rather than silently attributing it to the first.
- L05: the misread figure on slide 3 and the reversed satiety/feeding centre are applied FIRST in that batch, they cost marks.
- L04: the glossary lists adrenaline and epinephrine as separate hormones with every entry pointing to page 1. Fix properly: merge the synonyms and give each entry the page it belongs to, not a patch.

## Review batch 3 (parent, 29 Dec 16:35) - stored at audit/review-batches/b3/

L07, L08, P01 plus an UPDATED README (use b3/README.md, it supersedes b1) and a PROGRESS file. Counts: L07 4 wrong / 5 weak, L08 1 wrong / 2 weak, P01 0 wrong / 5 weak.

Parent calls:
- L07 is writing, not patching: the thyrotroph adenoma is missing although it is a row on the classification slide, acromegaly gets one sentence against a slide that lists the whole picture, and raised intracranial pressure is missing from the five clinical effects. Write those properly rather than adding a clause each.
- L07 dialogue shape: sections where the teacher asks himself and answers, and the section where the student delivers the lecture while the teacher praises him, both convert to a real two-voice exchange. The file names the turns. Format fault may not be confined to L07: check every lecture I touch for the same shape and fix it where found.
- P01: all style, but the last 25 seconds read out reference page numbers. Drop reference reading from the narration EVERYWHERE, not just P01.

## Review batch 4 (parent, 29 Dec 16:36) - stored at audit/review-batches/b4/

L10, L11, UPDATED README (b4 supersedes b3; it now carries the two cross-lecture lists) and PROGRESS. Counts: L10 1 wrong / 1 weak, L11 2 wrong / 3 weak.

Parent calls:
- L11 answer key: FIX IT, do not ask. Question 1 asks where secretion, modification, storage, reuptake and digestion of a protein happen in an endocrine cell and is keyed to the pituitary; it is the thyroid follicular cell's thyroglobulin cycle, which L11 section 3 describes for two minutes. Settle from the handout and the section text, correct the key, and put the evidence in the build report. A wrong key is the worst defect on the site.
- L11 is on the PowerPoint-primary rebuild list: do the rebuild and the review items in ONE pass, not twice.
- Two cross-lecture lists in the README (sections with no student turn across R43, L11, R34, M58, L07 and others; the deck-reading count in L23, R62, R36, B46, R44 and others) are bigger than one lecture. Do not clear them in one go: take the worst offenders as their lectures come up in order, and say in each build report which of the two lists shrank.

## Review batch 5 (parent, 29 Dec 16:37) - stored at audit/review-batches/b5/

L12 and an UPDATED L02 (now 6 wrong / 9 weak), plus README (b5 supersedes b4) and PROGRESS.

Parent calls:
- L02 s05 key: fix it with the table's own numbers, 37 of 48, and say in the report that the lecture's own narration contradicts the 65-70 figure.
- NEW STANDING REQUIREMENT: every batch report carries a recording queue, a small JSON listing per lecture the sections whose text changed (lecture ID + section number). Recording stays with the parent and they cannot record a section until its text is final. Update it cumulatively, not per batch. File started at audit/recording-queue.json.
- Ranking to keep: L07, then L11, then L03, then L02, and the small edits as they come.

## Review batch 6 (parent, 29 Dec 16:39) - stored at audit/review-batches/b6/

L13, I01, L15, L16, L17 plus README and PROGRESS. Counts: L13 2/2, I01 0/2, L15 2/1, L16 1/1, L17 1/1.

Apply first inside the batch, they cost marks:
- L13: extracellular calcium share written as 1%, making the three shares add to 100.9%.
- L16: Hashimoto antibodies given as anti-TSH-receptor, which is Graves'.
- L15: the colloid contradiction on involution.

Format faults, fix the shape not the words: L13's eighteen bare English cue lines answered with "بالظبط" (same fault as L07); L17's closing section is the reference list read aloud.

Three reviewers are working other ranges in parallel, so batches will keep coming faster. Keep the queue in lecture order; when a batch lands apply what I can and say plainly what is still waiting.

## Operating rule from the parent (29 Dec 16:39) - binding

Runs were ending before anything landed. From now on: small scope per run, finish it.

NEXT RUN, exactly two things, then stop:
1. Push 414 with the per-section noRead rule, after confirming the explain tab lists the sections.
2. Apply L07's items ONLY, all of them, and verify each on the live page.
Do not open L11, do not start the class sweep, do not read any other batch in that run. Report the build number and what L07 looks like live.

After that: one lecture per run, in the ranking L11, L03, L02, then the rest in lecture order. A lecture fully applied and verified beats four half-done.

## Applier built (29 Dec 16:41) - audit/apply_review.py

Parses a review file's items (headings are ### Wn / Kn · angle · loc · category), reads anchor, exact, fix, scope, op, action, and applies text items by replacing the whole text value. Refuses the entire file, writing nothing, if any exact string does not match byte-for-byte; scope: phrase replaces just the phrase. Structural items (anchor not a turn text) and re-record items are listed for a human, never guessed at.

Verified on L07 (b3): 9 items, 5 text items all matched and validated, 4 structural (W1 insert a teacher turn after s02 t05; W3 six speaker changes to student; W4 six speaker changes to teacher; K5 terms). Dry run only, nothing written.

Next run: 414 push, then L07 through the applier plus its four structural ops, verified on the live page.

## BINDING RULE on applying findings (parent, 29 Dec 16:41)

Where a finding contradicts the handout or slide, it is NOT a simple replace. He sits exams set by these doctors, so the slide is never silently overwritten. The turn keeps the slide's own words, then says plainly that it is wrong and why, naming the correct version. He must be able to answer the exam the way the doctor wants and still know the truth.

Worked example: R55 says TSH is a prolactin stimulus. The handout says "The secretion of prolactin from the anterior pituitary is mainly controlled by TSH" and lists "Thyroid stimulating hormone (TSH) from the hypothalamus" as a stimulus. The reviewer is right, the handout is wrong. So the turn says what the slide says and then corrects it.

Consequence for audit/apply_review.py: before applying a text item, compare its fix against the slide text for that page (data/<ID>.csv slideTexts.<ID>[page-1]). If the fix contradicts the slide, do not apply it as a plain replace: emit it as a "slide-contradicts" item for hand writing in the two-part shape above.

## Review batch 9 (parent, 29 Dec 16:41) - stored at audit/review-batches/b9/

M58, M59, M60.

- M59: all ten sections change text, so all ten clips need re-recording. Add to the recording queue as a WHOLE LECTURE entry, not section by section.
- M59 handout defects, to be written in the slide-then-correction shape: the deck never teaches Toxoplasma although the acronym promises it, and slide ten prints ELIZA for ELISA.
- Numbering fix extended: R59 61, R61 62, R62 63, R63 64, and check nothing after that runs ahead either.

## Updated README + revised L16 (parent, 29 Dec 16:41) - in audit/review-batches/b9/

- README b9 supersedes all earlier copies: the slide-contradicts rule is now part of the item format.
- L16 in b9 SUPERSEDES the L16 in b6 (deleted from b6). s02 t03 was the case where the reviewer had first replaced a printed claim silently; the new version keeps the slide's anti-TSH-receptor wording and then corrects it.

## Recording workflow (parent, 29 Dec 16:41) - binding

Once a lecture is pushed live, the parent pulls data/explain/<ID>.json from the site and records from that. No section lists need sending.
- A lecture's text is FROZEN the moment it is pushed.
- Any later change to a pushed lecture goes into audit/recording-queue.json so the parent knows to redo that section (or the whole lecture, as with M59).

## Corrected R43 (parent, 29 Dec 16:42) - replaces the R43 in b8

W1 is the ileum-for-ilium case: the handout prints ileum, so the turn keeps the slide's word and then corrects it. Use review-batches/b8/R43.md as now updated, not any earlier copy.

## Rewritten R55 (parent, 29 Dec 16:42) - replaces the R55 in b7

Its three items now keep the slide's TSH wording and then correct it to TRH, including the answer key. Use review-batches/b7/R55.md as now updated.

## Corrected L29 (parent, 29 Dec 16:42) - replaces the L29 in b8

2 W / 3 K now, with an item for النقاط المهمة as well as the turn. Here the slide is right and the explanation wrong, so both are plain replaces. Use review-batches/b8/L29.md as now updated.

## Review batch 10 (parent, 29 Dec 16:42) - stored at audit/review-batches/b10/

R45, B46, R47.

- SWEEP (bigger than these lectures): narration that tells the student it will "record this in the warnings" / the log note spoken into a lecture. B46 four times, and in three of those the student's real question is left unanswered because the log note replaced it; R44 twice; R47 once. Sweep every lecture for that phrase and its cousins, delete the machinery, give the turn back its answer. REPORT THE COUNT.
- R45's 23-versus-22 is a plain replace.
- B46's four are the leak.
- R47 keeps the slide's sentence alongside the figure's percentages because the conflict is in the source itself.

## Build-talk sweep replacements (parent, 29 Dec 16:42)

Superseding copies: review-batches/b8/R44.md, review-batches/b10/B46.md, review-batches/b10/R47.md (R44 supersedes the copy in b8, B46 and R47 supersede b10's earlier copies). Only B46 still has W items in this class; R44's and R47's clauses are noise and become simple deletions.

## Review batch 11 (parent, 29 Dec 16:43) - stored at audit/review-batches/b11/

R48, P48, B50.

- P48 carries lecture.number 49 while its id is P48, so the numbering defect is not only the two 61s. Check EVERY lecture's number against its position in the site order, fix the whole set in one pass, then paste the labels as they now read.
- B50's HAVOC case is a handout layout error: slide-claims-then-corrects shape.
- B50's printed quiz Q1 prints its own answer in the stem and prints it wrong; the narration already gets it right, which is the handling we want. Leave the narration, fix the printed key.

## Review batch 12 (parent, 29 Dec 16:44) - stored at audit/review-batches/b12/

R59, R61, R62 and R55 again (1 W / 4 K; the b12 R55 is the newest and supersedes b7's).

- Build-talk sweep: R62 has three turns pointing the student at the site's warnings page, R55 another. Do the sweep as ONE mechanical pass across all seventy lectures, not lecture by lecture, and report the count PER LECTURE.
- R59's leiomyoma is a handout error: slide-claims-then-corrects, naming leiomyosarcoma.
- R61's "one child sterility" left undefined is a real gap: a risk group he is examined on with no meaning given. Fix with a proper definition, not a note that the slide does not explain it.

## Review batch 13 (parent, 29 Dec 16:44) - stored at audit/review-batches/b13/

README (b13 supersedes b12), PROGRESS, P03, L20, L21, L22, L23, A01, L25, P04. Closes one reviewer's whole range.

Mark-costing, do first: L25's adrenocortical adenoma weight (handout contradicts itself, the lecture left both numbers standing) and L22's ACTH/aldosterone mechanism.

## FOUR SITE-WIDE PASSES (do as passes, not per lecture; report each with its own count, separate from per-lecture work)

1. Article-prefix tic: every English term carrying the Arabic article, worst in L22 and L21. One pass over the block.
2. Reference lists and page numbers read aloud at the end of a lecture: P01, P05, A01, P04, L17, R48, B50, R55 and more. Delete everywhere.
3. Lectures opening by reading the title slide and the professor's name aloud: P03, L23, A01, P04. Delete the opening boilerplate.
4. Warnings-page talk: B46, R41, R44, R47, R62, R55. Delete, and restore the answer where it displaced one.

## Review batch 14 (parent, 29 Dec 16:44) - stored at audit/review-batches/b14/

R51, R52, R53, R54. Closes one reviewer's thirteen files.

- R52 W1: "prostaglandin drugs reduce period pain" is backwards, and it is the narration's own addition, not on the slide, so no slide-claim shape: just the correct direction.
- R51's "12 days from what": ovulation day 14 plus 12 is day 26, menstruation day 28; that arithmetic is the answer the student asked for.

## Review batch 15 (parent, 29 Dec 16:45) - stored at audit/review-batches/b15/

L30, L31, P06.

- L30 colchicine: the word had wrapped onto its own line under Vagal stimulation, proven by opening the slide image. It is a wrap, not a second agent, and colchicine inhibits like vinblastine. Apply with the slide-claims shape.
- L31 K1 is a coverage hole: a whole paragraph on how type II presents, including hyperosmolar nonketotic coma, has no turn at all, and that coma is the exam distinction from ketoacidosis. Write it as a proper section turn, not bolted on.

## Review batch 16 (parent, 29 Dec 16:45) - stored at audit/review-batches/b16/

R63, Z65, Z66.

- Z65 has two handout errors, both clinical, both slide-claims shape: toxoplasma IgM lasting ten days (which is why dating needs IgG avidity), and the malaria line saying no liver-cell affection, wrong for every human Plasmodium. Worth his exam more than anything else in the batch.
- NUMBERING RULE (binding, settles three disagreeing sources: file id, lecture.number, the number printed on the doctor's deck):
  * the site order is authoritative: lecture.number must run clean, no duplicates, no gaps;
  * where the doctor's deck prints a different number, the SLIDE keeps the doctor's number, because that is what he hears in class, but it does not override the site's label;
  * the lecture header says both, so he is never confused about which lecture he is in.
  Z66's objectives box says Lecture 58 while its title slide says 66; R63 carries 64.

## Review batch 17 (parent, 29 Dec 16:46) - stored at audit/review-batches/b17/

R67, R68, P69, P70. Closes a second reviewer's range: every one of the 70 lectures now has a review file either applied or waiting.

- P70 oestrogen: a quiet handout error, the conclusion was right so it would never have been noticed. Slide-then-correction.
- R68 s02 at 0.82 of predicted length is the only clip in that reviewer's sixteen outside the band. Do NOT re-record blind: listen first, then decide whether the text was shorter or the take is wrong.

## Second-opinion pass over 15 lectures (parent, 29 Dec 16:46) - stored at audit/review-batches/b18/SECOND-OPINION.md

Angles 1 and 3 only; nothing wrong inside those lectures, but cross-lecture conflicts that a per-lecture pass cannot see. He meets both sides in the same week:
- Epididymis length: R34 says six metres, R36 says five. Each quotes its own slide correctly.
- Uterine tube: R37 says ten centimetres, R40 says twelve.
- Smaller: testis lobules 200-300 vs ~250; tubules per lobule 1-3 vs 1-4; efferent ductules 12-20 vs 10-12.

RULE: do not silently pick a winner. Where the student meets the second value, the turn says what its own slide prints, names the other lecture's value, and says both are as their own handouts print them, so he does not think one is a mistake he must resolve.

Glucagon: L28 lists glucagon as a stimulant, P06's slide says it inhibits, and P06 already handles its own slide. Add one sentence in P06 saying the physiology lecture in the block takes the other side.

## Review batch 18/19 (parent, 29 Dec 16:47) - stored at audit/review-batches/b19/

P07, R34, R35.

- SITE-WIDE CHECK (cheap to detect, first thing he notices): each section must open on the lowest page in that section. R34 opens each section on its LAST page then jumps back one, so the student sees the end of a section before its start. Check every lecture for a first turn whose page is not the lowest page in its section, and fix the order everywhere.
- P07's fifteen English-only turns are the same class as L13's cue lines. Where the numbers are not repeated in Arabic, TRANSLATE rather than delete, so nothing is lost from the recording.

## Updated second opinion + the reference pass (parent, 29 Dec 16:47) - in audit/review-batches/b18/

- L29 settled: the W on the TURN stands and must NOT be applied to النقاط المهمة, which already splits macrovascular and microvascular correctly. Scope that item to the turn only. The turn says small vessels cause nephropathy, gangrene and neuropathy, where the slide attributes all three to raised cholesterol and thrombosis, and gangrene of a limb is a large-artery problem. Use the replacement turn in the file.
- defect-1-references.md: the reference-reading pass worked out across all 70 lectures. 57 turns in 29 lectures, 48 to delete and 9 to replace, each with a keep string, zero-based paths, applied top to bottom. Every exact string pulled by script, not typed. This is the site-wide pass and can go in ONE run rather than behind the per-lecture queue.

### The reference pass is applier-ready

defect-1-references.md uses zero-based paths (sections[i].turns[j]), action: delete or replace, exact byte-for-byte, and keep for replaces. Apply a lecture top to bottom, deleting by path rather than re-counting after each removal.
audit/apply_review.py needs one new action: delete a turn object from turns[]. Add it, then run this pass across all 29 lectures in one go, and note that every section it touches needs re-recording (feed audit/recording-queue.json).
Next run: 414, L07, then this pass if time allows.

## REVERSAL on L29 (parent, 29 Dec 16:47) - overrides the note above

The keyPoints item DOES stand. The parent checked the deployed file: sections[5].keyPoints[3] reads "Microvascular damage produces nephropathy, gangrene of the limbs and peripheral neuropathy with reduced sensation, and retinal detachment is the main cause of blindness in diabetes", which is wrong about gangrene. What was correct was synthesis.mindMap, a different field.

So apply L29 IN FULL: the turn and keyPoints[3], with the same corrected grouping in both.

## Two fields to keep straight everywhere (parent, 29 Dec 16:47)

- النقاط المهمة renders from sections[i].keyPoints.
- The mind map renders from synthesis.mindMap.
Fixing one does not fix the other. When an item is anchored to one, check the other for the same claim.

## Second opinion, final version (parent, 29 Dec 16:47) - audit/review-batches/b18/SECOND-OPINION.md

Re-run found no second L29. One added item: R34 s01 t08, where the destination of scrotal lymph is right but the reason given (filtering waste and salts) is invented. Keep the destination, replace the reason with the one that earns marks.
L31 s08 t07 already handles gangrene correctly under peripheral vascular disease, so L29 is a single-turn correction, not a new convention.

## Second opinion R42-R45 (parent, 29 Dec 16:49) - audit/review-batches/b18/SECOND-OPINION-R42-R45.md

- R43 figure-label error: s04 calls the acetabulum label 7 and the obturator foramen label 12, where the figure's own legend says 17 and 18, and the same section gets it right twenty seconds later. Two turns, wording in the file.
- R45 meiosis timetable vs R35's handout: R45 gives 9 days for meiosis I and 19 for meiosis II; histology gives the primary spermatocyte's prophase alone as 10 days to 2 weeks and meiosis II as minutes. Same treatment as the epididymis/uterine tube: each keeps its own slide, and the turn carrying the second one names the other lecture's figure.
- L17 s10 t04 explains paraneoplastic hypercalcaemia as though the tumour made PTH. Slide 3's line is loose rather than wrong, so keep it and add that the mediator is PTHrP and PTH itself is suppressed.

## Batch 20/21 + delta (parent, 29 Dec 16:50) - audit/review-batches/b21/

- E39: two handout errors (oogonia at diplotene; no foreskin equivalent in the female) - slide-claims shape.
- B50 (second opinion): oxytocin described as relaxing uterine muscle, which the slide does say and which is wrong - slide-claims shape. B50 s03 t05 chains estrone into testosterone where the figure splits androstenedione two ways - plain replace.
- delta-rmzp: R59 teaches herpes simplex type 2 as a cervical carcinogen because slide 12 prints it beside HPV 16/18. Not supported. Both the turn AND the self-assessment key teach it; fix both or the site contradicts itself.
- Recurring false positives from the numeric sweep, DO NOT CHASE: R55's figure step labels, M57's gp120/gp41/p17/p24, R63's 15%, P69's tamoxifen and warfarin figures.
