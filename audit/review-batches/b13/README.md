# ERD 313 — explanation review files

What this folder is: one file per lecture, `review/<ID>.md`, listing the defects found in that lecture's الشرح (the dialogue text in `data/explain/<ID>.json` and the recordings in `data/explain/audio/<ID>-sNN.mp3`).

Reviewed tree: `heemaismil-max/erd313` at commit `4732fcd` (2026-12-29 16:24 +0200), read from the deployed site files, not from earlier reports. Slide text comes from `data/<ID>.csv` → `slideTexts.<ID>` (one string per slide, page order). If the site has moved past that commit, re-check each `exact` string before applying: items are anchored to section and turn numbers as they were in that tree.

## Defects outside the explanation text (cross-lecture)

These are not tied to one lecture's wording, so they have no home in the per-lecture files.

1. **Lecture numbering has two 61s and no 62.** `data/explain/R59.json` and `data/explain/R61.json` both carry `lecture.number: 61`, and `R62.json` carries 63. The site's lecture order and any "lecture N" label the student sees inherit that. Fix the numbers in the three files (R59 61, R61 62, R62 63) and re-check the index counts.

2. **The glossary page pointer collapses to p1 in six lectures.** L04, L06, L07, L08, L10 and L15 carry 80% or more of their terms on page 1 (L04 68 of 73, L06 50 of 54, L07 33 of 35, L08 30 of 31, L10 38 of 40, L15 89 of 101), so the "where it is defined" pointer is useless in those six. Each of their files lists the mapping to apply.

3. **Dialogue shape: some lectures have no second voice.** Counted per section (a section with no student turn at all): R43 has none in any of its 12 sections, L11 7 of 8, R34 5 of 6, M58 4 of 8, L07 4 of 5, and one section each in M56, M57 and P70. In L15 the roles are inverted: the student speaks 92 words for every 100 the teacher speaks. Each of those lectures' own file names the turns to convert; the pattern is the teacher asking himself a question and answering it, or the student reciting the content while the teacher says "ممتاز".

4. **The narration reads the deck instead of teaching it.** Phrases like "السلايد بيقول" and "المكتوب" are the tell: L23 uses them 65 times, R62 46, R36 43, B46 40, R44 40, P48 34, R61 33, A01 33, R45 32, R68 32, then a long tail above 20 (L17, L31, R67, P01, R51, Z65, E38, I01, R41, R42, R47, Z66). P01 and R47 also read slide headings aloud ("A) pharmacological treatment..."), and P01, A01 and P04 each close by reading the reference list and its page numbers (P04: "USMLE Step 1 Lecture notes 2020، الصفحات 21 و 227 و 231 و 232 و 235"). P03 is the extreme case: it opens 19 turns with the slide named and carries the English headings over word for word ("Clinical uses: Grave's، و primary inoperable thyroid carcinoma"). Confirmed lecture by lecture as the review reaches them; the counts here are the shortlist, not the verdict.

5. **The narration talks about the build instead of the medicine.** Turns that say the point will be "recorded in the warnings", or otherwise refer to the log, the file or the tooling, tell the student about the production instead of the medicine. Found in B46 (3 turns: s16, s06, s11), R41 (4 turns: s08 four times, s10 once), R44 (2 turns: s13, s08) and R47 (1). Where the turn that carried the line was answering a student's question, the answer is displaced and the item is `wrong`; where it is only noise in a turn with nothing else lost, it is `weak`. The same sweep over this reviewer's range (L13, I01, L15, L16, L17, P02, P03, L20, L21, L22, L23, A01, L25, P04) returns zero hits.

6. **The lecture opens by reading the title slide and the professor's name.** P03 ("ومكتوب على السلايد الأول اسم الدكتورة Prof. Hanan Sayed Mohamed Farghaly"), L23 ("وتحته اسم د. عزة صالح الدين عبد الحافظ"), A01 ("والدكتورة أسماء محمود أحمد كاتبة ال aims") and P04 ("ومعانا فيها دكتورة راشا باخيت") all spend their first turn on the title block. Four of this reviewer's fourteen. The student gains nothing from the name, and the turn that could have framed the lecture is used up. `weak` in all four, fixed in each file.

## Answer keys (checked in every lecture, from lecture 11 on)

Every self-assessment question's answer is checked against the handout and against the lecture's own text, and a wrong key is `wrong` even when the wording around it is fine. Two so far: **L11 s08 question 1** (keyed to the pituitary where the lecture's own section 3 describes the thyroid's thyroglobulin cycle) and **L02 s05 question 1** (keyed to 65-70% of chromophiles where the slide's table gives 37 of 48, about 77%, and the lecture tells the student not to use the 65-70 figure). Assume more are waiting in the lectures not yet reviewed.

## Where the writer's time buys most (after 26 lectures)

By how much the defect harms studying, not by count:

1. **L07 (pathology, pituitary adenomas)** — the lecture is thin: a whole adenoma type missing, acromegaly reduced to one sentence, and four of five sections have no student voice. This one needs writing and re-recording, not line edits.
2. **L11 (histology, thyroid)** — one wrong answer key plus seven of eight sections with no student voice, and the self-assessment read out option by option. A rewrite of most turns and all eight recordings.
3. **L03 (biochemistry, signal transduction)** — both tables the slides mark as required are skipped and the cGMP slide is half told; three English vocabulary lists read aloud. Additive writing, then three re-records.
4. **L02 (histology, pituitary)** — five recordings carry an English key-points read-out the text does not have, one section is empty, and the relations paragraph belongs to another lecture. Five re-records plus one deletion; the text itself is otherwise good.
5. **L25 (pathology, adrenal tumours)** — one item, but it is the kind that costs marks: slide 2 gives an adenoma as 1-2 cm and 50-100 gm, the lecture notices the contradiction and leaves both numbers standing, so the student revises a weight that belongs to a carcinoma. The rest of the lecture is the cleanest pathology in the block.
6. **L22 (physiology, aldosterone)** — one wrong mechanism: it says ACTH is never fully absent in pituitary failure, where slide 5 says total absence significantly reduces aldosterone. Everything else in the lecture is right, and its primary/secondary contrast is the best explanation in the block.
7. Everything else in this range (L20, L21, L23, A01, P03, P04, plus L01, L04, L05, L06, L08, L10, P01, L12) is small: a skipped list, a misread figure, a glossary entry, one duplicated passage, a turn spent on the title slide or the reference list. Half an hour each, no re-recording except where the text changes.
8. The article-prefix tic is site-wide and cheap to fix in one pass: every English term carries the Arabic article ("ال cortex", "ال aldosterone"). Worst in this range: L22 101 per thousand words, L21 79, L23 52, I01 52, L15 67, L16 67; zero in P03 and L20, which put the English in brackets after every Arabic term instead, the opposite fault.

The long pole across the site is re-recording, not editing: L02 5 clips, L07 5, L11 8, L03 3 so far, all of them already 3-20 minutes of audio.

## The ten passes

Each lecture was read ten times, once per angle. Every file states the verdict for all ten, including the angles that came back clean.

| # | angle | what it checks |
|---|-------|----------------|
| 1 | medical accuracy | every claim against the handout/slide text on the page the turn sits on |
| 2 | terminology | English term → Arabic rendering: correct, consistent within the lecture and across lectures, and the term table matches the spoken text |
| 3 | numbers | every number, dose, percentage and unit against the slide it came from, including what a percentage is a percentage of |
| 4 | coverage | every slide represented, nothing skipped, nothing invented |
| 5 | order and ranges | section order, the slide range each section claims, and the page each turn sits on |
| 6 | spoken naturalness | read aloud as a lecturer would say it: bookish, repetitive or hard-to-say Arabic |
| 7 | audio vs text | what the mp3 says against the section text, including length |
| 8 | internal consistency | sections contradicting each other, the same point stated twice |
| 9 | student clarity | can a third-year follow it once, in order, without going back |
| 10 | the night before | what a student revising the night before the exam would still be missing |

## Item format (machine-applicable)

Each item is one block. `W` = wrong (must fix), `K` = weak (worth fixing).

```
## W3 · angle 3 · s02 t07 p2 · numbers
anchor: sections[1].turns[6].text
exact: «…the exact text as it is in the file…»
problem: what is wrong and why
fix: «…the corrected text…»
```

Rules the editor can rely on:

- `sNN` is the 1-based section index in `sections[]`; `tNN` is the 1-based turn index inside that section's `turns[]`; `pN` is the slide number the turn carries.
- `anchor` is the JSON path the item applies to. For a text fix it is `sections[i].turns[j].text`; for a structural fix it names the field, e.g. `sections[3].pages`, `lecture.number`, `sections[10]`.
- `exact` is copied byte-for-byte from the file at the reviewed commit, and is delimited by `«` and `»` so quotes inside the text do not break parsing. A text fix replaces the whole `text` value with `fix`. If the fix is a phrase inside a longer turn, the block says `scope: phrase` and `fix` is the replacement for `exact` only.
- `fix` is the corrected wording, written to be dropped straight in: same register as the surrounding dialogue (Egyptian Arabic, English medical terms inline, no diacritics), same speaker, same length within a few words.
- Audio items have `anchor: audio/<ID>-sNN.mp3` and `action: re-record`; `fix` is the text the recording must say. A re-record is only listed when the recording and the text disagree, or the text itself changes in a way the audio would have to follow.
- Nothing in these files edits the site. They are findings for the editor to apply, then re-record what the audio items name.

**When the handout itself is wrong.** If a correction contradicts a claim the slide prints, the fix never silently replaces the slide's claim. The turn states what the slide says, in the slide's words, then says plainly that it is wrong and why, and names the correct version, so he can answer the exam the way the doctor wants and still know the truth. Such items stay marked `wrong` and say in `problem` that the handout carries the error. First case: L16 s02 t03, where the handout lists anti-TSH-receptor antibodies under Hashimoto.

## How the audio was checked

- All 674 recordings: duration against the length of the text they are supposed to read, fitted on the whole corpus (Arabic letters, Latin letters and digits get separate rates; residual spread ±7%, so a ±30% deviation is a real mismatch). This catches stale recordings and missing or extra clips.
- Verbatim transcripts (Arabic + English) of the clips where the duration did not fit, plus the four sections the build ledger says kept an old recording after a text change (B50-s03, B50-s08, R44-s03, R54-s01) and spot checks across subjects. Each file says which of its clips were transcribed.
- Not done: a verbatim transcript of all 674 clips. Where a lecture's audio is only duration-checked, its file says so. A text edit made after recording that keeps the length within 30% would not be caught by duration alone; those sections are listed in the "re-record after text change" note in each file.
