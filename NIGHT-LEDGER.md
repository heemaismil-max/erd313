# Night shift ledger — Block ERD 313, 29 December 2026

Everything here was done in a working copy of `heemaismil-max/erd313` on branch `main`. **Nothing was pushed, deployed or published.** The repo holds only built output, so each entry is written to be replayable into the source tree.

Replay: `python3 scripts/night_patch.py`, `night_patch2.py`, `night_patch3.py` (in that order) re-apply every content change below; each asserts the value it expects before writing. `night_reconcile.py` re-applies them on top of an incoming data drop.

## 1. Content changes (data/*.csv)

Each line: item id · file · field · before → after.

### I01:2414  (data/I01.csv)
- `prompt`
  - before: `"What is the pathognomonic autoantibody specific for?"`
  - after:  `"The pathognomonic autoantibody in Graves' disease is specific for:"`
- `c`
  - before: `3`
  - after:  `4`
- `correction`
  - before: `"<absent>"`
  - after:  `"The stem had lost the disease it was asking about, and the key was Thyroglobulin. Restored to Graves' disease and keyed to the TSH receptor: the handout says Hashimoto's target antigen is unknown and calls anti-TPO and anti-Tg non-specific, while Graves' target antigen is the TSH receptor and TRAbs are the specific antibody. The same option set is keyed the same way at I01:3548."`
- reason: stem had lost the disease it asks about; the same option set is keyed TSHR at I01:3548 and the handout (I01 slides 3-4) makes the TSH receptor the target antigen in Graves with TRAbs the specific antibody, while Hashimoto's antigen is unknown and TPO/Tg are called non-specific

### P01:2553  (data/P01.csv)
- `c`
  - before: `1`
  - after:  `0`
- reason: keyed Methimazole for an infertility regimen; siblings 3447 and 2192 key Follitropin

### L10:2594  (data/L10.csv)
- `c`
  - before: `3`
  - after:  `4`
- reason: keyed Somatropin for variceal bleeding; P01:1843 and P01:4188 key Vasopressin

### L11:2558  (data/L11.csv)
- `c`
  - before: `1`
  - after:  `2`
- reason: the handout's table has C cells larger and paler than follicular cells, so "larger" is true; the false statement is "stain more intensely"

### L11:2563  (data/L11.csv)
- `prompt`
  - before: `"Which is true about zona reticularis of the"`
  - after:  `"Which is true about zona reticularis of the adrenal cortex?"`
- `c`
  - before: `3`
  - after:  `4`
- reason: chromaffin cells are the adrenal medulla, not the zona reticularis; stem was cut after "of the"

### L11:2563  (data/L21.csv)
- `p`
  - before: `"L11"`
  - after:  `"L21"`
- reason: wrong lecture: moved to L21

### L11:3117  (data/L11.csv)
- `o`
  - before: `["Large lipid droplets which store the precursor of thyroid hormones.", "Lysosomes for the digestion of iodinated thyroglobulin.", "Colloid which stores the active thyroid hormone.", "Well-developed Golgi which is the site of iodination of thyroglobulin"]`
  - after:  `["Large lipid droplets which store the precursor of thyroid hormones.", "Lysosomes for the digestion of iodinated thyroglobulin.", "Colloid which stores the inactive thyroglobulin precursor.", "Well-developed Golgi which is the site of iodination of thyroglobulin"]`
- reason: colloid stores the inactive thyroglobulin precursor, not the active hormone

### L22:1312  (data/L22.csv)
- `c`
  - before: `2`
  - after:  `0`
- reason: a high aldosterone-to-renin ratio means suppressed renin, i.e. primary aldosteronism

### L30:1362  (data/L30.csv)
- `o`
  - before: `["Secreted from α-cells of pancreas", "Hypoglycemia promotes its secretion", "Has intracellular receptor", "It decreases blood glucose level", "Mediates its action through cAMP"]`
  - after:  `["Secreted from α-cells of pancreas", "Hypoglycemia promotes its secretion", "Has intracellular receptor", "It raises blood glucose by stimulating glucose release from the liver", "Mediates its action through cAMP"]`
- reason: second false option in an EXCEPT item; glucagon raises blood glucose

### L25:1335  (data/L25.csv)
- `o`
  - before: `["Many tumors have a 1p deletion", "It can cause hypertension", "It is usually an aggressive, malignant tumor", "It is derived from neural crest cells", "It occurs in the adrenal cortex"]`
  - after:  `["Many tumors have a 1p deletion", "It can cause hypertension", "It is usually an aggressive, malignant tumor", "It is derived from mesodermal cells", "It occurs in the adrenal cortex"]`
- reason: a second true option in a "which is true" item; the handout says malignancy cannot be judged from morphology

### L13:1501  (data/L13.csv)
- `o`
  - before: `["Increase osteoclastic activity.", "Increased plasma calcium level.", "Increased sodium level in the blood.", "Increase the formation of new osteoclast", "Increase the osteoblastic activities and enhance calcium deposition in bone."]`
  - after:  `["Increase osteoclastic activity.", "Decreased plasma calcium level.", "Decreased activity of the osteoclasts.", "Decreased formation of new osteoclasts.", "Increase the osteoblastic activities and enhance calcium deposition in bone."]`
- reason: three more options that are not calcitonin effects; rewritten to true effects so the keyed option is the only false one

### L12:1249  (data/L12.csv)
- `correction`
  - before: `"The answer key was corrected against the 2026 answer file: the earlier key was \"Thyroid hormone\"."`
  - after:  `null`
- reason: self-contradictory correction note that named the current key as the earlier one

### R40:1859  (data/R40.csv)
- `correction`
  - before: `"The answer key was corrected against the 2026 answer file: the earlier key was \"The isthmus has less folded mucosa.\"."`
  - after:  `null`
- reason: self-contradictory correction note that named the current key as the earlier one

### R67:2231  (data/R67.csv)
- `prompt`
  - before: `"Mammary duct ectasia is due to elevation of:"`
  - after:  `"Mammary duct ectasia is associated with elevation of:"`
- reason: the handout says the aetiology of mammary duct ectasia is unknown with a possible prolactin role, so the stem must not assert it

### B46:2279  (data/B46.csv)
- `items`
  - before: `["46,XY genotype;", "internal genital organs: testes present (usually undescended) with no uterus or fallopian tubes, because MIS from the testes causes regression of the Mullerian ducts and the androgen insensitivity prevents development of the Wolffian structures.", "External genitalia are female."]`
  - after:  `["46,XY genotype.", "Internal genital organs: none are present. The testes produce MIF, which regresses the paramesonephric (Mullerian) structures, so there is no uterus, cervix, fallopian tube or upper vagina; the mesonephric (Wolffian) structures cannot respond to testosterone, so there are no ductus deferens, epididymis, seminal vesicles or prostate.", "Phenotype: normal female external genitalia with a short blind-ending vagina, and testes in the labia majora, inguinal canal or abdomen.", "Some keys write \"female internal genitalia\"; the handout (B46 slide 6) does not support that and lists the internal sex organs as absent."]`
- reason: the model answer never filled the second blank; the handout lists the internal organs as absent, not female

### Z66:2369  (data/Z66.csv)
- `c`
  - before: `-1`
  - after:  `1`
- `details`
  - before: `["The handout (Lecture 66) lists the male genital manifestations of Wuchereria bancrofti as acute hydrocele, chronic hydrocele, lymph scrotum, chylocele, superficial scrotal lymphangiomatosis, acute inflammation of the scrotum and penis, tender scrotal nodules, and elephantiasis of the scrotum.", "None of the five printed options is on that list. Inguinal lymphadenitis and lymphedema is the general lymphatic picture, not a genital manifestation; orchitis and epididymitis are not on the list (the handout mentions epididymitis under schistosomiasis); hanging groin and leopard skin belong to onchocerciasis.", "The question is kept as the paper printed it, with no answer key, so mark it yourself.", "Two readings disagree on this one, so the site keys no answer: slide 9 of this lecture lists the hanging groin (from inguinal adenopathy and skin atrophy) among the genital complications of bancroftian filariasis, while the correction note on this question attributes hanging groin to onchocerciasis. Read the slide, then mark yourself."]`
  - after:  `["The handout (Lecture 66, slide 8) gives the pathogenesis of bancroftian filariasis as fever with recurrent lymphadenitis, lymphangitis and finally lymphedema and lymphatic obstruction, causing swellings of the legs, feet and scrotum.", "That is what supports \"Inguinal lymphadenitis and lymphedema\". The bulleted list of male genital manifestations does not include any of the five options, so a strict reading of that list alone would argue for none of them.", "Hanging groin is onchocercal on this handout: slide 9 gives it as an unusual complication of Onchocerca volvulus, and the slide 9 photograph is captioned \"Onchocerca hanging groin\". Leopard skin is also onchocercal. Epididymitis is listed under schistosomiasis, and orchitis is not in the handout.", "Keyed to the pathogenesis sentence rather than the bulleted list; the card says so."]`
- `correction`
  - before: `"No answer key: the lecture slide and this note disagree. The slide lists the hanging groin as a complication of bancroftian filariasis; the note attributes hanging groin to onchocerciasis. The question is kept as the paper printed it and marked by hand."`
  - after:  `"Keyed against slide 8's pathogenesis sentence (recurrent lymphadenitis and lymphangitis, then lymphedema and lymphatic obstruction with swelling of legs, feet and scrotum). The bulleted list of genital manifestations contains none of the five options, and hanging groin and leopard skin belong to onchocerciasis on this handout."`
- reason: settled: the pathogenesis sentence on slide 8 (recurrent lymphadenitis and lymphangitis, then lymphedema and lymphatic obstruction) supports option 1; hanging groin and leopard skin are onchocercal on this handout

### R68:3442  (data/R68.csv)
- `c`
  - before: `0`
  - after:  `1`
- reason: irregular firm mass with dilated ducts in fibrous tissue is fibrocystic disease on the handout; the same stem is keyed that way in the official Summer 2021 key at R67:2351 and R68:4182

### P69:2966  (data/P69.csv)
- `c`
  - before: `1`
  - after:  `2`
- reason: same stem as R68:3442, keyed Fibroadenoma; the handout makes it fibrocystic disease

### R61:3045  (data/R61.csv)
- `prompt`
  - before: `"The nuclear features of cervical intraepithelial neoplasia"`
  - after:  `"The nuclear features of cervical intraepithelial neoplasia include all the following, EXCEPT"`
- `c`
  - before: `4`
  - after:  `0`
- reason: the EXCEPT was lost from the stem, so the key pointed at a true feature; the formative original R59:4038 has the EXCEPT and keys the decreased nuclear-cytoplasmic ratio

### R63:3425  (data/R63.csv)
- `prompt`
  - before: `"9- A 35 years pregnant female suffered from vaginal bleeding. Microscopic exmination of the tissue obtained by endometrial curettage showed malignant cytotrophoblast and syncytiotrophoblast. The most possible diagnosis is: Partial vesicular mole. Complete vesicular mole. Choriocarcinoma. Endometrial carcinoma"`
  - after:  `"A 35 years pregnant female suffered from vaginal bleeding. Microscopic examination of the tissue obtained by endometrial curettage showed malignant cytotrophoblast and syncytiotrophoblast. The most possible diagnosis is:"`
- `o`
  - before: `[]`
  - after:  `["Partial vesicular mole.", "Complete vesicular mole.", "Choriocarcinoma.", "Endometrial carcinoma"]`
- `c`
  - before: `-1`
  - after:  `2`
- `t`
  - before: `"mention"`
  - after:  `null`
- `items`
  - before: `[]`
  - after:  `null`
- reason: options were pasted into a written stem with no answer

### R62:2922  (data/R62.csv)
- `prompt`
  - before: `"VI.4 - Mention TWO causes of endometrial hyperplasia: (1 mark) TWO of the following: Hyperestrogenism due to: 1. The chocolate ovarian cyst refers to the"`
  - after:  `"The chocolate ovarian cyst refers to the"`
- `incomplete`
  - before: `"<absent>"`
  - after:  `true`
- `dupOf`
  - before: `"<absent>"`
  - after:  `["3884"]`
- reason: merged stem carrying four earlier questions; duplicate of the clean twin R62:3884, kept out of the pools

### R63:2927  (data/R63.csv)
- `prompt`
  - before: `"IX.3 - Mention FOUR microscopic features of polycystic ovary (2 marks) VI.3 - Name THREE of the germ cell tumors of the ovary: (1 1⁄2 mark) 30 - Enumerate TWO complications of mucinous cystadenoma: (1 mark) 1. Complete vesicular mole is not characterized by"`
  - after:  `"Complete vesicular mole is not characterized by"`
- `incomplete`
  - before: `"<absent>"`
  - after:  `true`
- `dupOf`
  - before: `"<absent>"`
  - after:  `["3892"]`
- reason: merged stem carrying three earlier questions; duplicate of the clean twin R63:3892, kept out of the pools

### R61:2915  (data/R61.csv)
- `incomplete`
  - before: `"<absent>"`
  - after:  `true`
- `dupOf`
  - before: `"<absent>"`
  - after:  `["2522"]`
- reason: cervical cancer question filed in the uterine lecture and already asked in R59; duplicate of R59:2522, kept out of the pools

### R59:2909  (data/M59.csv)
- `p`
  - before: `"R59"`
  - after:  `"M59"`
- reason: wrong lecture: moved to M59

### R61:2298  (data/R61.csv)
- `items`
  - before: `["(1) Hyaline degeneration;", "(2) cystic degeneration;", "(3) calcification;", "also red (carneous) degeneration and fatty degeneration."]`
  - after:  `["(1) Hyaline degeneration;", "(2) cystic degeneration;", "also red (carneous) degeneration and fatty degeneration."]`
- reason: own answer added calcification, which the handout does not list among the degenerative changes

### R68:2296  (data/R68.csv)
- `items`
  - before: `["(1) Invasive duct carcinoma of no special type (scirrhous/NOS);", "(2) medullary carcinoma;", "(3) mucinous (colloid) carcinoma;", "(4) papillary carcinoma (also tubular and inflammatory)."]`
  - after:  `["(1) Invasive duct carcinoma of no special type (scirrhous/NOS);", "(2) medullary carcinoma;", "(3) mucinous (colloid) carcinoma;", "(4) papillary carcinoma (also tubular)."]`
- reason: own answer added "inflammatory", which is not an infiltrating duct carcinoma type on the handout

### R67:1938  (data/R67.csv)
- `items`
  - before: `["Any 3: 1.", "Traumatic: a.", "traumatic fat necrosis, b.", "haematoma.", "Inflammatory: a.", "acute breast abscess, b.", "tuberculous lesion, c.", "gumma of syphilis, d.", "mammary duct ectasia.", "Hyperplastic lesion.", "Tumors: a.", "benign tumors, b.", "malignant tumors."]`
  - after:  `["Any 3 of the four groups:", "1. Traumatic: a. traumatic fat necrosis, b. haematoma.", "2. Inflammatory: a. acute breast abscess, b. tuberculous lesion, c. gumma of syphilis, d. mammary duct ectasia.", "3. Hyperplastic lesion.", "4. Tumors: a. benign tumors, b. malignant tumors."]`
- reason: answer items were split mid-sentence at the paper's a./b. markers

### R68:4536  (data/R68.csv)
- `prompt`
  - before: `"Enumerate 3 types of invasive (infiltrating) duct carcinoma. ((1.5 marks)) G O O D L U C K"`
  - after:  `"Enumerate 3 types of invasive (infiltrating) duct carcinoma."`
- reason: paper furniture left in the stem

### R68:4537  (data/R68.csv)
- `prompt`
  - before: `"Enumerate 4 risk factors for breast carcinoma (2 marks) Q I X · 5 . 5 M A R K S Complete each ½ mark"`
  - after:  `"Enumerate 4 risk factors for breast carcinoma."`
- reason: paper furniture left in the stem

### R61:2915  (data/R61.csv)
- `c`
  - before: `3`
  - after:  `-1`
- `incompleteKey`
  - before: `"<absent>"`
  - after:  `3`
- reason: cervical cancer question filed in the uterine lecture and already asked in R59; duplicate of R59:2522, kept out of the pools

### R62:2922  (data/R62.csv)
- `c`
  - before: `0`
  - after:  `-1`
- `incompleteKey`
  - before: `"<absent>"`
  - after:  `0`
- reason: merged stem carrying four earlier questions; duplicate of the clean twin R62:3884, kept out of the pools

### R63:2927  (data/R63.csv)
- `c`
  - before: `3`
  - after:  `-1`
- `incompleteKey`
  - before: `"<absent>"`
  - after:  `3`
- reason: merged stem carrying three earlier questions; duplicate of the clean twin R63:3892, kept out of the pools

### R51:3744  (data/R51.csv)
- `o`
  - before: `["Causes release of a single ovum in the form of secondary oocyte", "Occurs by production of stigma and its rupture within a short period", "Occurs 14 days prior to the onset of next menstrual cycle", "All of the above", "LH is necessary for final follicular growth and ovulation"]`
  - after:  `["Causes release of a single ovum in the form of secondary oocyte", "Occurs by production of stigma and its rupture within a short period", "Occurs 14 days prior to the onset of next menstrual cycle", "All of the above"]`
- `c`
  - before: `3`
  - after:  `3`
- reason: extra true option after the "All of the above" key; removing it leaves the key meaning all remaining options

### R54:2866  (data/R54.csv)
- `o`
  - before: `["Prostaglandins", "Oxytocin", "None are correct", "Estrogen", "All are correct"]`
  - after:  `["Prostaglandins", "Oxytocin", "Estrogen", "All are correct"]`
- `c`
  - before: `4`
  - after:  `3`
- reason: "All are correct" swallowed a false statement; the dead "None" option goes

### R53:1754  (data/R53.csv)
- `details`
  - before: `[]`
  - after:  `["The handout lists relaxing the pelvic ligaments to facilitate labour among estrogen's functions in pregnancy, which is why the combined option is the key."]`

### R55:1752  (data/R55.csv)
- `details`
  - before: `[]`
  - after:  `["Progesterone falls as well; the handout treats estrogen as the dominant inhibitor of lactogenesis, and that is the keyed answer."]`

### R55:2335  (data/R55.csv)
- `details`
  - before: `[]`
  - after:  `["Progesterone falls as well; the handout treats estrogen as the dominant inhibitor of lactogenesis, and that is the keyed answer."]`

### R55:2503  (data/R55.csv)
- `details`
  - before: `["From the 2026 question bank, reproductive questions, page 105."]`
  - after:  `["From the 2026 question bank, reproductive questions, page 105.", "Progesterone falls as well; the handout treats estrogen as the dominant inhibitor of lactogenesis, and that is the keyed answer."]`

### L25:1335  (data/L25.csv)
- `o`
  - before: `["Many tumors have a 1p deletion", "It can cause hypertension", "It is usually an aggressive, malignant tumor", "It is derived from mesodermal cells", "It occurs in the adrenal cortex"]`
  - after:  `["It is bilateral in most patients", "It can cause hypertension", "It is usually an aggressive, malignant tumor", "It is derived from mesodermal cells", "It occurs in the adrenal cortex"]`
- reason: a second true option in a "which is true" item; the handout says malignancy cannot be judged from morphology

### R45:583  (data/R45.csv)
- `o`
  - before: `["Contains the sperm", "Is alkaline and neutralises vaginal acid", "Is only a lubricant", "Clots the fibrinogen of the semen, and its profibrinolysin dissolves the clot after 15 to 30 minutes"]`
  - after:  `["Contains the sperm", "Is alkaline and neutralises vaginal acid", "Is only a lubricant", "Is rich in fructose, prostaglandins and fibrinogen and provides about 60% of the ejaculate"]`
- `details`
  - before: `["The seminal vesicle secretes a clotting enzyme that clots fibrinogen, helping the sperm stay in the vaginal fornix.", "It also secretes profibrinolysin, which dissolves the clot after 15 to 30 minutes so the sperm can move.", "The prostate's alkaline fluid neutralises vaginal acidity, and the bulbourethral glands lubricate."]`
  - after:  `["The seminal vesicle secretion is rich in fructose (an energy source for the sperm), prostaglandins and fibrinogen, and makes up about 60% of the ejaculate (handout slide 7).", "The clotting enzyme and profibrinolysin belong to the prostate secretion, not the seminal vesicle (handout slide 8): the enzyme clots the seminal fibrinogen and profibrinolysin dissolves the clot after 15 to 30 minutes.", "The prostate's alkaline fluid neutralises vaginal acidity, and the bulbourethral glands lubricate."]`
- `ar`
  - before: `"الحويصل المنوي بيفرز إنزيم تجلط وبعدها بروفبرينوليسين بيحل الجلطة بعد ١٥-٣٠ دقيقة."`
  - after:  `"إفراز الحويصل المنوي غني بالفركتوز والبروستاجلاندينات والفبرينوجين وبيمثل حوالي ٦٠٪ من السائل المنوي، أما إنزيم التجلط والبروفبرينوليسين فمن إفراز البروستاتا."`

### R45:274  (data/R45.csv)
- `o`
  - before: `["Contains the clotting enzyme for the seminal vesicle fibrinogen", "Is acidic and makes up most of the semen", "Is an alkaline milky fluid at about pH 7.5 that makes up about 30% of the semen", "Is only for lubrication"]`
  - after:  `["Contains fructose, which is the main energy source for the sperm", "Is acidic and makes up most of the semen", "Is an alkaline milky fluid at about pH 7.5 that makes up about 30% of the semen", "Is only for lubrication"]`
- `details`
  - before: `["The alkaline milky fluid of the prostate is about 30% of the semen and neutralises the acidity of the vaginal secretion.", "The clotting enzyme comes from the seminal vesicle, and profibrinolysin from it dissolves the clot after 15 to 30 minutes so the sperm can move.", "The bulbourethral glands give the mucoid lubricating secretion."]`
  - after:  `["The prostate secretion is an alkaline milky fluid at about pH 7.5, makes up about 30% of the semen and neutralises the acidity of the vaginal secretion (handout slide 8).", "It also carries the clotting enzyme, which clots the seminal fibrinogen, and profibrinolysin, which dissolves the clot after 15 to 30 minutes so the sperm can move.", "Fructose, prostaglandins and fibrinogen are the seminal vesicle's contribution (about 60% of the ejaculate), and the bulbourethral glands give the mucoid lubricating secretion."]`

### L29:1989  (data/L29.csv)
- `papers`
  - before: `"<absent>"`
  - after:  `["Final 2023 written"]`

### P69:2976  (data/P70.csv)
- `p`
  - before: `"P69"`
  - after:  `"P70"`

### P69:2977  (data/P70.csv)
- `p`
  - before: `"P69"`
  - after:  `"P70"`

### P69:2978  (data/P70.csv)
- `p`
  - before: `"P69"`
  - after:  `"P70"`

### P69:2979  (data/P70.csv)
- `p`
  - before: `"P69"`
  - after:  `"P70"`

### P69:2980  (data/P70.csv)
- `p`
  - before: `"P69"`
  - after:  `"P70"`

### P69:2981  (data/P70.csv)
- `p`
  - before: `"P69"`
  - after:  `"P70"`

### P69:2982  (data/P70.csv)
- `p`
  - before: `"P69"`
  - after:  `"P70"`

### P69:2983  (data/P70.csv)
- `p`
  - before: `"P69"`
  - after:  `"P70"`

### P69:2984  (data/P70.csv)
- `p`
  - before: `"P69"`
  - after:  `"P70"`

## 2. Site code changes (built output)

The repo holds only built output, so these were made inside the shipped files, the same way PATCHES-v333.md documents earlier ones. No source tree was available.

### 2.1 main.js — `kf(e)`, the paper page and paper-by-lecture page
- before: `let n=Ce.filter(o=>!o.incomplete&&at(o.src||"")===e)` — filtered on `src` only, so a paper question that is also a quiz question never appeared on its paper; and the same question reached the page twice from two lectures.
- after: filters on `(o.papers||[]).some(a=>at(a)===e)||at(o.src||"")===e`, then keeps one card per question (normalised prompt), preferring the copy that carries a key.
- reason: 13 named paper questions were missing from their papers; 8 papers showed 80 word-for-word duplicate cards (Mid 2021 showed 87 cards for a 75-question paper).
- NOTE: PATCHES-v333.md item 1 already claimed this fix. The shipped function did not contain it. The notes were wrong, not the code.
- verified: the patched function was executed in Node against all 70 data files. All 13 named questions resolve to a card on their paper (1705 via its keyed twin 4167, 1989 after its missing `papers` label was added), and 9 papers show 0 duplicate cards.

### 2.2 main.js — `__bankCounts()` fallback and the home headline
- before: fallback returned `{entries: Ce.length, unique, mcq, written, unmarkable:0, repeats:0}` — no `incomplete`, so the headline printed "undefined incomplete", and `entries` counted the four meta alert cards.
- after: fallback returns `entries: i.total||Ce.length`, plus `incomplete:0` and `gradable`; the headline prints `${__bankCounts().entries} questions (${__bankCounts().unique} unique · ${__bankCounts().incomplete||0} incomplete)`.
- reason: the first line of the site printed "undefined" in 36px type and counted four cards that are not questions.
- verified: executed in Node — with index.csv loaded it prints 4554 / 4206 / 21; before the index loads it prints finite numbers with incomplete 0, never undefined.

### 2.3 Lecture-7Q2XKD4M.js and Exam-5RTBWP9Z.js — `__ord(q)`, option order
- before: options were always permuted from the per-session seed, so "Both b and d" and "All of the above" pointed at letters that no longer meant what they said.
- after: `__ord` returns the stored order for any question whose option text refers to letters (all/none of the above, both X and Y, neither); the duplicated inline copy of the permutation in Exam-5RTBWP9Z.js now calls `__ord(m)`. Shuffling is untouched everywhere else and the grader is untouched.
- reason: 64 questions carry letter-referencing options, 61 of them gradable; after a shuffle they become unanswerable or self-contradictory.
- verified: syntax check on both files; the guard was run over the whole bank in Node — 64 items caught, all 15 named self-referential items caught, 3313 ordinary questions still shuffle.

### 2.4 main.css — dark-mode contrast in the explain tab (direction NOT changed)
- **Direction: fixed, after being settled from the file.** The two lanes disagreed, so the rules were read in file order: `.ex-shell{direction:rtl;text-align:right}` is the container; `.ex-block{text-align:start}` respects it; but `.ex-block,...{direction:ltr;text-align:left}` and `.ex-block p,.ex-block li,...{text-align:left}` came later and won, and `.ex-turn{...direction:ltr;text-align:left}` did the same for turns. So Arabic block paragraphs rendered left-aligned and LTR while inline `dir="rtl"` spans looked right — which is why it was not obvious at a glance.
- after: `.ex-block` left the LTR group and `.ex-turn` lost its direction/text-align, so the RTL shell governs them; `.ex-keys,.ex-fig,.ex-mind,.ex-q,.ex-card,.ex-case` keep `direction:ltr;text-align:left` because they are English content, and `.ex-keys li,.ex-q p,.ex-card p` keep `text-align:left`. The `dir="ltr"` spans on English terms inside Arabic sentences were not touched.
- verified: rules re-read in file order after the change — `.ex-shell` rtl, `.ex-block` start, `.ex-turn` nothing, English blocks still ltr; braces balanced. **Not verified in a browser.**
- **Contrast: changed.** 31 colour declarations across 45 `.ex-` selectors, plus 5 written as `var(--ink, #hex)` with a fallback the app never defines, now have `[data-theme=dark]` overrides pointing at `var(--ds-ink)`, `var(--ds-ink-3)`, `var(--ds-teal)` and `var(--ds-red)`. The seven selectors the lane named as uncovered (.ex-sec h3, .ex-page, .ex-speaker, .ex-tag, .ex-read, .ex-show, .ex-lead-meta) are all covered by the generated list — checked by grep.
- reason: against the dark page #100d0a those hardcoded colours fall to 1.19:1 (.ex-state, the loading/offline message) up to 3.5:1; light mode is unaffected.
- verified: braces balanced, overrides generated by parsing the file rather than by hand, coverage of the seven named selectors confirmed by grep. **NOT verified in a browser** — this needs a phone in dark mode before anyone calls it fixed.

### 2.5 PrivacyPage-37H4Z7EJ.js — the privacy page
- before: carried a whole "If you sign in with Google" section for a feature that does not exist (no button, Google disabled on the project), and its list of what leaves the device omitted five things.
- after: the Google section is gone; a new section "Exactly what is stored with your progress" lists the ticks, notes, written answers, right/wrong counts and mistake counts, spaced-review dates, exam results, certificate name and its dates, study-plan dates, slide drawings stroke by stroke, and the per-device label taken from the browser's user-agent string.
- verified: grep shows 0 occurrences of the Google heading and 1 of the new heading; `node --check` passes.

### 2.6 AccountPage-FN46SI3C.js — the sign-out label
- before: "Sign out (the account keeps it, this phone forgets it)" — but the progress is written to `erd313.cache.<uid>` and only the wipe option removes it.
- after: "Sign out (the account keeps it; a copy stays on this phone until you wipe it)".
- reason: the site recommends the shared-phone case, so the old wording was a lie about what stays behind.
- verified: grep + `node --check`. The stronger fix (make sign-out actually forget) is left as a decision — see section 5.

## 3. The repo's own checks

Two of them rejected conventions the data actually uses, so they could never pass. Both were relaxed, and both were then shown to still bite.

- `scripts/qa_check.py`: an item marked `incomplete` carries no key on purpose (its key lives in `incompleteKey`). It was reported as "invalid correct index c=-1". Now accepted.
- `scripts/validate_data.py`: a True/False item (`"t":"tf"`, no options, c 0/1) was reported as "written question with a key". Now accepted for c in {0,1} only.
- Proof they still bite, run on a scratch copy: L01:809 with its key set to 9 → `validate_data.py` says "L01:809: key 9 outside 0..3" and `qa_check.py` says "invalid correct index c=9 for 4 opts"; L04:995 (a True/False item) with c=2 → still "written question with a key (c = 2)"; B46:1103 given two options and a key → caught by the index/counts reconciliation.

State now: `python3 scripts/validate_data.py` reports **no errors** over 70 lecture files, 4558 items, 21 deliberately incomplete, and `qa_check.py` is clean except a per-file count check that disagrees with `index.csv` on 8 files by one item each (the lecture notice cards, which `datamodel.py` keeps out of the bank on purpose). That check predates tonight and is not caused by these changes.

## 4. Recordings — nothing deleted

The instruction to delete 17 orphan recordings was cancelled, and the scan is worth recording because the claim did not survive contact with the repo:
- `data/explain/audio` holds 679 `.mp3` files and **zero** `.m4a` files.
- L01 has five sections pointing at `s01`–`s05`; there is no `L01-s06` or `L01-s07`.
- R37 has twelve sections, all pointing at `s01`–`s12` `.mp3`.
- Every audio pointer in all 71 explain JSON files resolves to a file, and there is no unreferenced `.mp3` or `.m4a` on `main` or on `gh-pages`.

Nothing was deleted, and every audio pointer still resolves.

### 2.7 data/*.csv — True/False items and the written path (round 4)
- before: 11 True/False items (`"t":"tf"`) carried no options, so they sat on the written path where the verdict is computed from `c = -1`. The card printed "False" and painted the pick red whatever the student tapped; the screenshot of L07:1014 shows "True or false: a pituitary adenoma is usually a benign tumour", True tapped, and "False — That statement is false" underneath an explanation that says most are benign adenomas.
- after: each of the 11 (L04:995, L07:1014, L15:1187, L28:996, L31:4235–4239, P04:1046, P05:1050) now carries `o:["True","False"]` with its `c` and no `t`, so it renders as a two-option question and grades on `c`. L10:1191 already had the two options and was not touched.
- also: 7 written items (L11:2557, L12:2540, L31:2102, M59:2517, R35:2467, R41:2496, R47:2295) had no `t` field at all, so they rendered on the multiple-choice path with "No answer key in the source" and no way to answer; they now carry `"t":"mention"`.
- verified: `validate_data.py` reports no errors; a check over all 70 files finds 1 remaining `tf` item (L10:1191, which has both options and a valid key) and **0** gradable items whose key is outside its options.

## 5. Needs his decision

1. **The sync log never compacts** (security lane's numbers). Roughly 5k–10k rows per active student, about 2 MB each, replayed in full on a new device; at 150–250 classmates it reaches the free tier's 500 MB and every account stalls at once. Options: (a) prune the log after each device acknowledges a cursor, cheap but a device that stays away longer than the window has to re-pull everything; (b) keep a compacted snapshot row per student and drop the older events, more work, keeps new devices fast; (c) leave it and pay for a bigger tier. Not touched tonight: a schema change against the live project needs his call.
2. **Sign-out behaviour.** The label is now honest. Making sign-out actually forget the local copy is the better fix for the shared-phone case the site recommends, but it changes what a student loses if he signs out by mistake.
3. **The 12 masked images.** The figure questions whose correct option was highlighted in the screenshot now carry a permanent mask. They need a reveal: masked while unanswered, sharp once answered. Not built tonight.
4. **Arabic coverage.** 1,195 of 1,305 lecture-core questions carry an Arabic line (91.6%); none of the 3,253 imported ones do — quizzes, GDs, written book questions, past papers and formatives, in every one of the 70 lectures. Mass-writing them is a decision, not a bug fix.
5. **8 items deliberately unkeyed**: L04:2573, L15:2631, L15:2634, L28:2708, L29:2455, M58:2892, P02:3029, P48:2828. No defensible answer from the handout; they are the ones that need the source paper.
6. **`data/index.csv` dead fields.** `lectures` and `byPaper` are read by nothing; after tonight's rebuild they are consistent with the files, but they are still two more places to drift. Keep them or drop them.
7. **Two facts to record, no action taken**: a Mid 2026 paper with 50 questions exists in the bank and was in nobody's brief; and item n=2713 (a lecture 31 quiz question) is missing from the bank with nothing recording why.

## 6. Not done tonight

- **The sync fix** (byte caps on notes and ink with a visible counter, quarantining a 4xx batch, a way to see and discard a quarantined change, and Arabic messages for 23514 and friends). This is the highest-severity open item and it is untouched. I did not attempt it because it is a four-part change to the sync engine and I cannot exercise it in a browser tonight; a half-tested rewrite of the thing that carries a student's progress is worse than the bug.
- **The reveal for the 12 masked images.**
- **Mobile and tablet items 4–10**: slide zoom control and pinch on a phone, the exam hijacking lecture navigation, slide position on return, the study-plan table's 11–13px type, tap targets under 44px, section headings not scaling with the Aa control, the 57px update bar, the 20px gap under the sticky back bar, `html`/`body` staying light in dark mode, the fixed theme-color, the tablet hero's 410px.
- **The written-question lane's items 2, 5, 6 and 7**: copying 69 model answers from their twins, the 59 furniture prompts, ~130 blob answers to split into points, 11 stray "Any 2: a." answers, 22 multi-part prompts, the ordering of 257 unsourced written items, and the 175 duplicate clusters.
- **P4 cosmetic strip** beyond the gynae items: 156 prompts with "(2 marks)", 37 letter-spaced headings, 4 "IX.3-" prefixes, 50 tags inside prompts, 22 build notes.
- **P5** 41 repeats without the "مكرر" label.
- **Placement** beyond L11:2563 → L21, R59:2909 → M59 and the nine P69 → P70 moves.
- **P3** the duplicate pairs whose two copies key different answers: 7 were settled and applied; the rest were to be settled by the medical reviewers and never arrived.
- **R45:3316, R52:2848** truncated option lists, and the R54/R55 placement swaps.

## 7. How to read the verification in this file

Three different strengths are in use, and they are not interchangeable:
- **Executed against the real data** (strongest available tonight): the paper filter, the headline counts, and the option-order guard were run in Node against all 70 data files, with assertions. Those are behavioural tests of the shipped code.
- **Static checks**: `node --check` on every file I edited, brace balance on main.css, grep for the strings that should be gone and the ones that should be there.
- **Not verified at all**: anything that needs a browser. Nothing in this ledger was seen on a page. The CSS, the privacy page and the sign-out label are text-and-syntax verified only.

There is no browser in this working environment and the cloud browser cannot reach a local server, so "open a paper page and watch the 13 questions appear" was not possible tonight. The Node harness is what stands in for it, and it is why I am willing to call the paper fix done and the CSS only "changed".

## 8. Reported during the night and NOT started

These arrived after the passes above and are untouched. They are listed so nothing is mistaken for done.

- **A data-only deploy never reaches a returning student.** `/data/` is cache-first and its cache only clears on a `build_site.py --version` run, so pushing data without bumping the version leaves a returning student on old questions forever. Five such commits are already in the history. This is the root cause of the stale "undefined incomplete" header the phone lane saw. Fix: content-hash the data URLs or make `/data/` stale-while-revalidate, plus a build check that fails when data changes without a version change.
- **Search does not search slides on a fresh open.** Slide text is only in memory once a lecture bank loads, and the search route loads none: "pharmacokinetics" returns 0 hits fresh, 8 after visiting `#/week`. Fix: build `data/slides.csv` (~599 slides, ~191 KB gzipped) and fetch it on the first search.
- **Spaced review never surfaces anything**, and the question-level queue lives in localStorage rather than in the state, so it is missing from the progress code, the backup and the sync, and empties on a second device. Same root cause, per the engineering lane.
- **Mistakes cannot be cleared by re-answering**: answered MCQs render with all options disabled.
- **3D model**: "Show <gland> big" renders a black panel; returning via "Show everything" leaves the camera zoomed.
- **Certificate dates are UTC** — a certificate issued 01:11 Cairo reads the previous day.
- **Search caps at "the first 40 of 558 matches"** with no way to see the rest.
- **Home "Custom exam" reopens the last finished exam's review** instead of a builder.
- **Study-plan chips act as exclusion toggles**, and "A day" disagrees with "A day max".
- **Navigation is network-first with no timeout**; `#/week`, `#/certs`, `#/cram`, `#/corrections` download all 70 banks (3.19 MB raw) when the 15.6 KB slim list would do; progress is one 2–2.4 MB localStorage key with no `navigator.storage.persist()`; path-style deep links cost a 404 plus a second boot.
- **26 genuinely merged prompts** (the reviewer's list), the **62 legitimately long GD and paper items** (leave alone), and the "Case 3, part 2" labelling idea.
- **The written-question lane's items 2, 5, 6, 7** as already listed in section 6, plus the micro/parasitology lane's blockers (M59:2517/2902/2990 as repeats of M59:3990; Z66:4519's pasted pathology section; Z66:2952/4011/2531 agreeing with 2369; the two-true-option class at Z65:3579, Z65:2938/4003, B46:2809, M59:2906/M60:2994).

## 9. Where the work is

Branch `main` in the working copy at `/workspace/erd313`, two commits on top of the clone (`bbcef21`, `4eaf36d`). **Not pushed, not deployed, no publishing key used.** `git status` is clean, so everything described here is in those two commits.

## 10. Browser verification checklist

Run this against the live site after he approves a deploy. Every line is one change from this ledger, with the URL, the action and the thing that must appear. Nothing in section 2.4 to 2.7 counts as fixed until its line here passes. Base URL: `https://heemaismil-max.github.io/erd313`.

| # | Change | URL | Do this | Pass looks like |
|---|--------|-----|---------|-----------------|
| 1 | True/False grades on `c` | `#/l/L07?q=1014` | open fresh, tap **True** | the pick turns green/correct and the explanation reads "Most are benign adenomas…"; no red "False — That statement is false" |
| 2 | True/False, the other way | `#/l/L07?q=1014` | reload, tap **False** | the pick is marked wrong, not silently accepted |
| 3 | True/False, a False-answer item | `#/l/L04?q=995` | tap **False** | marked correct; tap **True** on a reload → marked wrong |
| 4 | Arabic runs right-to-left | any lecture → **الشرح** tab | scroll to any Arabic paragraph | the paragraph is flush right with a straight right edge and a ragged left edge; English terms inside it sit inline without breaking the line |
| 5 | Arabic turns | same tab | look at the teacher/student turn list | each turn is right-aligned, not left |
| 6 | Dark-mode contrast: the offline message | any lecture → الشرح, dark theme, then turn the phone's data off and reload | wait for the state line | the "offline/missing/loading" line is clearly readable on the dark background, not an empty box |
| 7 | Dark-mode contrast: the rest | same, dark theme | check the warning box, the retry button, the slide page chips, the tags, "أظهر الإجابة", the play buttons | all legible; nothing at roughly 2.5:1 |
| 8 | Headline counts | home | load the home page | "70 lectures · 4554 questions (4206 unique · 21 incomplete)" and "3384 multiple choice + 1170 written" — never "undefined" |
| 9 | Paper page completeness | `#/paper/Mid 2021` | search the page for questions 1400, 1413, 1422, 1445, 1458, 1466 | all six present and answerable |
| 10 | Paper page duplicates | `#/paper/Mid 2021`, `#/paper/Summer 2021` | scroll the whole paper | no question appears twice; the card count is the paper's own count |
| 11 | Letter-referencing options held in order | `#/l/L04?q=1216` and `#/l/L28?q=1350` | open each | options are in stored order, "All of the above"/"Both b and d" last, and the keyed answer grades correct |
| 12 | Ordinary questions still shuffle | any plain MCQ, e.g. `#/l/L01?q=809` | reload twice | option order changes between sessions and the answer still grades correct |
| 13 | Privacy page | `#/privacy` | read the sections | no "If you sign in with Google" section; "Exactly what is stored with your progress" is present and lists certificates, plan dates, mistake counts, drawings and the device label |
| 14 | Sign-out label | `#/account` | read the second sign-out button | "Sign out (the account keeps it; a copy stays on this phone until you wipe it)" |
| 15 | 3D model, "show big" | `#/l/L01` → 3D model | tap **Show Thyroid gland big** | the gland renders; the panel is not black |
| 16 | 3D model, back to all | same | tap **Show everything** | the camera returns to the whole model, not a two-organ close-up |
| 17 | Certificate date | `#/certs` | issue a certificate between midnight and 02:00 Cairo | the date is that local day, not the previous one |
| 18 | Custom exam route | home | tap **Custom exam** | the exam builder opens; not the last finished exam's review |
| 19 | Study plan table | home → study plan | look at the table on a phone | readable at arm's length; the "A day max" number is respected; tapping a subject chip adds it rather than removing it |
| 20 | Tap targets | the controls listed by the phone lane (day chips, subject buttons, the keep-signed-in checkbox, "Or use a code instead", Arabic slide chips, أظهر الإجابة, شغّل تسجيل القسم, اسمع الشرح بالسلايدات, Suggest an explanation, Leave the exam, update bar buttons) | measure each | every one is at least 44×44 |
| 21 | Question-level spaced review | set one question's review date to yesterday (progress → the question), then home | load home | the TODAY area lists it instead of "Nothing is due for review today" |
| 22 | Mistake bank clears | answer a question wrong, then answer the same question right | re-answer | it leaves the mistake list and "Drill N mistakes" no longer counts it |
| 23 | Search finds slides on a fresh open | open a new tab, go straight to search, search "pharmacokinetics" | search | slide matches come back without visiting a lecture first |
| 24 | Stale build | deploy, then load the site with the old worker still installed | load | the header is correct without pressing Update |
| 25 | Offline use | airplane mode, reopen a lecture already visited | open الشرح | it loads from cache and the offline line is readable (see 6) |

## 11. Rotation passes actually run

Each line is one pass with its own area, its own check and its own verdict. `scripts/night_pass.py` runs them; it is re-runnable.

| Pass | Area | Found | Changed | Verified |
|------|------|-------|---------|----------|
| 1 | Question bank structure across all 70 files | 7 prompts under 12 characters | none — all seven are legitimate short stems ("The seminal vesicle secretion:", "Administration of estrogens in women will:") | script, re-runnable |
| 2 | Import damage and encoding | clean: no mojibake, no "undefined"/"NaN" in any text, every item's `p` matches its file | none | script |
| 3 | Answer-key shape | clean after rounds 1–6: 0 gradable items with a key outside its options, 0 written items carrying a key | rounds 1–6 | script |
| 4 | Duplicate links resolve | clean: 246 `dupOf` links, every one points at an item that exists | none | script |
| 5 | Figure files exist | clean: every `img` under `data/qimg/` resolves | none | script |
| 6 | Service worker precache list | clean: all 36 `CORE` paths exist on disk | `sw.js` data rule (section 2.8) | script + `node --check` |
| 7 | Written-path field values | clean: every `t` is one of the ten the app knows | round 4 added 7 | script |
| 8 | Question numbers unique per lecture | clean | none | script |

### 2.8 sw.js — a data-only deploy now reaches a returning student
- before: `if (hit && (versioned(url) || url.pathname.includes('/data/'))) return hit;` — the question data was pure cache-first, and its cache only clears when a new worker installs. Pushing data without a version bump left a returning student on the old questions indefinitely; five such commits are already in the history.
- after: versioned assets stay pure cache; `/data/` is stale-while-revalidate — the cached copy answers immediately and a `cache: 'no-store'` fetch replaces it in the background, so the next open has the new file. Offline still falls back to the cache.
- verified: `node --check`; the change is inside the existing handler and leaves the navigate and audio branches untouched. **Not verified in a browser** — checklist lines 24 and 25.
- still open: the build-time check that fails when data changes without a version bump. The worker change makes it less urgent, not unnecessary.

### Content totals after all rounds
77 content changes across 27 lecture files (51 + 10 + 12 + 18 + 7, minus moves), 9 code changes, 2 check-script corrections.

### 2.9 main.js — the sync engine (quarantine and plain errors)
- before: `pushAll` sent up to 200 events in one transaction and rethrew any error, so one oversized item rejected the whole batch and nothing in it landed; retry then ran 15s, 45s, 2m, then every 5 minutes forever, and the student saw the raw server text ("new row for relation progress_events violates check constraint progress_events_value_size") in English inside an Arabic interface.
- after: a 4xx no longer loses the batch. The batch is retried one event at a time, the events the server rejects are moved to a quarantine list (`erd313.quarantine.<device>`) and left in the outbox, and the rest land. `run()` filters quarantined events out of every later push so they cannot block the account again. 401, 403 and 429 are re-thrown, not quarantined, because an expired session or a throttled server is not a bad event. The engine gained `quarantineList()` and `discardQuarantined()` for the UI, and `emit()` now carries `quarantined: n`. Errors are mapped to four plain Arabic sentences plus a safe default; no constraint, relation or column name can reach the student.
- verified: `node --check`; `plainError` was extracted and run against five real shapes (23514 with the constraint text, 401, 429, 500, and the site's own message) — the constraint case returns the "too long" Arabic sentence and no database name appears in any output.
- **not done**: the byte caps with a visible counter, and the button that calls `discardQuarantined()`. Without the caps a long note is quarantined rather than saved, and without the button he cannot clear one. Both are on the checklist as not built, and both are the next thing to do in this file.

### 2.10 browse-ATAXGLRU.js and data/slides.csv — search finds slides on a fresh open
- before: search read slide text from `R[lectureId]`, which is only populated once a lecture bank has loaded, and the search route loads none. "pharmacokinetics", a word that appears only on slides, returned nothing on a fresh open.
- after: `data/slides.csv` is built from the 70 `slideTexts` blocks — 599 slides, 586 KB raw, 188 KB gzipped — and fetched once on the first search; the slide loop falls back to it for any lecture whose bank is not in memory. The 40-result cap is unchanged, and its message already said "Showing the first 40 of N matches".
- verified: `node --check`; the built file was searched directly in Node — "pharmacokinetics" appears on 8 slides across the block, which matches the engineering lane's measurement exactly, and all 70 lectures are covered.

### Round 7 — written answers copied from their twins
- 4 answers copied (the audit's Appendix A lists 63 written rows with a twin; 59 already carried an answer after the incoming repair, so only 4 were empty). Each copied answer keeps the target's own source labels and gains one details line naming the twin it came from.
- verified: re-reading Appendix A against the data shows **0** written rows with a twin still unanswered; `validate_data.py` reports no errors.

### 2.11 chunk-ZRZFNJJI.js — storage that fails mid-session
- before: every `localStorage` write is wrapped in a bare `catch`, so a session that starts with working storage and then fills the quota kept running from memory while the status bar went on saying "Saved here". The student closed the tab and lost the evening with no sign anything had gone wrong. The "Keep your progress" note that exists covers storage that is unavailable at load, not this.
- after: `Storage.prototype.setItem` is wrapped once at module load. A failed write sets `window.__erd313StorageFailed` and dispatches `erd313-storage-failed`, then rethrows as before, so no control flow changes. The status line returns a plain Arabic sentence instead of "Saved here" whenever that flag is set, and that sentence names the way out: open the site in a normal tab, sign in, or save a copy from «تقدّمي» before closing.
- verified: `node --check`; the status function was extracted and called with the flag off (returns the normal synced text) and on (returns the Arabic warning, no "Saved here"), in Node.
- **not done**: making the existing "Keep your progress" note appear at the moment of failure rather than only at load. The bar carries the instruction instead, which needs no new component.
| 26 | Storage that fails mid-session | any lecture, signed out | open the console and fill the quota (`for(let i=0;i<200;i++)localStorage.setItem('x'+i,'y'.repeat(500000))`), then make one note | the bar stops saying "Saved here" and shows the Arabic warning naming the backup route |
| 27 | One rejected change no longer blocks the rest | a signed-in account, two devices | on device A save a note longer than 4,000 characters by pasting past the cap, then tick a lecture; on device B refresh | the tick is there on B; the long note is held back; the bar offers "امسح 1 تعديل مش بيتحفظ"; tapping it clears the offer and the tick stays |

### Passes 9, 10, 14, 16 and 19 (second rotation batch)
| Pass | Area | Found | Changed | Verified |
|------|------|-------|---------|----------|
| 9 | Duplicates and their labels | 313 duplicate clusters over 660 items; every one carries a label — `dupOf` inside a lecture, `appearedIn` across lectures | none needed | script, re-runnable |
| 10 | Provenance labels | 205 of the 208 answers the site wrote itself never said so | round 8 added one line to each: the source gives no usable key, this answer is the site's own, checked against the handout | script now clean |
| 14 | Displayed numbers against the files | my first version of the check was wrong, not the data: the index counts what a student can meet, so it excludes 21 incomplete items and 4 lecture-notice cards | the check, not the data | script clean: 4554 / 4206 |
| 16 | Service worker and versioning | clean: page asks for v334, the worker caches v334, the data rule is stale-while-revalidate | sw.js earlier tonight | script |
| 19 | Accounts, secrets, privacy page | clean: no service-role key, the only JWT is the public anon key, no Google sign-in left on the privacy page | privacy page earlier tonight | script |

Pass 11 and 12 (Arabic explanations) and pass 13 (recordings against their text) belong to the Arabic-and-audio lane by the boundary set at 01:12, so they are not mine to run.

### Round 9 — embryology and androgens (last lane)
6 changes: P48:291's second true distractor replaced with "Increased bone resorption" (key kept at 2, matching P48:3497); E39:2761 and E39:3638 now say "upper two-thirds" as the handout does (keys unchanged); E39:2756 lost its "Next lec" prefix; E39:781's keyed option now says primary oocytes rather than oogonia, the wording the lane asked for on an item that is on the student's keep-list; E38:4339 lost its PDF tail. E39:4343 and E39:4344 were checked and left as they are — their tails are part of the sub-questions, not junk.
Not done from that lane: E38:993's "needs oestrogen" wording (the lane's proposed sentence was not in my copy), E38:2747 and P48:2828 (both have clean twins at E38:3635 and P48:3945 and need a quarantine decision), and the placement moves.

### Rotation status at 01:18
Thirteen passes implemented and green: 1-10, 14, 16, 19. Passes 11-13 belong to the Arabic-and-audio lane; 15, 17, 18 and 20 need a browser or are owned elsewhere. `python3 scripts/night_pass.py` re-runs every one of them.

### Sync block, finished as far as it goes without a browser
- **Note cap**: the notes textarea now carries `maxLength: 4000` and says so in its placeholder and its accessible name. 4,000 characters is at most 16,000 UTF-8 bytes (4 bytes per character worst case), under the server's 16,372, so no note can be rejected whatever script he writes it in.
- **Discard control**: the status bar shows "امسح N تعديل مش بيتحفظ" whenever the engine holds quarantined events, and it calls `discardQuarantined()`. Without it he could see that something was stuck but not clear it.
- **Still not done**: the ink payload cap. Slide drawings are capped by stroke count, not by bytes, so a heavily annotated slide can still exceed the limit — but it is now quarantined rather than blocking the account, and he can discard it.
- Checklist lines 26 and 27 cover the storage warning and the quarantine; add 28 for the note cap: type more than 4,000 characters into My notes and the field must stop accepting at 4,000 and say so.

### Pass 15 (speed) — measured, one decision for him
Measured on disk rather than in a browser, so these are payload facts, not timings:
- The precache is 36 entries and 1,925 KB raw. `data/slimtext.csv` alone is **1,002 KB raw / 241 KB gzipped**, and `Lecture-7Q2XKD4M.js` is 273 KB, `main.js` 193 KB, `main.css` 65 KB.
- The boot bundle is 11 files, 297 KB raw.
- `data/index.csv` is 20 KB (2 KB gzipped), `coverage.json` 50 KB (10 KB gzipped), the new `slides.csv` 585 KB (187 KB gzipped) and fetched only on the first search.
- I removed slimtext from the precache, then put it back. It is what Stats, Search, Week and Certificates read, so precaching it is what makes those pages work offline on a phone that has never opened them. Cutting 1 MB off every install at the cost of four pages offline is his call, not mine. Recorded as a decision.

### Pass 17 (storage, progress, sync) — measured, not changed
The localStorage keys the app uses, read out of the bundle: `erd313.auth`, `erd313.auth.keep`, `erd313.bar.dismissed`, `erd313.bar.seen`, `erd313.beforemerge.<uid>`, `erd313.cache.<uid>`, `erd313.conflicts.<uid>`, `erd313.cursor.<uid>`, `erd313.device`, `erd313.meta.<uid>`, `erd313.oauth.keep`, `erd313.outbox.<uid>`, `erd313.pkce`, `erd313.quarantine.<uid>`, `erd313.srs.<uid>`, `erd313.srs.guest`, `erd313.stale.<uid>`, `erd313.synced.<uid>`, `erd313.v`.
- The question-level spaced review is `erd313.srs.<uid>`: its own key, outside the progress state, so it is not in `erd313.cache`, not in the backup file and not in the sync. That matches the feature lane's finding and explains why the lecture-level review travels and the question-level one does not.
- **Not fixed tonight**, and the reason matters: the sync carries `kind`/`key`/`value` events into a server table that validates them, so a new kind is a server-side change, not a client one. Moving `srs` into the progress state would carry it in the backup and in the sync only if the server accepts the new kind — that has to be established against the live project first, and I am not going to guess at it.
- The mid-session storage failure is fixed (2.11); the load-time case already had its own note.

### Arabic and audio lane, landed
- The 25 re-recorded sections were installed with `finish_audio.py --apply`, not re-encoded: 674 sections, 674 recordings, 0 missing, 0 orphans, 0 declared-versus-file mismatches, total 483.0 MB — the numbers the lane predicted, including the 2.9% growth from 32 to 64 kbps.
- The explain-text and explain-tab patches applied cleanly and the build moved to v335 so the changed bundle cannot be served from an old cache.
- 98 `ar` corrections across 53 lectures applied with `apply_ar_fixes.py`, which refuses rather than overwrites when a string has moved; all 98 matched, so none of my earlier edits had collided.
- Four sections (B50-s03, B50-s08, R44-s03, R54-s01) have their new text and their new audio objects but not yet their recordings; those four mp3s are still coming. Nothing is broken meanwhile — their old recordings still play — but their declared duration is the new file's.
- Recorded for him: 103 files stay at 32 kbps deliberately. Re-encoding them would be another lossy generation that cannot restore what the first encode lost; everything recorded from now on is 64 kbps.

### 2.12 main.css — touch targets, study-plan type, the dark-mode flash
- before: eleven controls the phone lane measured sat between 30 and 43 px tall; the study-plan table was 11–13 px; and `html`/`body` kept the light background in dark mode, so a dark-mode load flashed white and overscroll showed white.
- after: every interactive rule in main.css that sizes itself between 30 and 43 px is now `min-height:44px` (`.ex-modes button`, `.file-button`, `.navbtn`, `.back`, `.chip`, `.tick`, `.zoombtn`, `.speedrow .chip`, `.studytimer-btns .navbtn`, `.updatebar button`); `.plan-table`, `.plan-table th` and `.plan-block` are 14 px; `html`/`body` carry `background:#100d0a` and `color-scheme:dark` when the theme is dark.
- verified: braces balanced, and the selector lists were generated by parsing the file. **Not verified in a browser** — checklist lines 20 and 19.
- partial, and worth saying: the study-plan override covers the table and its headers, not every cell; and only the rules that declare a height in that range were caught, so any control sized by padding alone is unchanged. The lane's measurements are the only way to confirm all eleven.

### Passes 11 and 13 (third rotation batch)
| Pass | Area | Found | Changed | Verified |
|------|------|-------|---------|----------|
| 11 | Arabic line hygiene | 1,303 Arabic lines, none with mojibake, none without Arabic, none with a double space. The only digit differences left are a percentage and a numbered enzyme name, which are notation | none | script; the check was refined twice to stop flagging medical notation |
| 12 | Arabic agrees with its key | not automatable, and the lane that rewrote 98 lines reviewed them by hand | none | owned by review, not by a script |
| 13 | Recordings against their sections | clean: 674 sections, 674 recordings, every declared byte count matches its file | the four late recordings installed | script |

### Pass 20 (features in use) — what could be checked without a browser
- **Exam schedule and countdown**: the bundle carries `Africa/Cairo` and four dates — mid `2027-02-23`, final `2027-03-01`, sheet and departmental practical `2027-03-03`, departmental practical `2027-03-04`. Each falls on the weekday he stated (Tuesday, Monday, Wednesday, Thursday) when computed, and from 29 December 2026 they are 56, 62, 64 and 65 days away. The arithmetic the app shows is whole days from today to the exam day, which is what these numbers are.
- **Exam scoring**: the result screen scores `${right} of ${scored}` and explicitly excludes two classes from the score — open questions the student marks himself, and past-year questions whose answer is the site's own. It says so on the screen. That is a design decision, not a defect, and it is the right one given his rule that the site's own answers are never presented as the faculty's key; recorded here so nobody "fixes" it later.
- **Not checked**: everything that needs a tap. The checklist covers those.

### Pass 21 (regression) — every claim re-verified in one run
`python3 scripts/night_regress.py` re-checks, against the current tree, every claim this ledger makes: the sixteen decided keys; that quarantined items are out of the pools and carry no key; that the True/False items have two options and a key; that no gradable item has a key outside its options; that every own answer says the site wrote it; that the paper filter tests papers as well as src and keeps one card per question; that the option-order guard is in both chunks and the inline permutation is gone; that the header reads the counts block and the index matches the files; that data is stale-while-revalidate and the page and worker agree on the build; that the storage guard, the quarantine, the 401/403/429 exception and the 4,000-character note cap are all in place; and that slides.csv holds 599 slides.
Result: **40 checks, 0 failed.** One check failed on the first run and it was the check that was wrong, not the data — L11:2563 had been moved to L21, so the id it looked for no longer existed.

### Round 11 — ordering: the site's own written questions last
His rule is that the important questions come first and the site's own written ones last, and the lecture page renders the file order, so the file order is what he meets.
- 251 written questions that carry no source label (they render as "From the practice set", and 249 of them sat in the first half of their lecture, ahead of the past papers) now sit at the end of their lecture. Meta cards stay first and everything else keeps its relative order.
- **A mistake I caught and reverted**: my first attempt moved every item with no source label, which is 1,305 items — the lecture's own multiple-choice bank included. That would have buried the main bank behind the past papers. The check that caught it was the count itself: 1,301 moved when the lane had said 257. Reverted with `git checkout -- data/`, narrowed to written items only, 251 moved.
- verified: `validate_data.py` no errors, the regression run 0 failed, all 15 scripted passes green, and each file's item list is a permutation of itself (asserted in the script).

### Round 12 — one bullet per point in a written answer
26 answers were delivered as a single blob with three or more numbered points inside one item, so the self-marking checklist could only be ticked for the whole answer. Each is now one item per point, with every character kept and the numbering left in place so the student can still see the structure. 0 answers remain in that shape. `validate_data.py` clean, regression 0 failed.

### The three numbers, made to agree
Before: the home headline counted every item (4,554), the lecture pages counted their own file rows (4,558 across the bank), and the index counted neither — 4,532 by the old sum. Twenty-two lectures disagreed with their own file.
After:
- A held-out item now leaves the lecture list as well as the totals, so a student cannot meet a question that cannot be marked. The lecture page and the home page count the same thing.
- The headline reads "4513 questions (4204 unique · 41 held out)". 4,513 is exactly the sum of the seventy per-lecture counts.
- The arithmetic, written out: the files hold 4,558 rows; 4 of those are lecture-notice cards, which are not questions, leaving 4,554; of those 41 are held out (21 source-incomplete, 20 merged prompts), leaving 4,513 practisable. `data/index.csv` carries `entries 4554`, `incomplete 41`, `gradable 4513`, and its per-lecture counts sum to 4,513.
- Proof for two lectures: L15 holds 85 rows, holds out 2631 and 2634, and its index entry says 83. R61 holds 70 rows, holds out 2915, and its index entry says 69.
- verified: the header was executed in Node against the real index and its 4,513 compared to the sum of the per-lecture counts — equal. `validate_data.py` clean, regression 0 failed.

### Pass 22 (re-verification, 04:00)
Every scripted pass and the whole regression suite re-run against the tree as it stands after rounds 11 and 12 and the count change: 15 passes green, 40 regression checks 0 failed, `validate_data.py` no errors. Nothing regressed and nothing new was found, which is the expected result of a pass that exists to catch exactly that.
- **Exam pools**: the quick exam filters `!own && !incomplete` before it picks, and the exam pool builder in `Exam-5RTBWP9Z.js` carries two more `incomplete` guards (`!q.incomplete && q.c>=0` when building a queue, and `incomplete ? false : ...` in the predicate). So a held-out item cannot reach a quick exam, a custom exam or the lecture list, and it is out of every set and every total. The only place it still exists is the file.

### Pass 23 — self-review of my own diff
I compared every lecture file against `origin/main` field by field. What the diff contains, by field: `ar` 207, `details` 340, `items` 140, `c` 53, `o` 48, `t` 30, `incomplete` 31, `prompt` 22, `appearedIn` 19, `dupOf` 9, `incompleteKey` 10, `correction` 5, `papers` 1. Eleven ids were added and eleven removed — the moves (L11:2563 → L21, R59:2909 → M59, nine P69 → P70) — and no lecture-notice card moved out of first place.
- 41 items have more than three fields changed. I checked each class: the True/False items (`o`, `c`, `t`, `details`), the incoming option-split repairs (`o`, `c`, `prompt`, `t`, `details`), and my quarantines (`c`, `incompleteKey`, `details`, `incomplete`). Every one is the shape the change intended.
- **One real error, found and fixed**: I had quarantined R61:2915 as a "merged duplicate". It is not merged — it is one clean question ("Which of the following is the most common histologic type of cervical cancer?") with four options and a correct key, duplicated at R59:2522. Hiding it was wrong. It now keeps its key, carries `dupOf: ["2522"]` so the student sees the repeat label, and stays answerable.
- I re-read all 20 of the newly quarantined items one by one: every one either carries two or more "Enumerate / Mention / Complete / List" tasks, or carries page furniture from the paper glued into the stem, or is a case stem with several parts. None of them is a single clean question. R61:2915 was the only exception in the whole set.
- Nothing else in the diff looks unintended. The 22 prompt edits are the ones logged in rounds 1 to 11 plus the incoming repairs.

### Round 13 — repeat references, own-last, and leftover numbering
- **Repeat references**: every `dupOf` was a bare number. Where the twin lives in another lecture the student was shown a reference to a question that is not in the lecture he is reading. All 229 references are now qualified with the lecture the twin is actually in (44 of them pointed at another file), and none had to be dropped as unresolvable. `scripts/provenance.py` writes the qualified form too, so it cannot re-add a bare one. The checks in `night_pass.py` and `night_regress.py` were updated to resolve a qualified reference — they had been comparing against bare numbers.
- **The site's own last**: 208 `own:true` questions across 65 lectures each had a non-own question after them, because nothing sorts the list and the file order is what the student meets. All 208 now sit at the end of their lecture, after the past papers.
- **Leftover numbering**: 48 prompts that began "2. ", "1) ", "3. " and so on now begin with the question itself, and L28:3038 lost the "auction!" that a scan had glued to the front of it. The 104 short stems that read like "Oxytocin:" are not junk — they are complete-the-statement questions with options — and were left alone.

## 12. Browser check on build 335 (headless Chrome, local server, nothing published)

Ran against `python3 -m http.server` serving the working copy. 11 checklist lines executed.

**Passed (10):** headline counts (4514 questions / 4203 unique / 40 held out); exam block inside shell is RTL with paragraphs not forced left; `.ex-turn` inherits RTL; `.ex-keys` stays LTR; all tap targets >= 44px; dark-mode body background; theme-color declared for both schemes; privacy page wording (no Google section, has "Exactly what is stored", no absolute "Nothing records" claim); service worker registers; papers index lists "Mid 2021" with 87.

**Corrected: the paper page works.** My first report on this line was wrong. With the URL form the app itself generates, `#%2Fpaper%2Fmid-2021`, a fresh load renders "81 questions from Mid 2021" on the unmodified build. The earlier "0 questions" came from typing the display title into the URL ("Mid 2021") where the route expects the slug it links with, so the lookup found nothing. No code change made; nothing was wrong to fix.

**Click checks (driven in the served build, real button clicks):**
- L07:1014 "True or false: a pituitary adenoma is usually a benign tumour." Key: True. Clicking True gives that option `opt is-right` and dims the other; clicking False gives it `opt is-wrong` and the panel reads "Not quite". A correct answer marks correct, a wrong one marks wrong.
- For this item the app renders A False, B True, the reverse of the stored order [True, False]. Grading follows the option content, so the right answer still gets the mark; only the displayed order differs. Left as is.
- L04:1216 "Which gland can be classified as an endocrine and an exocrine gland" Key: index 0, Pancreas. Options render in stored order: A Pancreas, B Both b and d, C Pituitary, D Thyroid, E Parathyroid. Clicking A Pancreas gives `opt is-right` and dims the rest. The right letter gets the mark with the stored order intact.

## 13. Offline audio: the keep-recording control, and hash-keyed invalidation (fixed in build 336)

**What was wrong before.** The player asked for a recording as `data/explain/audio/<file>?h=<key>` where the key was the file's byte size (`ke()` read `audio.bytes`, then `durationSeconds`, then the build number). A re-record of the same byte size kept the same URL, and the audio cache is not scoped to the build, so a device that had kept the recording would play the old take under the new text. This section used to record that as a known limitation; it is closed now.

**The control.** The lecture walkthrough has a button "احفظ التسجيل للاستماع من غير نت" under the progress bar. It posts `DOWNLOAD_AUDIO` to the service worker; the worker stores the recording in `erd313-audio` and replies `AUDIO_STORED` or `AUDIO_REFUSED` with an outcome, and refuses for lack of room before deleting anything already kept. The page shows "التسجيل محفوظ على الجهاز، هيشتغل من غير نت." on success, and Arabic lines for no room, did-not-arrive and no-service-worker. The recording plays from the network and is stored only when asked.

**One bug in the handed patch, fixed here.** Its JSX insertion assumed the progress bar's `children` was already an array; the shipped call is `(0,x.jsx)(...)` with a single child, so the patch produced `children:<span>,W&&(...)` inside the object literal and the chunk failed to parse - the explain tab showed its "try again" state instead of the walkthrough. Fixed by making it `(0,x.jsxs)(...)` with `children:[<span>, W&&(...)]`. Verified with `node --check` and then in the browser.

**The invalidation, closed in three parts.**
1. `ke()` now reads the sha first: `let s=String(n.sha||"").trim(); if(s)return s;` before the byte-size line.
2. `audio.sha` is stamped into every lecture JSON: the first 12 hex of the mp3's sha256, 674 pointers across 70 files, by `scripts/stamp_audio_sha.py` (`--check` reports staleness and exits 1).
3. `scripts/validate_data.py` refuses a pointer whose sha does not match the file on disk, so an un-re-stamped re-record cannot ship. Tested by corrupting one sha: the gate errors, and it clears when restored.

**Evidence from the browser (local serve, build 336, nothing published).**
- Button: appears in the walkthrough, click stores the recording, the button is replaced by the kept line. Stored key `.../data/explain/audio/L07-s01.mp3?h=361422ff0f63`.
- Offline reopen with the server stopped, same profile: the page renders from cache, the stored recording returns 200 with 502509 bytes, and a Range request returns 206 with the 100 bytes asked for, i.e. `ranged()` is serving the stored copy.
- Changed sha: after changing `L07-s01`'s sha, the first load still used the cached explain JSON (stale-while-revalidate) and hit the old entry; the next load asked for `?h=ffffffffffff`, which missed the cache while the old entry stayed behind. A re-record is therefore a new URL, and the old copy can never be served under the new text.

## 14. Repeats: what R2's cluster file actually contains, and what the 129 labels are

A number reached this project as "311 unmarked repeats", attributed to the independent reviewer R2. It is not reproducible from R2's own file (`r1-duplicate-clusters-480d0314.csv`, 499 clusters, 1156 rows). What the file holds, by row and by cluster: `UNMARKED` 461 rows in 193 clusters; `partly marked` 106 in 29; `fully marked` 244 in 117; `paper-only (rule: leave as is)` 345 in 160. Candidate readings, none equal to 311: unmarked rows 461, unmarked clusters 193, non-canonical rows inside those clusters 268, rows in the size-2 unmarked clusters 298.

R2 clusters near-duplicates, not identical text. Of its 193 unmarked clusters only 11 hold questions whose prompts are the same after the bank's normalisation; the other 182 group paraphrases, and the answer key differs in 56 of those. So "unmarked repeat" in that file mostly means "question reworded elsewhere", not "the same question twice".

What was labelled in build 337 is the other thing: 129 questions that are textual repeats by the bank's own rule (`datamodel.groups()`: identical prompt after normalisation), each given `dupOf` pointing at the oldest occurrence in its group, in the qualified `LECTURE:number` form. 222 already carried a label; the app now shows مكرر on 353 questions. 19 of R2's 461 unmarked rows fall inside that set; the rest do not, by construction.

Decision on 2026-12-29: R2's paraphrase set is left alone. Marking a different question on the same point as مكرر would state something false on the card. If that set is ever wanted, it needs its own label (سؤال مشابه with the other question's reference), not مكرر, and that is the user's call.

## Queue as of build 606 (parent's order, 2026-12-30)

1. Account path, FIRST: sign-out must not clear the phone's progress, and sign-in must merge the
   local answers with the account's instead of replacing them (keep the more advanced answer per
   question). Two-device test, then confirm on the live site that an answer made signed out
   survives a sign-in. Code pointers: main.js signOutLocal (calls applyRemote(Zt()) with the empty
   state after saving the per-user copy), beforeMerge hook (keyed by user id, so a signed-out
   snapshot is not the one it reads). Password reset: warning only, needs SMTP; the warning is now
   on both the create and the sign-in screens. Sentences on both screens were rewritten in build 605
   to say what the site actually does, because the behaviour is not fixed yet. Do not read them as
   the intended design.
2. L02 page strip in a browser, counting pages as a student sees them. The map already has 43 and
   every declared asset resolves; this is confirmation, not repair.
3. The ten attached patches, text-only first: r4x-r5x, oldlines-L17-L31, group1, review-erd313,
   arabic-lines, lane3-R54-Z65-Z66; then the key group: keys-A01-B46-B50-E38-E39-I01-L01-L08,
   keys-p48-p70-r34-r47, L05-L16, explanations-M56-P05, a01-b46-b50-e38-e39-i01-l01-l04.
   Already applied: keys-L10-L29 (L10 821), keys-L30-P07 (P01 2553).
   Before pushing oldlines-L17-L31, spot-check three of its wrong-line rows against the deck images,
   starting with L17 920 and the psammoma sentence.
4. Offline badge on the lecture and question screens (the account screen has one already).
5. Open decision lists owed to the parent: letter-reference options sweep, shared-stem key list
   (P06 4207 / P07 1818 / P06 3943; L20 1796 / 4560; L01 2377 / 3078), placement list,
   needs-source-paper list, deck-level slips list, and the 335 questions whose only detail line is
   bookkeeping (those need teaching written, not a rewrite).
6. The 666 page-citation lines and 886 bookkeeping detail lines: apply as one mechanical class,
   normalising to the deck's own page and dropping the booklet number, per the parent's decision.

### Patches received, not yet applied (eleven)
- patch-keys-p48-p70-r34-r47-07cd5007.json (14)
- patch-keys-L10-L29-d63589af.json — APPLIED (build 603, L10 821)
- patch-keys-rr-zz-b1ee03bb.json (10)
- patch-keys-L30-P07-47494d2b.json — APPLIED (build 603, P01 2553)
- patch-oldlines-L17-L31-f56854d5.json (84)
- patch-review-erd313-bd833f8c.json (73)
- patch-keys-A01-B46-B50-E38-E39-I01-L01-L08-3d92a554.json (7)
- patch-L05-L16-erd313-8e8dacd8.json (145, touches c and o: key group, apply last)
- patch-erd313-group1-13567cac.json (190)
- patch-explanations-M56-P05-fda6f1a9.json (124, key change + M58 2892 rebuilt options)
- patch-erd313-a01-b46-b50-e38-e39-i01-l01-l04-ec8a1b84.json (167, two key changes)
- patch-lane3-R54-Z65-Z66-719ef54d.json (88)
- patch-erd313-R55-R68-7e38131c.json (93)

### Open items handed over with patches (not to be touched until the parent decides)
- needs-source-paper: E39 4343, 4344 (each three questions pasted into one prompt); M59 2517, M59 2900,
  M60 2988, P01 2587, P02 3029, P03 3075, P05 2701, P05 2706.
- needs-a-key / placement: R55 2502 (key Aldosterone to match 3338), R55 2871, 2869, 2870 (R54 material),
  R55 2869/2870 move to R54; R67 material filed in R68 (four items, "not discussed in this lecture's handout").
- placement list also: L06 902, L06 2575/2576/2577/3033, L07 MEN-2A case, L20 1796/4560, L22 2465,
  L28 2708, L29 1356/2455, L30 2458, P69 4547, R37 2472, R40 2478/4348, R51 2847, R47 2819, L01 1951/2564/2565,
  L03 1969, E39 2474/2475/3637.
- key contradictions to settle: P06 4207 vs P07 1818 (paper first, else the lecture decides), P06 3943,
  L20 1796 vs 4560, L10 1417 vs 821 (closed by build 603), L01 2377 vs 3078, L25 3843 (wrong key, auditor first).
- deck-level slips: epididymis 6 m (R34 p3) vs 5 m (R36 p2); uterine tube 10 cm (R37 p4) vs 12 cm (R40 p10);
  NPH and glargine durations disagree between P06 p6 table and p7 chart.

### Patches: ALL APPLIED AND VERIFIED LIVE (builds 609-616)
Twelve patch files, 1,434 items. Each pushed separately; one question per patch read back from the
served CSV and matched. Two apply notes:
- Six review-patch items (2882, 2884, 2890, 2891, 3969, 3978) and four explanations-patch items
  (2875, 2507, 2508, 2509, 2512) had moved lectures in build 601; applied through
  scripts/apply_patch_fallback.py at their new home instead of being skipped.
- L10 821's row in L05-L16 agreed with the deck and with build 603; nothing overwritten.
Post-apply integrity: 4,574 questions, every key an index inside its own option list, 0 problems.

### Still open (unchanged by the patch pass)
- Sign-in merge rule + the A-then-B lent-phone test. Build 607 keeps progress on sign-out.
- L02 page strip in a browser.
- Offline badge; lecture-list print route.
- The decision lists: placement, needs-source-paper, needs-a-key, key contradictions
  (P06 4207 / P07 1818 / P06 3943, L20 1796 / 4560, L01 2377 / 3078, L25 3843), deck-level slips,
  and the 335 questions whose only detail line is bookkeeping.
- 666 page-citation lines and 886 bookkeeping detail lines: mechanical class approved, not applied.

### Merge status at build 617 (live)
- 607: signing out no longer resets the phone's progress. CONFIRMED ON SCREEN (still "1 answer" after Sign out).
- LEAK CONFIRMED ON SCREEN: a brand-new account B on the same browser received the phone's answer
  (question 1196, answered 18:47 before any account existed there). The leak predates 607; 607 widened it.
- Root cause: after sign-out the remembered previous-user id is null, so sign-in takes the
  "import the phone's progress" branch instead of the different-user branch.
- Fix written, NOT shipped: audit/merge-owner-marker.diff. Writes erd313.lastOwner at sign-out and uses it
  on sign-in: same account or a phone that never held an account -> merge; different account, or a missing
  record with other accounts' caches present -> do not merge, keep the copy aside, show the new account its
  own state. Needs the two-device test before shipping.
- Text is already truthful on the live site (617): the account page says the phone's progress goes into
  whichever account signs in next, with a "Save a backup first" button, and says signing out keeps it.

### Merge leak: CLOSED in build 618, verified on screen
Two accounts on one phone, live site:
- Ambiguous phone (cache present, no owner record): new account A got 0 answers, phone's answer kept aside.
- Same account returning after sign-out: merged, A showed 1 answer.
- Different account B on the same phone with the answer still there: 0 answers. The leak is closed.
- Both test accounts deleted; browser signed out; lease released.
Open decision for the parent: every existing phone has a cache but no owner record, so the first sign-in
after deploy may skip the merge once (shows the account's own stored copy, deletes nothing). Alternative:
treat a missing record as "same account" for a week. Not changed without a decision.
Text: build 617's account-page sentence now understates 618 and needs one more edit when the parent says
which wording.

### Audio: fifteen takes placed (build 620, live)
B50 s7, I01 s9, L02 s2, L02 s6, L03 s4, L03 s5, L04 s7, L10 s3, L12 s5, L15 s1, L30 s1, P48 s6, P48 s7,
R41 s9, R48 s12. Closure rule passed on all fifteen to 0.00 s (tsv turn sum vs mp3, last turn end vs mp3).
Each take's turn count and page sequence matched its section before placing.
Ledger: 662 in sync, 11 stale = the unrecorded ones. Do NOT run rebuild_voice_ledger.py before
check_audio_text_sync.py: rebuilding first recomputes every textSha from current text and erases the
stale flags. Restore the ledger from git and update only the placed sections.
Numbering: the site's section labels are 1-based (file <LEC>-sNN.mp3, enumerate(sections,1)); the queue and
my lists are 0-based. They name the same sections.
Still to record: M59 s5, M59 s6, P06 s4, R35 s5, R36 s4, R40 s8, R40 s11, R51 s9, R52 s3, R63 s4, Z65 s2.
L02 page strip: the lecture page reads "43 slides" on screen; strip built from the 43-entry map.

### Passes 4 and 5 (build 621)
Pass 4 part one APPLIED and LIVE: 126 lines "Handout: Lecture NN (Subject), handout p.N, slide N" -> "Slide N".
Verified on the served file (B46 3211 reads "Slide 5").
Pass 4 part two REFUSED with evidence: the remaining 296 citation lines cannot be fixed by rule. A dry run of the
rewriter produced broken prose ("Lecture 3),, and the male", "reproductive questions,."), so none of it was applied.
These belong to the writers.
Pass 5 REFUSED as fixes: every class needs content that is not in the data (figure, missing words, source paper,
option list, key). It stands as a findings list: 80 questions in 35 lectures.
NEW PATTERN found after the writing list was sent: 287 lines "From: GD · GDnn …" across 43 lectures are provenance
in the same class and are NOT in writing-list.json. An updated list is owed if the writers can take an addendum.

### Builds 622-623 (validators run after 621)
622: seven dupOf pointers renamed to the lecture each question now lives in (M56/M57 move side effect).
623: ten dupOf/simOf lists deduped (seven were the same target twice after the rename). 724 pointers, 0 missing.
Live and verified (M56 2883 dupOf = ["M56:2507"]).
OPEN CONFLICT for the parent: the validator's "incomplete item must not carry a key" rule now flags 12 items
whose keys the parent's own patches added (E39 3637, L02 2383, L07 2571, L12 2607, L15 2633, L16 3806,
M58 2892, R36 3670, R51 2847, R55 2502, R63 2927, R63 3893). Either relax the rule or clear the keys. Not chosen.
Note: 16 slide files on disk are unreferenced by the build; 0 dangling references.

### Validator rule change (no site build)
An incomplete item MAY carry a key (parent's decision). The old "incomplete item still carries a key" error is gone.
Replacement checks: the app's pool builder still excludes incomplete (grep for "!o.incomplete" in main.js) and every
held item carries a written reason. Full run: no errors.
8 warnings: held items with no reason line - L03 2573, L07 2571, L28 2708, L29 1356, P01 2587, P48 2828, R63 2927,
R63 3893. These belong on the writers' list (one sentence each).
Unused slide files (16) stay on disk and out of the build, by the parent's decision.

### Builds 692-693: loading, speed, small defects (wave 4, held for one push)
Stack held, nothing pushed: 854614b (live, v669) -> e56ad6e (held-question panel) -> ed6822b (stylesheet
split) -> b8ff1b2 (critical block from a script).

What the split does and does not buy. It does NOT buy a faster first paint. It buys the styled failure frame
when main.css cannot load, and on the real site it keeps the 929 kB worker install off the first screen.
It costs about 33 ms of first paint and 2.2 kB. That trade was made deliberately, with the true number written
down rather than a flattering one: a page that degrades properly on a bad connection is worth 33 ms.
Cause, measured: Chrome's first paint waits for any stylesheet the document is holding, so taking main.css out
of the head does not move the paint. Inserting it a frame later (rAF + setTimeout) changed nothing measurable,
so that was reverted and the simple insertion kept.

Cold load, old tree (854614b) against new (b8ff1b2), interleaved so drift hits both, same Chrome 159,
412x900 dpr2, gzip on, cache disabled, slow3g (400 kbps, 400 ms latency, CPU 4x), local server, two rounds:
  round 2: old fcp 4567 / list 5312 / 155,184 B    new fcp 4597 / list 5259 / 157,350 B
  round 3: old fcp 4564 / list 5304 / 155,184 B    new fcp 4600 / list 5375 / 157,350 B
This harness cannot show the precache saving: the old tree never fetched the precache inside the measured
window either (155,184 B at list time and after 1.2 s idle in both rounds), so the 929 kB install saving is
real only on the deployed site and is not part of these numbers. What these numbers show is the cost.

Skeleton as the route's own first frame: proven with the route chunk held 6 s by a local server, opening
#/l/L01 cold. Skeleton on screen at 457 ms, 412x291, "Opening this lecture..." with 7 lines and 4 option rows;
content at 6340 ms. Under plain throttling with no held chunk (cold cache, 400 kbps) it does not appear: shell
at 5236 ms, route content at 5618 ms, because the route chunk is preloaded alongside main.js and was already
resolved. That is fine for the user, but the item is proven only with the chunk held.
CORRECTION worth remembering: the earlier finding "the skeleton never renders" was a bad test, not a defect.
The test navigated to #/l/R41, which is not a route. The lecture route is #/l/L01.

The inline critical block now comes from scripts/patch_693_critical.py, one ordered string, skeleton rules
included, dark palette last. It had been hand-edited twice without reaching a build; that is the rule now.
## Slide deep links are zero-based (recorded 31 Dec 2026)

`/#/l/<LECTURE>?tab=slides&s=N` - N is a zero-based index, not the printed slide number: s=0 is slide 1 and
s=9 is slide 10, and the page then prints "Slide N+1 of 10". A citation link built on the printed number lands
one slide late. The question deep link is different: `?q=<id>` takes the question id, not a position, and lands
correctly for anything in the lecture's practice set; a question held out of practice falls back to question 1
and shows a notice naming it.

## R42's ten slides rebuilt from the handout the owner sent (31 Dec 2026)

The replacement file is the 34-page Lecture 42 deck (landscape). The site keeps ten slides; each one is a
contiguous run of handout pages, stacked into one image at 902 px wide so every page stays as legible as the
old pages did. The images are therefore taller than the old 902x1274 pages (1362 to 4106 px).
Mapping: slide 1 <- pages 1-2, 2 <- 3-7, 3 <- 8-10, 4 <- 11-13, 5 <- 14-19, 6 <- 19-20, 7 <- 22-25,
8 <- 26-28, 9 <- 29-30 and 33 (references), 10 <- 31-32.
Slide 7's slideText now carries the sentence the old page cut at: "...transferred into colostrum, from which
passive acquired immunity is conferred on the breast-fed newborn" (handout page 25). The ten old image files
were deleted and the asset map in the four chunks updated; no citation moved, and the ten explain sections with
their audio still map to slides 1-10.
