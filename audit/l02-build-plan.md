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
