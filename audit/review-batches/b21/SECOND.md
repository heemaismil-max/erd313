# Second opinion: angles 1 and 3 only

Scope: P05, L28, L29, L30, L31, P06, P07, R34, R35, R36, R37, E38, E39, R40, R41. Two passes per lecture, medical accuracy against the handout and every number/dose/percentage/unit, worked from `data/<ID>.csv` slide text, the slide images where the narration enumerates a figure, and `data/explain/<ID>.json`. No other reviewer's file was read, so nothing here repeats their work by construction; where a lecture below is not listed, my pass found no accuracy or number defect in it.

Tree: `heemaismil-max/erd313` at `4732fcd`.

## Result

**No accuracy or number defect in any of the fifteen lectures, against its own handout.** Every figure I checked was on the slide it was said on: the insulin kinetics table (P06 p6) against the profiles figure (P06 p7), the C-peptide 51/31 split and the 5-6 min / 30 min half-lives (P06), the sulfonylurea 90-99% binding and 3-5 h / 12-24 h (P07), sitagliptin's 85% / 1-4 h / 12 h (P07), the SGLT2 90% and the eGFR 45 cut-off (P07), the zone percentages 5/20/70/5 and the seminal vesicle 70% (R36), the ovary 3x2 cm, tube 10 cm, vagina 7.5/9 cm, breast 15-20 lobes and 75% (R37), weeks 7/4/6/30/9/12 in E38, the 2 million oogonia and the third-month descent in E39, the 80/20 lutein split and the 12 cm tube in R40, the 2-3 mm endocervix and pH 3 in R41. The three printed self-tests in this range (R35, R36, R40) are keyed correctly.

So the delta is not inside the lectures. It is between them, which no per-lecture pass can see: the same structure carries two different numbers in two lectures of the same block, and in each case **each lecture is quoting its own handout correctly**.

## D1 (weak) - the epididymis is 6 m in R34 and 5 m in R36, both spoken

R34 s02 t10: "طوله بيوصل لستة أمتار" - R34's slide (p3) says "6 metres long".
R36 s02 t03: "بس طولها حوالي 5 متر" - R36's slide (p2) says "approximately 5 m long".

A student revising both lectures hears two lengths for the same tube and has no way to know which the examiner wants. Both handouts are in the block, so the fix is not to pick one silently. Cheapest fix, in R36 only: keep its own figure and name the other.

fix (R36 s02 t03): "واحدة، بس طولها حوالي 5 متر، وده اللي بيخليها تلف وتدور جوه مساحة صغيرة. يعني الطول كله محشور في مساحة صغيرة. وخد بالك إن محاضرة التشريح بتدي ستة أمتار لنفس الأنبوبة، فامتحن من الرقم اللي في سلايد محاضرتك، ومتقلقش لو شفت الرقم التاني في سؤال."

## D2 (weak) - the uterine tube is 10 cm in R37 and 12 cm in R40, both spoken

R37 s04 t01: "وطوله حوالي عشرة سنتيمتر" - R37's slide (p4) says "About 10 cm long".
R40 s10 t01: "أنبوبة عضلية طولها حوالي اتناشر سنتيمتر" - R40's slide (p10) says "~12 cm in length".

Same shape as D1, and this pair is the one a student is most likely to meet twice, because the anatomy lecture and the histology lecture both describe the tube. Fix in R40, which is the one that comes second.

fix (R40 s10 t01): "ال oviduct، أو uterine tube، أو fallopian tube، أنبوبة عضلية طولها حوالي اتناشر سنتيمتر - ومحاضرة التشريح بتدي عشرة، فامتحن باللي في سلايد محاضرتك - طرفها بيروح لجدار ال uterus وطرفها التاني بيفتح في البريتوني جنب ال ovary."

## D3 (weak) - three more handout numbers that disagree, though neither lecture speaks both

These do not reach the student's ear as a contradiction, but they land in his notes, and a written answer can mix them:

- Lobules of the testis: R34 slide p3 "200-300 lobules"; R35 slide p3 "approximately 250".
- Seminiferous tubules per lobule: R34 p3 "1-3"; R35 p3 "1-4".
- Efferent ductules: R34 p3 "12-20"; R35 p11 "about 10-12" (R35 speaks the 10-12; R34 never speaks its count).

Fix: no wording change needed in either lecture. Record them in one place the student can find (the block's cross-lecture note, next to the two 61s), and if the site ever prints a number table, take the range from the lecture that speaks it.

## D4 (weak) - glucagon's effect on insulin: the block contradicts itself

L28 (physiology) slide p5 lists glucagon among the factors that increase insulin secretion, and L28 s05 t01 says so plainly.
P06 (pharmacology) slide p3 says "somatostatin and glucagon inhibit insulin secretion", and P06 s03 t11 tells the student the slides disagree with each other and that the physiologically correct answer is that glucagon stimulates.

P06 handles its own handout correctly (slide claim first, then the correction), so this is not a defect in P06. What is missing is the third fact the student needs: the physiology lecture in the same block says "stimulates". A student who trusts P06's "the slide is wrong" line and then meets L28 will think L28 is wrong.

fix (P06 s03 t11, append): "ولو جالك السؤال من محاضرة الفسيولوجي، فهي كمان بتحط ال glucagon مع المحفزات، يعني الاتنين متفقين على إنه محفز والسلايد اللي هنا هو المختلف."

## Not a defect, to save the next reviewer the check

`analyze.py`'s "percentage never spoken" flag fires on P06 (6.5%), P07 (99, 50, 85, 90, 8-9%), R35 (10%), R37 (75%), R40 (80, 20%). Every one of them is spoken as an Arabic word rather than a digit ("ستة فاصلة خمسة"، "خمستين"، "تمانين"). The only genuine miss in the range is P07's case-vignette A1c of 8.1%, which the narration summarises without the number.

## Correction (added after review) - L29 s06 t05 is a real W, and I missed it

My pass cleared L29 on accuracy. That was wrong. Slide 3 puts the whole block under one cause:

> "2- Increases blood cholesterol in the blood: result in thrombosis and embolism. Lead to coronary heart disease and cerebro-vascular accidents, nephropathy, gangrene of the limbs, peripheral neuropathy, decreased sensation in the extremities, retinal detachment which is the main cause of blindness in diabetic patient"

The narration splits that list and re-labels the second half: s06 t05 says "ونفس المشكلة في الأوعية الصغيرة بتعمل diabetic nephropathy، و gangrene في الأطراف، و peripheral neuropathy". Two things are wrong with it. The slide never says small vessels, it says raised cholesterol leading to thrombosis and embolism; and gangrene of a limb is not a small-vessel lesion, it follows large-artery disease. Nephropathy and peripheral neuropathy do belong to the microvascular group, so the turn is right about two of its three items and wrong about the third and about the cause it gives for all three.

The reviewer's W1 stands, and it covers two fields, not one. The same error is in `sections[5].keyPoints[3]`: "Microvascular damage produces nephropathy, gangrene of the limbs and peripheral neuropathy with reduced sensation, and retinal detachment is the main cause of blindness in diabetes." The mind map in `synthesis.mindMap` is the field that is right ("Macrovascular: coronary, cerebrovascular, gangrene" / "Microvascular: nephropathy, neuropathy, retinal detachment"), so the fix has to be applied to the turn and to that key point, and the mind map left alone.

Second correction, mine: I first reported that the key points were clean. I had checked only `synthesis.mindMap`. `sections[i].keyPoints` is a separate field that renders elsewhere, and on this lecture it carries the same wrong label as the turn. From here every lecture is checked in both fields, plus `sections[i].questions` and `synthesis.flashcards`.

fix (L29 s06 t05): "والسلايد بيمشي ال hypercholesterolaemia وال thrombosis على nephropathy و gangrene في الأطراف و peripheral neuropathy بنقص sensation، وده اللي بيخلي foot ulcer مش محسوس. وخد بالك من التصنيف: ال nephropathy وال peripheral neuropathy من الأوعية الصغيرة، أما ال gangrene فمش وعاء صغير، هو نقص تروية من atherosclerosis في الشرايين الكبيرة."

Why I missed it: I checked that every item on the slide was represented in the dialogue, which it is, and did not check the causal label the narration attached to them. That is the failure mode to watch in this kind of pass.

## Re-run of the other fourteen, with the causal label checked first

Same method, this time comparing each slide's causal clause against the label the narration hangs on it, rather than only checking that the item appears. Slides were reduced to their causal sentences (cause, lead to, due to, result in, because, derived from, stimulates, inhibits) and each was matched to the turn that carries it.

**No second case of the L29 fault.** Every causal label in these fourteen matches its slide:

- P05: the mineralocorticoid excess of cortisone and hydrocortisone is given as the cause of the electrolyte imbalance (s03 t07), sodium retention in heart disease as the cause of failure (s03 t08), DOC's ACTH control (s08 t06), aminoglutethimide's block at cholesterol to pregnenolone (s10 t02), metyrapone's compensatory ACTH rise (s10 t08).
- L28 and L30: the ATP-to-K-channel-to-calcium chain is in the slide's order, paracrine inhibition is attached to the right cells, and the glucagon and insulin secretion tables are read as the slides print them.
- L31 gets the gangrene case right, which is the contrast worth having: it puts atrophy, hair loss, claudication, non-healing ulcers and gangrene under peripheral vascular disease (s08 t07), exactly as slide 6 does. So the block already contains the correct pattern that L29's turn breaks.
- P06 and P07: every drug's mechanism is attached to the effect the slide gives it (sulfonylurea closes the channel, diazoxide opens it, metformin acts through AMPK and needs no insulin release, TZDs act on PPAR gamma, DPP-4 inhibition raises GLP-1 and lowers glucagon, SGLT2 inhibition causes glycosuria and then volume contraction).
- R34 to R41: left-sided varicocele from the venous drainage, hydrocele from a patent processus, prostatic carcinoma to the vertebrae through the valveless plexus, BPH from the capsule, the acrosome from the Golgi, androgen-binding protein and inhibin from Sertoli cells, the theca lutein cells from the theca interna, the corona radiata from the granulosa. All as the slides state them.

**One new weak item, same family but smaller.** R34 s01 t08 gives a purpose the slide does not have:

R34 s01 t08: "والـ lymphatic drainage بيروح على طول للـ superficial inguinal lymph nodes عشان يصفي الفضلات والأملاح."
R34 slide p2 says only: "Lymphatic drainage of the scrotum: Superficial inguinal lymph nodes".

The destination is right; the reason is invented, and filtering "waste and salts" is not what the scrotum's lymph drainage is for. A student who repeats the reason in a written answer loses the mark he would have kept by writing the destination alone.

fix (R34 s01 t08): "والـ lymphatic drainage بيروح على طول للـ superficial inguinal lymph nodes، وده اللي يفسر إن أورام الصفن بتنتشر للعقدة دي مش للعقد العميقة."

# Second block: R42, R43, R44, R45

Same method: causal label first, numbers against the slide they came from, and `sections[i].keyPoints`, `synthesis.mindMap`, `sections[i].questions` and `synthesis.flashcards` checked as separate fields. Figures were opened wherever the narration reads one out label by label.

## R42 - nothing to add

Every causal label matches the slide: no glands in the vaginal wall with lubrication from the cervical and vestibular glands, oestrogen to glycogen to lactate to acid pH, the muscular layer as outer longitudinal and inner circular (slide p2 says exactly that), the hymen's two epithelia, 15 to 20 lobes, oestrogen and progesterone dependence of ductal growth, oxytocin on myoepithelial cells, protein by merocrine and lipid by apocrine. The three printed questions are keyed correctly (a, d, c), and the key points and mind map agree with the slides.

## R43 - one real number error, in the figure labels

s04 t04 and t05 give the wrong numbers for the two areas the figure keys:

- t04: "نيجي للجزء التاني وهو حرف B ، وده بيشمل منطقة ال acetubulum ، ورقم سبعة بيشاور عليه."
- t05: "والجزء التالت هو حرف C ، اللي بيمثل منطقة ال obturator foramen ، ورقم اتناشر بيمثله."

The Figure 2 legend on slide 4 reads "B- Area of the acetabulum (17)" and "C- Area of the obturator foramen (18)", and the same section's t13 says it correctly: "ال acetubulum هو رقم سبعة عشر، وال obturator foramen هو رقم ثمانية عشر". So t04 and t05 send the student to label 7 (the inferior ramus of the pubis) and label 12 (the posterior inferior spine) before t13 corrects them. Mark `wrong`: the numbers are on the handout and these two turns give different ones.

fix (s04 t04): "نيجي للجزء التاني وهو حرف B ، وده بيشمل منطقة ال acetabulum ، ورقم سبعة عشر بيشاور عليه."
fix (s04 t05): "والجزء التالت هو حرف C ، اللي بيمثل منطقة ال obturator foramen ، ورقم ثمانية عشر بيمثله."

Everything else in R43 checks out: the other seventeen lateral labels (t07 to t13) match Figure 2 exactly, all seventeen medial labels in s05 match Figure 3, and the male/female differences, pelvic types, levator ani parts and innervation, sacral plexus roots and the ovarian vein asymmetry all match the slides.

## R44 - nothing to add

Boundaries, the two triangles, Camper and Colles, the perineal membrane between the pouches, the four contents of the male superficial pouch and five of the female, the six contents of each deep pouch, the internal pudendal route, the pudendal roots S2-4 and its three branches all match. The lecture also flags its own figure-versus-text gap (the figure names the lesser sciatic foramen where the text stops at the greater), which is the right handling.

## R45 - nothing to add against its own slides, but a cross-lecture conflict with R35

Every figure checks: 74 days, 2 to 5 degrees, 10 or more weeks of neonatal testosterone, decline after 50-60, 60% seminal vesicle, 30% prostate, 10% sperm, 3 ml, pH 7.2-7.8, 35-200 million/mL, over 50% motile in an hour, oligospermia under 15 million/mL. The phase timetable the narration gives (25, 9, 19 and 21 days) is on slide 2's figure, so it is not invented.

But that timetable contradicts the histology lecture. R35's slide (p5) says the primary spermatocyte's prophase alone lasts "10 days to 2 weeks", and that the second meiotic division happens "in a matter of minutes"; R45's figure gives 9 days for the first meiotic division and 19 days for the second. A student revising both lectures gets two incompatible pictures of the same two divisions.

fix (R45 s02 t08, append): "وخد بالك إن محاضرة الهستولوجي بتقول إن ال prophase بتاعة ال primary spermatocyte لوحدها بتاخد من عشرة أيام لأسبوعين، وإن القسمة التانية بتحصل في دقايق. الأرقام اللي هنا هي أرقام الرسم، فامتحن من رسم محاضرتك، ومتستغربش لو شفت الأرقام التانية في سؤال هستولوجي."

## B46, R47, R48, P48 - nothing to add

- B46: LH receptors on Leydig only and FSH on Sertoli only, the rate-limiting step as cholesterol to pregnenolone under LH, DHT > testosterone > androstenedione, 5alpha-reductase type 1 in liver/skin/brain and type 2 in the testes (slide p5 says exactly that, even though the real distribution is wider), AIS as X-linked and the commonest cause of male pseudohermaphroditism, and sildenafil as a type V phosphodiesterase inhibitor potentiating nitric oxide by blocking cGMP breakdown. Quiz keys A, D, A are right.
- R47: the cryptorchidism figure reads abdominal 15%, inguinal canal 25%, high scrotal 60%, which is what the narration says, and the lecture correctly flags that the slide's text calls the inguinal canal common while its figure gives 60% to the high scrotal position. BPH 60-100 gm, above 50 years, DHT-mediated with oestrogen sensitising, and no relation to carcinoma all match.
- R48: seminoma 40%, teratoma 32%, pure post-pubertal teratoma about 5%, the Gleason bands 2-4 / 5-7 / 8-10 and the 3+4=7 example all match the slides.
- P48: oxandrolone 3 to 13 times the anabolic activity of testosterone, the 1:1 anabolic to androgenic ratio, the contraindication list, and the printed flutamide question answered as (b) androgen receptor antagonist are all right.

## B50 - one wrong claim inherited from the handout, and one garbled pathway

**wrong, angle 1, s01 t05.** The turn repeats a claim the slide makes and the claim is false:

- slide p1: "CNS neurons of the hypothalamus induce the posterior pituitary to release oxytocin, which causes uterine smooth muscle relaxation and lactation"
- s01 t05: "أيوه، ال CNS neurons في ال hypothalamus بتنبه ال posterior pituitary تفرز ال oxytocin، وال oxytocin بيعمل relaxation لل uterine smooth muscle وبيدخل في ال lactation."

Oxytocin contracts uterine smooth muscle; relaxation is not its action, and this is the hormone the student will meet again in labour. Under the handout-error rule the slide's claim stays, then the correction follows.

fix (s01 t05): "أيوه، ال CNS neurons في ال hypothalamus بتنبه ال posterior pituitary تفرز ال oxytocin. والسلايد بتقول إنه بيعمل relaxation لل uterine smooth muscle، والصح إنه بيعمل contraction، وده اللي بيستخدم بيه في تحريض الولادة، وبيدخل كمان في ال lactation بانقباض ال myoepithelial cells."

**weak, angle 1, s03 t05.** The pathway sentence reads as a chain from androstenedione to estrone to testosterone:

"وال androstenedione يتفرع منه estrone، ومنه testosterone"

Figure 2 draws androstenedione going two ways: to testosterone by 17beta-hydroxysteroid dehydrogenase, and separately to estrone by aromatase. Estrone does not become testosterone. A student following the sentence writes the wrong order.

fix (s03 t05): "وال 17-OH-progesterone يروح androstenedione، وال androstenedione ليه طريقين: واحد ل testosterone بال 17β-hydroxysteroid dehydrogenase، والتاني ل estrone بال aromatase، وال testosterone منه estradiol بال aromatase ومنه DHT بال 5α-reductase."
