# Defect 1 — references, page numbers and citation lists read aloud

Site-wide fix list for the seventy lectures in `data/explain/` at commit `4732fcd`.

## How to apply

- `anchor` is a JSON path inside `data/explain/<ID>.json`: `sections[i].turns[j]`, both zero-based.

- `action: delete` means remove that turn object from the `turns` array. Paths are the indices in the file as committed, so apply a lecture top to bottom and delete by path, not by re-counting after each removal.

- `action: replace` means set `turns[j].text` to the `keep` string. `keep` is what remains of the turn once the reference clause is gone.

- `exact` is the turn text byte-for-byte as committed, so a miss is a detection error and should be reported rather than guessed.

- Where a student question and its answer are both only about the references, both are listed and both go. Removing any turn changes the length of that section's audio, so the sections listed here need re-recording.

- No lecture outside this list carries the defect; lectures with no entry read no reference material aloud.


## Count per lecture

| lecture | title | turns | delete | replace |
|---|---|---|---|---|
| A01 | Adrenal pathology: hyper- and hypofunction | 1 | 1 | 0 |
| B46 | Biochemistry of male reproduction | 8 | 5 | 3 |
| B50 | Biochemistry of female reproduction | 3 | 3 | 0 |
| E38 | Embryology of the male reproductive system | 2 | 2 | 0 |
| E39 | Embryology of the female reproductive system | 1 | 1 | 0 |
| I01 | Immunology of endocrine disorders | 2 | 2 | 0 |
| L01 | The endocrine glands: an overview | 2 | 2 | 0 |
| L13 | Calcium metabolism | 1 | 0 | 1 |
| L17 | Thyroid carcinoma and parathyroid disease | 3 | 3 | 0 |
| L30 | Biochemistry of the endocrine pancreas | 1 | 1 | 0 |
| P01 | Hypothalamic and pituitary hormones | 3 | 3 | 0 |
| P48 | Androgens and anti-androgens | 1 | 1 | 0 |
| R34 | Anatomy of the male reproductive system | 1 | 1 | 0 |
| R35 | Male reproductive system I | 5 | 5 | 0 |
| R36 | Male reproductive system II | 2 | 1 | 1 |
| R41 | Female reproductive system II | 1 | 1 | 0 |
| R42 | Female reproductive system III | 1 | 1 | 0 |
| R43 | Anatomy of the pelvis | 4 | 4 | 0 |
| R44 | Anatomy of the perineum | 1 | 0 | 1 |
| R45 | Male reproductive physiology | 2 | 2 | 0 |
| R47 | Pathology of the male genital system: congenital, inflammatory and hyperplastic lesions | 1 | 0 | 1 |
| R51 | Ovarian function and the ovarian cycle | 3 | 2 | 1 |
| R53 | Placenta and the physiology of pregnancy | 1 | 0 | 1 |
| R54 | Physiology of parturition | 2 | 2 | 0 |
| R55 | Physiology of lactation | 1 | 1 | 0 |
| R61 | Uterine lesions | 1 | 1 | 0 |
| R62 | Ovarian lesions | 1 | 1 | 0 |
| R67 | Breast pathology 1 | 1 | 1 | 0 |
| R68 | Breast pathology 2 | 1 | 1 | 0 |
| **total** | **29 lectures** | **57** | **48** | **9** |

## A01 — Adrenal pathology: hyper- and hypofunction

### `A01` `sections[11].turns[5]` — delete

- anchor: `sections[11].turns[5].text`
- speaker: teacher
- exact: «وآخر سطرين في السلايد مراجع: First Aid for the Basic Sciences Organ Systems، الطبعة التالتة 2017، و Kaplan medical USMLE step 1 lecture notes 2021، صفحة 246 و 247.»
- keep: nothing, the turn goes

## B46 — Biochemistry of male reproduction

### `B46` `sections[6].turns[2]` — replace

- anchor: `sections[6].turns[2].text`
- speaker: teacher
- exact: «وفي البلوغ زيادة إنتاج ال androgen بترفع DHT لمستوى يعمل penile growth واضح، والسلايد بتحيل هنا ل First aid صفحة 701 و 702.»
- keep: «وفي البلوغ زيادة إنتاج ال androgen بترفع DHT لمستوى يعمل penile growth واضح.»

### `B46` `sections[6].turns[8]` — replace

- anchor: `sections[6].turns[8].text`
- speaker: teacher
- exact: «والسطر اللي بعده عن ال nitric oxide على ال penile tissue و Figure 3 اللي مطلوبة، وبعد ال ejaculation الإفراز السميك من ال prostatic و seminal gland مع ال sperm و clotting proteins بيثبت ال ejaculate قريب من ال uterine cervix، وال penis يرجع flaccid — والسلايد بتحيل ل Lippincott صفحة 409.»
- keep: «والسطر اللي بعده عن ال nitric oxide على ال penile tissue و Figure 3 اللي مطلوبة، وبعد ال ejaculation الإفراز السميك من ال prostatic و seminal gland مع ال sperm و clotting proteins بيثبت ال ejaculate قريب من ال uterine cervix، وال penis يرجع flaccid.»

### `B46` `sections[7].turns[1]` — replace

- anchor: `sections[7].turns[1].text`
- speaker: teacher
- exact: «وال causes في السلايد اتنين: psychogenic، و disturbances في ال nerve أو ال vascular supply لل penis، زي diabetes و hypertension و smoking و ageing، والسلايد بتحيل ل Oxford صفحة 647.»
- keep: «وال causes في السلايد اتنين: psychogenic، و disturbances في ال nerve أو ال vascular supply لل penis، زي diabetes و hypertension و smoking و ageing.»

### `B46` `sections[8].turns[9]` — delete

- anchor: `sections[8].turns[9].text`
- speaker: teacher
- exact: «وبعد ال quiz في References: First aid for basic sciences، chapter 9، صفحة 688-689.»
- keep: nothing, the turn goes

### `B46` `sections[8].turns[10]` — delete

- anchor: `sections[8].turns[10].text`
- speaker: teacher
- exact: «و Lippincott Illustrated Reviews: Integrated Systems، chapter 8 صفحة 361-363، و chapter 9 صفحة 400-407.»
- keep: nothing, the turn goes

### `B46` `sections[8].turns[11]` — delete

- anchor: `sections[8].turns[11].text`
- speaker: teacher
- exact: «و Oxford Handbook of Medical Sciences، الطبعة التانية، صفحة 631-632 و 647، و Human body in health and disease، الطبعة السادسة، chapter 23، صفحة 601-606.»
- keep: nothing, the turn goes

### `B46` `sections[8].turns[12]` — delete

- anchor: `sections[8].turns[12].text`
- speaker: student
- exact: «فالمراجع دي اللي المحاضرة اتبنت عليها؟»
- keep: nothing, the turn goes

### `B46` `sections[8].turns[13]` — delete

- anchor: `sections[8].turns[13].text`
- speaker: teacher
- exact: «ده اللي مكتوب في السلايد، والسلايد بتحيل لصفحات معينة منها في وسط المحاضرة كمان.»
- keep: nothing, the turn goes

## B50 — Biochemistry of female reproduction

### `B50` `sections[9].turns[6]` — delete

- anchor: `sections[9].turns[6].text`
- speaker: teacher
- exact: «والصفحة الثامنة كلها مراجع: الأول First aid for basic sciences chapter 9، pages 688-689، والتاني Lippincott Illustrated Reviews: Integrated Systems chapter 8، pages 361-363، والتالت Oxford Handbook of Medical Sciences، 2nd edition، chapter 10، pages 636 و 644.»
- keep: nothing, the turn goes

### `B50` `sections[9].turns[7]` — delete

- anchor: `sections[9].turns[7].text`
- speaker: student
- exact: «يعني مفيش كلام جديد في آخر صفحة؟»
- keep: nothing, the turn goes

### `B50` `sections[9].turns[8]` — delete

- anchor: `sections[9].turns[8].text`
- speaker: teacher
- exact: «مفيش، الصفحة دي مرجع تالت بس، وهو مكتوب في صفحة لوحده، فمتعدهاش برضه لأنها من المراجع اللي السلايد اعتمدت عليها.»
- keep: nothing, the turn goes

## E38 — Embryology of the male reproductive system

### `E38` `sections[10].turns[2]` — delete

- anchor: `sections[10].turns[2].text`
- speaker: student
- exact: «وفي الآخر مراجع؟»
- keep: nothing, the turn goes

### `E38` `sections[10].turns[3]` — delete

- anchor: `sections[10].turns[3].text`
- speaker: teacher
- exact: «تلات مراجع: Kaplan medical USMLE Step 1 Lecture notes anatomy 2021، صفحات 147 ل 148، و Lippincott Illustrated Reviews: Integrated Systems الطبعة 24، صفحات 379 ل 382، و Oxford الطبعة التانية، صفحات 628 و 678 ل 681.»
- keep: nothing, the turn goes

## E39 — Embryology of the female reproductive system

### `E39` `sections[9].turns[9]` — delete

- anchor: `sections[9].turns[9].text`
- speaker: teacher
- exact: «وآخر حاجة في الصفحة References: Kaplan medical USMLE Step 1 Lecture notes anatomy 2021، صفحات 169 لـ 172، و Lippincott Illustrated Reviews: Integrated Systems، 24th edition، صفحات 379 لـ 382، و Oxford، 2nd edition، صفحات 628 و 678 لـ 681.»
- keep: nothing, the turn goes

## I01 — Immunology of endocrine disorders

### `I01` `sections[9].turns[2]` — delete

- anchor: `sections[9].turns[2].text`
- speaker: student
- exact: «وال references دي بتتسأل في الامتحان؟»
- keep: nothing, the turn goes

### `I01` `sections[9].turns[3]` — delete

- anchor: `sections[9].turns[3].text`
- speaker: teacher
- exact: «لأ، دي مصادر الدكتور: Kaplan لل immunology و microbiology و internal medicine، و First Aid. مش محتوى تذاكره، بس وجودها بيوريك إن اللي على السلايد متبني على المراجع دي.»
- keep: nothing, the turn goes

## L01 — The endocrine glands: an overview

### `L01` `sections[4].turns[7]` — delete

- anchor: `sections[4].turns[7].text`
- speaker: student
- exact: «فالمرجع إيه؟»
- keep: nothing, the turn goes

### `L01` `sections[4].turns[8]` — delete

- anchor: `sections[4].turns[8].text`
- speaker: teacher
- exact: «السلايد بيذكر Langman's medical embryology وال Kaplan lecture notes، والاتنين فيهم تفاصيل التكوين كاملة، والمرجع مش مطلوب في الامتحان بنصه، المطلوب الفكرة.»
- keep: nothing, the turn goes

## L13 — Calcium metabolism

### `L13` `sections[0].turns[0]` — replace

- anchor: `sections[0].turns[0].text`
- speaker: teacher
- exact: «المحاضرة دي عن calcium metabolism، والشريحة الأولى بتحط الأهداف وقائمة المراجع قبل أي حاجة. والمراجع للقراءة الإضافية بس، اللي يهمك هو المحاضرة نفسها.»
- keep: «المحاضرة دي عن calcium metabolism، والشريحة الأولى بتحط الأهداف قبل أي حاجة.»

## L17 — Thyroid carcinoma and parathyroid disease

### `L17` `sections[14].turns[0]` — delete

- anchor: `sections[14].turns[0].text`
- speaker: teacher
- exact: «آخر حاجة على السلايد قائمة references: First Aid for the Basic Sciences Organ Systems 3rd ed. (2017)، صفحات 134 و 144 و 145، و Kaplan medical USMLE step 1 lecture notes (2021)، صفحة 244.»
- keep: nothing, the turn goes

### `L17` `sections[14].turns[1]` — delete

- anchor: `sections[14].turns[1].text`
- speaker: student
- exact: «دي محتاج أحفظها؟»
- keep: nothing, the turn goes

### `L17` `sections[14].turns[2]` — delete

- anchor: `sections[14].turns[2].text`
- speaker: teacher
- exact: «لأ، دي بس المصادر اللي الدكتور بنى عليها السلايدات، ومفيش عليها أسئلة، بس من حقك تعرف المحاضرة جاية منين.»
- keep: nothing, the turn goes

## L30 — Biochemistry of the endocrine pancreas

### `L30` `sections[6].turns[5]` — delete

- anchor: `sections[6].turns[5].text`
- speaker: teacher
- exact: «وآخر حاجة في السلايد هي ال references: The Human body in health and disease، chapter 12، صفحة 324-326؛ و First Aid for the basic sciences, organ systems، الطبعة التالتة، chapter 2، صفحة 158-161؛ و Lippincott Illustrated Reviews: Integrated Systems، صفحة 363-365؛ و Oxford Handbook of Medical Sciences، الطبعة التانية، chapter 9، صفحة 604-605؛ و Kaplan USMLE Step 1 Lecture Notes 2020، صفحة 135-140.»
- keep: nothing, the turn goes

## P01 — Hypothalamic and pituitary hormones

### `P01` `sections[7].turns[4]` — delete

- anchor: `sections[7].turns[4].text`
- speaker: teacher
- exact: «وبعد كده المراجع: Kaplan 2020، الصفحات 2151 واللي بين قوسين 277، و 2159 واللي بين قوسين 285، و Lippincott Pharmacology الطبعة الخامسة، الفصل 23، صفحات 292 إلى 296.»
- keep: nothing, the turn goes

### `P01` `sections[7].turns[5]` — delete

- anchor: `sections[7].turns[5].text`
- speaker: student
- exact: «يعني المرجعين دول اللي المحاضرة مبنية عليهم؟»
- keep: nothing, the turn goes

### `P01` `sections[7].turns[6]` — delete

- anchor: `sections[7].turns[6].text`
- speaker: teacher
- exact: «أيوه، السلايد بيحطهم في الآخر ك references، وده آخر حاجة في المحاضرة.»
- keep: nothing, the turn goes

## P48 — Androgens and anti-androgens

### `P48` `sections[10].turns[6]` — delete

- anchor: `sections[10].turns[6].text`
- speaker: teacher
- exact: «والمرجع المطبوع تحت: Kaplan 2020، الصفحات 2146 ل 2147.»
- keep: nothing, the turn goes

## R34 — Anatomy of the male reproductive system

### `R34` `sections[5].turns[12]` — delete

- anchor: `sections[5].turns[12].text`
- speaker: teacher
- exact: «المراجع اللي اعتمدنا عليها في المحاضرة دي هي Kaplan medical USMLE Step one lecture notes anatomy ، و Lippincott Illustrated Reviews Integrated Systems ، كتاب Oxford.»
- keep: nothing, the turn goes

## R35 — Male reproductive system I

### `R35` `sections[11].turns[0]` — delete

- anchor: `sections[11].turns[0].text`
- speaker: teacher
- exact: «المحاضرة دي مبنية على أربع مراجع: Kaplan Medical USMLE Step One Lecture Notes، و Lippincott Illustrated Reviews Integrated Systems، و First Aid for the Basic Sciences Organ Systems، و Elsevier's Integrated Histology.»
- keep: nothing, the turn goes

### `R35` `sections[11].turns[1]` — delete

- anchor: `sections[11].turns[1].text`
- speaker: student
- exact: «أذاكر منهم؟»
- keep: nothing, the turn goes

### `R35` `sections[11].turns[2]` — delete

- anchor: `sections[11].turns[2].text`
- speaker: teacher
- exact: «لأ، دول للرجوع. لو رسمة مش واضحة أو تفصيلة محتاجة توسيع، ارجع للمرجع. اللي بيتسأل هو اللي في المحاضرة، والمراجع بتوسع الفهم ومش بتضيف مطلوب.»
- keep: nothing, the turn goes

### `R35` `sections[11].turns[3]` — delete

- anchor: `sections[11].turns[3].text`
- speaker: student
- exact: «ولو لقيت رقم مختلف في مرجع؟»
- keep: nothing, the turn goes

### `R35` `sections[11].turns[4]` — delete

- anchor: `sections[11].turns[4].text`
- speaker: teacher
- exact: «اتبع اللي المحاضرة قالته، لأن الامتحان بيتحط منها. والمرجع يفيدك في الفهم وفي الرسومات، مش في تغيير الأرقام.»
- keep: nothing, the turn goes

## R36 — Male reproductive system II

### `R36` `sections[8].turns[0]` — replace

- anchor: `sections[8].turns[0].text`
- speaker: teacher
- exact: «آخر سلايد فيها حاجتين: المراجع اللي المحاضرة مبنية عليها، والأسئلة اللي بتقيس عليها.»
- keep: «آخر سلايد فيها الأسئلة اللي بتقيس على المحاضرة.»

### `R36` `sections[8].turns[1]` — delete

- anchor: `sections[8].turns[1].text`
- speaker: teacher
- exact: «المراجع أربعة: Kaplan Medical USMLE Step 1 Lecture Notes 2020 في ال Anatomy، صفحات 162 لـ 164، و Lippincott Illustrated Reviews: Integrated Systems الطبعة 24 سنة 2015 صفحة 407، و First Aid for the Basic Sciences Organ Systems الطبعة التالتة 2017 صفحات 677 لـ 680، و Elsevier's Integrated Histology الطبعة الأولى 2007 صفحات 382 لـ 387.»
- keep: nothing, the turn goes

## R41 — Female reproductive system II

### `R41` `sections[9].turns[7]` — delete

- anchor: `sections[9].turns[7].text`
- speaker: teacher
- exact: «وال references على السلايد: Kaplan USMLE Step 1 Lecture Notes 2020، و Lippincott Illustrated Reviews: Integrated Systems 2015، و First Aid for the Basic Sciences Organ Systems، و Elsevier's Integrated Histology 2007.»
- keep: nothing, the turn goes

## R42 — Female reproductive system III

### `R42` `sections[8].turns[6]` — delete

- anchor: `sections[8].turns[6].text`
- speaker: teacher
- exact: «وآخر السلايد قائمة references: Kaplan Medical USMLE Step 1 Lecture Notes 2020، و Lippincott Illustrated Reviews: Integrated Systems 2015، و First Aid for the Basic Sciences Organ Systems 3rd edition 2017، و Elsevier's Integrated Histology 2007.»
- keep: nothing, the turn goes

## R43 — Anatomy of the pelvis

### `R43` `sections[11].turns[7]` — delete

- anchor: `sections[11].turns[7].text`
- speaker: teacher
- exact: «علشان نبني أساس علمي قوي، لازم نرجع للمصادر والمراجع المعتمدة.»
- keep: nothing, the turn goes

### `R43` `sections[11].turns[8]` — delete

- anchor: `sections[11].turns[8].text`
- speaker: teacher
- exact: «من أهم المراجع دي كتاب Lippincott Illustrated Reviews.»
- keep: nothing, the turn goes

### `R43` `sections[11].turns[9]` — delete

- anchor: `sections[11].turns[9].text`
- speaker: teacher
- exact: «وكمان عندنا مراجع Oxford المشهورة بدقتها العلمية.»
- keep: nothing, the turn goes

### `R43` `sections[11].turns[10]` — delete

- anchor: `sections[11].turns[10].text`
- speaker: teacher
- exact: «ولا يمكن ننسى أبدا مذكرات Kaplan Medical USMLE Step One Lecture Notes.»
- keep: nothing, the turn goes

## R44 — Anatomy of the perineum

### `R44` `sections[5].turns[14]` — replace

- anchor: `sections[5].turns[14].text`
- speaker: teacher
- exact: «وآخر السلايد References: Kaplan medical USMLE Step 1 Lecture notes anatomy 2021 ص 152-162، و Lippincott Illustrated Reviews: Integrated Systems الطبعة 24 ص 407، و Oxford الطبعة 2 ص 622. وبكده المحاضرة خلصت: العجان وتقسيمه، والمثلث البولي التناسلي وجيبينه، والأوعية والأعصاب.»
- keep: «وبكده المحاضرة خلصت: العجان وتقسيمه، والمثلث البولي التناسلي وجيبينه، والأوعية والأعصاب.»

## R45 — Male reproductive physiology

### `R45` `sections[0].turns[2]` — delete

- anchor: `sections[0].turns[2].text`
- speaker: student
- exact: «وباقي السلايد فيه إيه؟»
- keep: nothing, the turn goes

### `R45` `sections[0].turns[3]` — delete

- anchor: `sections[0].turns[3].text`
- speaker: teacher
- exact: «فيه تحت الأهداف تلات references: Kaplan USMLE step one، و Oxford handbook of medical sciences، و Lippincott Illustrated Reviews، ودي الكتب اللي المحاضرة مبنية عليها، فمفيدة لو حبيت ترجع للأصل.»
- keep: nothing, the turn goes

## R47 — Pathology of the male genital system: congenital, inflammatory and hyperplastic lesions

### `R47` `sections[8].turns[6]` — replace

- anchor: `sections[8].turns[6].text`
- speaker: teacher
- exact: «أيوه، First Aid for The Basic Sciences Organ Systems 3rd ed. (2017)، الصفحات 733 لحد 735 و 738 لحد 739، ودي آخر سلايد في المحاضرة، يعني ال BPH هي آخر محور من التلاتة.»
- keep: «أيوه، ودي آخر سلايد في المحاضرة، يعني ال BPH هي آخر محور من التلاتة.»

## R51 — Ovarian function and the ovarian cycle

### `R51` `sections[0].turns[6]` — delete

- anchor: `sections[0].turns[6].text`
- speaker: student
- exact: «وفي الآخر في سطر مرجع تحت الأهداف في الصفحة الجاية، ده إيه؟»
- keep: nothing, the turn goes

### `R51` `sections[0].turns[7]` — delete

- anchor: `sections[0].turns[7].text`
- speaker: teacher
- exact: «ده مرجع المحاضرة نفسها: Kaplan P. 361- 368، يعني اللي عايز يوسّع أو يراجع من الكتاب يرجع للصفحات دي.»
- keep: nothing, the turn goes

### `R51` `sections[1].turns[2]` — replace

- anchor: `sections[1].turns[2].text`
- speaker: teacher
- exact: «والرابع: توصف ال ovulation وتكوين ال corpus luteum ومصيره. والخامس: تعرف وظيفة ال granulosa cells. وفي آخر الصندوق المرجع: Kaplan P. 361- 368.»
- keep: «والرابع: توصف ال ovulation وتكوين ال corpus luteum ومصيره. والخامس: تعرف وظيفة ال granulosa cells.»

## R53 — Placenta and the physiology of pregnancy

### `R53` `sections[1].turns[0]` — replace

- anchor: `sections[1].turns[0].text`
- speaker: teacher
- exact: «الصفحة دي فيها بوكس الأهداف: تعرف وظايف ال placenta، وتوصف التغيرات الفسيولوجية في أجهزة الجسم المختلفة أثناء الحمل، والمرجع Kaplan صفحة 373 لـ 375.»
- keep: «الصفحة دي فيها بوكس الأهداف: تعرف وظايف ال placenta، وتوصف التغيرات الفسيولوجية في أجهزة الجسم المختلفة أثناء الحمل.»

## R54 — Physiology of parturition

### `R54` `sections[0].turns[6]` — delete

- anchor: `sections[0].turns[6].text`
- speaker: student
- exact: «وال references اللي تحت العنوان دي نحفظها؟»
- keep: nothing, the turn goes

### `R54` `sections[0].turns[7]` — delete

- anchor: `sections[0].turns[7].text`
- speaker: teacher
- exact: «لأ، بس اعرف إنها موجودة لو رجعت للمصدر: Kaplan USMLE step 1 pages 375 to 376، و Oxford Handbook of Medical Sciences pp. 640 to 642، و Lippincott Illustrated Reviews Integrated Systems 2015, 24th ed., pp 414.»
- keep: nothing, the turn goes

## R55 — Physiology of lactation

### `R55` `sections[0].turns[4]` — delete

- anchor: `sections[0].turns[4].text`
- speaker: teacher
- exact: «وتحت الأهداف في تلات references: Kaplan Medical USMLE step 1 lecture notes physiology 2021 من صفحة 376 لـ 378، و First Aid for the Basic Sciences صفحات 129 و 713 و 725، و Oxford صفحات 169 و 591 و 630 و 640 و 642.»
- keep: nothing, the turn goes

## R61 — Uterine lesions

### `R61` `sections[9].turns[4]` — delete

- anchor: `sections[9].turns[4].text`
- speaker: teacher
- exact: «وآخر حاجة على السلايد Reference Book: First Aid for The Basic Sciences Organ Systems، 3rd ed، 2017، صفحات 722-727.»
- keep: nothing, the turn goes

## R62 — Ovarian lesions

### `R62` `sections[15].turns[6]` — delete

- anchor: `sections[15].turns[6].text`
- speaker: teacher
- exact: «وآخر حاجة على السلايد: reference book، First Aid for Basic Science Organ System 3rd ed. (2017) Pp 715-721. دي المرجع اللي المحاضرة ماشية عليه.»
- keep: nothing, the turn goes

## R67 — Breast pathology 1

### `R67` `sections[5].turns[8]` — delete

- anchor: `sections[5].turns[8].text`
- speaker: teacher
- exact: «أيوه، الـ reference book: First Aid for The Basic Sciences Organ Systems 3rd ed. (2017) Pp. 727-728. وده اللي ترجع له لو حبيت توسّع.»
- keep: nothing, the turn goes

## R68 — Breast pathology 2

### `R68` `sections[10].turns[10]` — delete

- anchor: `sections[10].turns[10].text`
- speaker: teacher
- exact: «وآخر سطر في السلايد هو reference book: First Aid for the Basic Sciences Organ Systems، الطبعة التالتة 2017، صفحات 728 لـ 731.»
- keep: nothing, the turn goes

