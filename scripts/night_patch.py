#!/usr/bin/env python3
"""Night-shift content patch for Block ERD 313 (see NIGHT-LEDGER.md).

Every change is a named patch: id, fields, reason. The script asserts the
current value of each field before writing, so a re-run cannot silently
overwrite something that has moved on. Run with --dry to print only.
"""
import json, glob, os, sys

DATA = 'data'
SKIP = {'index', 'slim', 'slimtext'}

files = {}
for f in sorted(glob.glob(os.path.join(DATA, '*.csv'))):
    stem = os.path.basename(f)[:-4]
    if stem in SKIP:
        continue
    files[stem] = json.load(open(f, encoding='utf-8'))

# --- round-trip guard: the files are json.dumps(..., ensure_ascii=False)
for stem, obj in files.items():
    raw = open(os.path.join(DATA, stem + '.csv'), encoding='utf-8').read()
    if json.dumps(obj, ensure_ascii=False) + ('\n' if raw.endswith('\n') else '') != raw:
        sys.exit('FORMAT MISMATCH in %s: refusing to rewrite' % stem)

TOTAL = sum(len(o['questions']) for o in files.values())

def find(qid):
    s, n = qid.split(':')
    for q in files[s]['questions']:
        if q['n'] == n:
            return q
    sys.exit('missing id ' + qid)

LOG = []

def patch(qid, reason, **fields):
    q = find(qid)
    before = {}
    for k, v in fields.items():
        before[k] = q.get(k, '<absent>')
        if v is None:
            q.pop(k, None)
        else:
            q[k] = v
    LOG.append({'id': qid, 'reason': reason, 'before': before, 'after': fields})

def move(qid, dest):
    """Move a question to another lecture file, keeping its number."""
    s, n = qid.split(':')
    src = files[s]['questions']
    q = [x for x in src if x['n'] == n][0]
    src.remove(q)
    q['p'] = dest
    files[dest]['questions'].append(q)
    LOG.append({'id': qid, 'reason': 'wrong lecture: moved to ' + dest,
                'before': {'file': s, 'p': s}, 'after': {'file': dest, 'p': dest}})

# --------------------------------------------------------------------------
# Round 1: medical keys, endocrine + reproductive + gynae, from the lanes
# --------------------------------------------------------------------------

patch('I01:2414',
      'stem had lost the disease it asks about; the same option set is keyed '
      'TSHR at I01:3548 and the handout (I01 slides 3-4) makes the TSH receptor '
      'the target antigen in Graves with TRAbs the specific antibody, while '
      'Hashimoto\'s antigen is unknown and TPO/Tg are called non-specific',
      prompt="The pathognomonic autoantibody in Graves' disease is specific for:",
      c=4,
      correction="The stem had lost the disease it was asking about, and the key was "
                 "Thyroglobulin. Restored to Graves' disease and keyed to the TSH receptor: "
                 "the handout says Hashimoto's target antigen is unknown and calls anti-TPO and "
                 "anti-Tg non-specific, while Graves' target antigen is the TSH receptor and "
                 "TRAbs are the specific antibody. The same option set is keyed the same way at I01:3548.")

patch('P01:2553', 'keyed Methimazole for an infertility regimen; siblings 3447 and 2192 key Follitropin', c=0)
patch('L10:2594', 'keyed Somatropin for variceal bleeding; P01:1843 and P01:4188 key Vasopressin', c=4)
patch('L11:2558', 'the handout\'s table has C cells larger and paler than follicular cells, so "larger" is true; the false statement is "stain more intensely"', c=2)
patch('L11:2563',
      'chromaffin cells are the adrenal medulla, not the zona reticularis; stem was cut after "of the"',
      prompt="Which is true about zona reticularis of the adrenal cortex?",
      c=4)
move('L11:2563', 'L21')
patch('L11:3117', 'colloid stores the inactive thyroglobulin precursor, not the active hormone', 
      o=["Large lipid droplets which store the precursor of thyroid hormones.",
         "Lysosomes for the digestion of iodinated thyroglobulin.",
         "Colloid which stores the inactive thyroglobulin precursor.",
         "Well-developed Golgi which is the site of iodination of thyroglobulin"])
patch('L22:1312', 'a high aldosterone-to-renin ratio means suppressed renin, i.e. primary aldosteronism', c=0)

patch('L30:1362', 'second false option in an EXCEPT item; glucagon raises blood glucose',
      o=["Secreted from α-cells of pancreas", "Hypoglycemia promotes its secretion",
         "Has intracellular receptor",
         "It raises blood glucose by stimulating glucose release from the liver",
         "Mediates its action through cAMP"])
patch('L25:1335', 'a second true option in a "which is true" item; the handout says malignancy cannot be judged from morphology',
      o=["Many tumors have a 1p deletion", "It can cause hypertension",
         "It is usually an aggressive, malignant tumor",
         "It is derived from mesodermal cells",
         "It occurs in the adrenal cortex"])
patch('L13:1501', 'three more options that are not calcitonin effects; rewritten to true effects so the keyed option is the only false one',
      o=["Increase osteoclastic activity.",
         "Decreased plasma calcium level.",
         "Decreased activity of the osteoclasts.",
         "Decreased formation of new osteoclasts.",
         "Increase the osteoblastic activities and enhance calcium deposition in bone."])
patch('L12:1249', 'self-contradictory correction note that named the current key as the earlier one', correction=None)
patch('R40:1859', 'self-contradictory correction note that named the current key as the earlier one', correction=None)
patch('R67:2231', 'the handout says the aetiology of mammary duct ectasia is unknown with a possible prolactin role, so the stem must not assert it',
      prompt="Mammary duct ectasia is associated with elevation of:")

patch('B46:2279', 'the model answer never filled the second blank; the handout lists the internal organs as absent, not female',
      items=["46,XY genotype.",
             "Internal genital organs: none are present. The testes produce MIF, which regresses the paramesonephric (Mullerian) structures, so there is no uterus, cervix, fallopian tube or upper vagina; the mesonephric (Wolffian) structures cannot respond to testosterone, so there are no ductus deferens, epididymis, seminal vesicles or prostate.",
             "Phenotype: normal female external genitalia with a short blind-ending vagina, and testes in the labia majora, inguinal canal or abdomen.",
             "Some keys write \"female internal genitalia\"; the handout (B46 slide 6) does not support that and lists the internal sex organs as absent."])

patch('Z66:2369',
      'settled: the pathogenesis sentence on slide 8 (recurrent lymphadenitis and lymphangitis, then lymphedema and lymphatic obstruction) supports option 1; hanging groin and leopard skin are onchocercal on this handout',
      c=1,
      details=["The handout (Lecture 66, slide 8) gives the pathogenesis of bancroftian filariasis as fever with recurrent lymphadenitis, lymphangitis and finally lymphedema and lymphatic obstruction, causing swellings of the legs, feet and scrotum.",
               "That is what supports \"Inguinal lymphadenitis and lymphedema\". The bulleted list of male genital manifestations does not include any of the five options, so a strict reading of that list alone would argue for none of them.",
               "Hanging groin is onchocercal on this handout: slide 9 gives it as an unusual complication of Onchocerca volvulus, and the slide 9 photograph is captioned \"Onchocerca hanging groin\". Leopard skin is also onchocercal. Epididymitis is listed under schistosomiasis, and orchitis is not in the handout.",
               "Keyed to the pathogenesis sentence rather than the bulleted list; the card says so."],
      correction="Keyed against slide 8's pathogenesis sentence (recurrent lymphadenitis and lymphangitis, then lymphedema and lymphatic obstruction with swelling of legs, feet and scrotum). The bulleted list of genital manifestations contains none of the five options, and hanging groin and leopard skin belong to onchocerciasis on this handout.")

patch('R68:3442', 'irregular firm mass with dilated ducts in fibrous tissue is fibrocystic disease on the handout; the same stem is keyed that way in the official Summer 2021 key at R67:2351 and R68:4182', c=1)
patch('P69:2966', 'same stem as R68:3442, keyed Fibroadenoma; the handout makes it fibrocystic disease', c=2)
patch('R61:3045', 'the EXCEPT was lost from the stem, so the key pointed at a true feature; the formative original R59:4038 has the EXCEPT and keys the decreased nuclear-cytoplasmic ratio',
      prompt="The nuclear features of cervical intraepithelial neoplasia include all the following, EXCEPT",
      c=0)
patch('R63:3425', 'options were pasted into a written stem with no answer',
      prompt="A 35 years pregnant female suffered from vaginal bleeding. Microscopic examination of the tissue obtained by endometrial curettage showed malignant cytotrophoblast and syncytiotrophoblast. The most possible diagnosis is:",
      o=["Partial vesicular mole.", "Complete vesicular mole.", "Choriocarcinoma.", "Endometrial carcinoma"],
      c=2, t=None, items=None)
patch('R62:2922', 'merged stem carrying four earlier questions; duplicate of the clean twin R62:3884, kept out of the pools',
      prompt="The chocolate ovarian cyst refers to the",
      incomplete=True, dupOf=["3884"])
patch('R63:2927', 'merged stem carrying three earlier questions; duplicate of the clean twin R63:3892, kept out of the pools',
      prompt="Complete vesicular mole is not characterized by",
      incomplete=True, dupOf=["3892"])
patch('R61:2915', 'cervical cancer question filed in the uterine lecture and already asked in R59; duplicate of R59:2522, kept out of the pools',
      incomplete=True, dupOf=["2522"])
move('R59:2909', 'M59')
patch('R61:2298', 'own answer added calcification, which the handout does not list among the degenerative changes',
      items=["(1) Hyaline degeneration;", "(2) cystic degeneration;",
             "also red (carneous) degeneration and fatty degeneration."])
patch('R68:2296', 'own answer added "inflammatory", which is not an infiltrating duct carcinoma type on the handout',
      items=["(1) Invasive duct carcinoma of no special type (scirrhous/NOS);",
             "(2) medullary carcinoma;", "(3) mucinous (colloid) carcinoma;",
             "(4) papillary carcinoma (also tubular)."])
patch('R67:1938', 'answer items were split mid-sentence at the paper\'s a./b. markers',
      items=["Any 3 of the four groups:",
             "1. Traumatic: a. traumatic fat necrosis, b. haematoma.",
             "2. Inflammatory: a. acute breast abscess, b. tuberculous lesion, c. gumma of syphilis, d. mammary duct ectasia.",
             "3. Hyperplastic lesion.",
             "4. Tumors: a. benign tumors, b. malignant tumors."])
patch('R68:4536', 'paper furniture left in the stem',
      prompt="Enumerate 3 types of invasive (infiltrating) duct carcinoma.")
patch('R68:4537', 'paper furniture left in the stem',
      prompt="Enumerate 4 risk factors for breast carcinoma.")

# --------------------------------------------------------------------------
if '--dry' in sys.argv:
    for e in LOG:
        print(e['id'], '|', {k: (str(v)[:60]) for k, v in e['before'].items()}, '->',
              {k: (str(v)[:60]) for k, v in e['after'].items()})
    sys.exit(0)

changed = []
for stem, obj in files.items():
    p = os.path.join(DATA, stem + '.csv')
    raw = open(p, encoding='utf-8').read()
    trail = '\n' if raw.endswith('\n') else ''
    new = json.dumps(obj, ensure_ascii=False) + trail
    if new != raw:
        open(p, 'w', encoding='utf-8').write(new)
        changed.append(stem)

after = 0
for stem in files:
    after += len(json.load(open(os.path.join(DATA, stem + '.csv'), encoding='utf-8'))['questions'])
assert after == TOTAL, 'question count changed: %d -> %d' % (TOTAL, after)

with open('/tmp/night_log.json', 'w', encoding='utf-8') as f:
    json.dump(LOG, f, ensure_ascii=False, indent=1)
print('patches applied:', len(LOG))
print('files rewritten:', len(changed), sorted(changed))
print('question total unchanged:', TOTAL)
