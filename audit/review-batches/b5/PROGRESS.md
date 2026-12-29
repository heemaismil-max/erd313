# ERD 313 شرح review — progress

Reviewed tree: `heemaismil-max/erd313` at commit `4732fcd` (2026-12-29 16:24 +0200). Files in this folder are the deliverable; `README.md` defines the item format and the cross-lecture defects.

## Done (12 of 70)

| lecture | id | wrong | weak |
|---|---|---|---|
| 1 Anatomy | L01 | 1 | 4 |
| 2 Histology | L02 | 6 | 9 |
| 3 Biochemistry | L03 | 7 | 5 |
| 4 Physiology | L04 | 1 | 3 |
| 5 Physiology | L05 | 2 | 6 |
| 6 Physiology | L06 | 1 | 3 |
| 7 Pathology | L07 | 4 | 5 |
| 8 Pathology | L08 | 1 | 2 |
| 9 Pharmacology | P01 | 0 | 5 |
| 10 Anatomy | L10 | 1 | 1 |
| 11 Histology | L11 | 2 | 3 |
| 12 Physiology | L12 | 0 | 4 |

## Remaining (58), in site order

L13, I01, L15, L16, L17, P02, P03, L20, L21, L22, L23, A01, L25, P04, P05, L28, L29, L30, L31, P06, P07, R34, R35, R36, R37, E38, E39, R40, R41, R42, R43, R44, R45, B46, R47, R48, P48, B50, R51, R52, R53, R54, R55, M56, M57, M58, M59, M60, R59, R61, R62, R63, Z65, Z66, R67, R68, P69, P70.

## How to resume (pipeline in /workspace/erd313-review/)

1. Clone the repo if it is gone: `git clone --depth 1 https://github.com/heemaismil-max/erd313.git /tmp/erd313repo` (about 1.1 GB, 20 s).
2. Re-run the automated checks: `python3 /workspace/erd313-review/scripts/analyze.py` (writes /tmp/analysis/<ID>.json; needs the repo at /tmp/erd313repo). It fits the audio duration model on all 674 clips, checks numbers and percentages against each slide page, section/page order, duplicate sentences, Arabic share, and voice signature.
3. Rebuild the reading packets: `python3 /workspace/erd313-review/scripts/packet.py` (writes /tmp/packets/<ID>.txt — slide text page by page plus the full dialogue).
4. Read one packet, write `/tmp/findings/<ID>.json` (schema in the L01 file: items with `sev`, `angle`, `section`, `turn`, `where`, `old`, `problem`, `new`; ops `replace`, `insert_turn`, `split_turn`, `move_turns`, `convert_speaker`, `delete_section`, `delete_turn`, `replace_field`, `rerecord`, `note`), then `python3 /workspace/erd313-review/scripts/md.py <ID>` which verifies every `old` string byte-for-byte and writes `/downloads/review/<ID>.md`.
5. Copy findings back to /workspace after each batch: `cp -r /tmp/findings /workspace/erd313-review/`.

Audio: verbatim transcripts exist for L01-s01, L02-s01/s03/s06, B50-s03, R54-s01 (see the L01/L02 files). The duration model flagged only L02's five sections; the other 61 lectures' audio is duration-checked only, which is stated in each file.
