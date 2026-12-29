#!/usr/bin/env python3
"""L11: review items W1, W2, K1, K2, K3 plus the two-voice naturalness rewrite.
Sections 2, 4, 6, 7 and 8 are rebuilt as student questions with teacher answers;
section 3 gets the T3/T4 terminology fix; the section pages do not change."""
import json

P = 'data/explain/L11.json'
d = json.load(open(P, encoding='utf-8'))

def turns(pairs, page):
    out = []
    for sp, tx in pairs:
        out.append({'speaker': sp, 'lang': 'ar', 'text': tx, 'page': page})
    return out

S2 = [
 ('student', 'الغدة الدرقية بتتكون من كام فص؟'),
 ('teacher', 'فصين، وبيربط بينهم حاجة اسمها isthmus.'),
 ('student', 'وإيه اللي بيغلف الغدة من بره؟'),
 ('teacher', 'fibrous capsule، والكبسولة دي بتطلع فواصل جوا الغدة اسمها septa، بتقسمها ل lobules.'),
 ('teacher', 'وجوة الفصوص دي الهيستولوجي بيبان مليان كور دائرية اسمها thyroid follicles، وجواها مادة جيلاتينية بتشد الصبغة الحامضية اسمها colloid.'),
 ('student', 'وليه ال colloid ده مهم أوي؟'),
 ('teacher', 'عشان مليان glycoprotein اسمه thyroglobulin، وده ال precursor الأساسي اللي بنصنع منه thyroid hormones بعد كده.'),
 ('student', 'ولو جابلك صبغة H and E في الامتحان والأسهم بتشاور على حاجة، تبقى إيه؟'),
 ('teacher', 'تبقى follicular cells اللي مبطنة الفوليكل من جوه، وفيه كمان capillary ماشي في sparse connective tissue بينهم.'),
]
S4 = [
 ('student', 'ال parafollicular cells دي أصلها جاي منين تكوينيا؟'),
 ('teacher', 'المنشأ الجنيني بتاعها من ال neural crest، والخلية دي ليها اسم تاني مهم جدا وهو C cells.'),
 ('student', 'ووظيفتها الأساسية إيه؟'),
 ('teacher', 'بتصنع وتفرز peptide hormone اسمه calcitonin.'),
 ('student', 'ومكانها فين بالظبط جوه الغدة بالنسبة لل follicles؟'),
 ('teacher', 'قاعدة في ال epithelium بين ال follicular cells وال basement membrane، وخد بالك إن الجزء القمي ال apical بتاعها مش بيوصل أبدا لل follicular lumen.'),
 ('student', 'ولو بصينا عليها تحت الميكروسكوب مقارنة بال follicular cells العادية؟'),
 ('teacher', 'بنلاقي حجمها أكبر بكتير وبتصبغ بلون باهت أكتر، والسيتوبلازم بتاعها مليان small secretory granules فيها ال calcitonin.'),
]
S6 = [
 ('student', 'الغدد الجار درقية دي جزء من الغدة الدرقية عشان لازقين فيها؟'),
 ('teacher', 'أبدًا، دول أربع غدد صغيرة ومنفصلة خالص، وموجودين في الظهر ورا الدرقية، وكل غدة متغطية بكبسولة من connective tissue.'),
 ('student', 'وجواها إيه؟'),
 ('teacher', 'نوعين أساسيين من الخلايا، chief cells و oxyphil cells.'),
 ('student', 'ومواصفات ال chief cells تحت الميكروسكوب؟'),
 ('teacher', 'دي الخلايا الأساسية والأكتر جوه الغدة، شكلها polygonal صغيرة ومتصفّة في cords، وبيفصل بينهم fenestrated capillaries عشان الدم يوصل كويس، وتحت الصبغة تلاقي عندهم round nuclei والسايتوبلازم pale وفيه شوية secretory granules.'),
 ('student', 'والجرانولز دي بتطلع إيه في الدم؟'),
 ('teacher', 'بتفرز polypeptide hormone اسمه parathyroid hormone، أو PTH، أو parathormone.'),
 ('teacher', 'ولو بصينا على الرسمة: فيها thyroid tissue، والكبسولة، والغدة الجار درقية نفسها، وال thyroid follicles ومعاها ال colloid وال follicular cells، وال trabeculae، وال chief cells اللي بنسميها كمان principal cells، والأوعية وال capillaries، وفي الآخر ال oxyphil cells.'),
]
S7 = [
 ('student', 'ال oxyphil cells دي إيه حكايتها؟'),
 ('teacher', 'عددهم أقل بكتير مقارنة بال chief cells في ال parathyroid gland، وبنشوفهم أكتر في الكبار في العمر.'),
 ('student', 'والفرق في الميكروسكوب؟'),
 ('teacher', 'حجمهم أكبر وبيبقوا موجودين في clusters، والسيتوبلازم بتاعهم acidophilic قوي عشان مليان mitochondria.'),
 ('student', 'وبيفرزوا hormones؟'),
 ('teacher', 'لا، دول غالبا chief cells حصلها modification وفقدت القدرة دي، ووظيفتهم لحد دلوقتي unknown.'),
 ('teacher', 'ولو بصينا على الشريحة، الناحية الشمال low magnification وبتوريك ال parathyroid gland جنب ال thyroid follicle، والناحية اليمين high magnification ب H and E stain، وهتشوف pale chief cells جنب darker oxyphil cells بوضوح.'),
]
S8 = [
 ('student', 'السؤال الأول: فين بيحصل تصنيع وتعديل وتخزين وهضم للبروتين جوه خلايا الغدد الصماء؟'),
 ('teacher', 'الإجابة الصح هي بي، ال thyroid gland، والسبب إن ال thyroglobulin بيتصنع على ال rough ER، وبيتعدل في ال Golgi، وبيتخزن في ال colloid في ال lumen، وبعدين الخلية بتعمله reuptake وال lysosomes بتهضمه عشان تطلع T3 و T4، وده بالظبط اللي شرحناه في ال follicular cells.'),
 ('student', 'السؤال التاني: إيه صفات ال parafollicular cells بالظبط؟'),
 ('teacher', 'الإجابة الصح هي دي، derived from the neural crest، وأصلها فعلا من القمة العصبية زي ما شرحنا.'),
 ('student', 'السؤال التالت: الغدة الجار درقية بتتكون من إيه؟'),
 ('teacher', 'الإجابة الصح هي بي، ال principal وال oxyphil cells، وده اللي قلناه في التركيب.'),
]

d['sections'][1]['turns'] = turns(S2, 2)
d['sections'][3]['turns'] = turns(S4, 4)
d['sections'][5]['turns'] = turns(S6, 6)
d['sections'][6]['turns'] = turns(S7, 7)
d['sections'][7]['turns'] = turns(S8, 8)

# K3: T3/T4 in section 3
old = 'نيجي بقى للمهم، ازاي الخلية بتصنع hormones اللي هما T three و T four بطريقة مميزة؟'
new = 'نيجي بقى للمهم، ازاي الخلية بتصنع الهرمونات اللي هما T3 و T4 بطريقة مميزة؟'
t = d['sections'][2]['turns'][6]
assert t['text'] == old, t['text']
t['text'] = new

# Arabic share per section, the same measure the site uses elsewhere
import re
AR = re.compile(r'[\u0600-\u06FF]'); LAT = re.compile(r'[A-Za-z]')
for s in d['sections']:
    aw = ew = 0
    for t in s.get('turns') or []:
        for w in t['text'].split():
            a = bool(AR.search(w)); e = bool(LAT.search(w)) and not a
            aw += a; ew += e
    if aw + ew:
        s['arabicShare'] = round(aw / (aw + ew), 4)

json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print("turns per section:", [len(s.get('turns') or []) for s in d['sections']])
print("shares:", [s.get('arabicShare') for s in d['sections']])
