#!/usr/bin/env python3
"""Remove build-talk from narration: turns that tell the student a note was
recorded on the app's warnings page. Each edit is a short exact substring
inside one turn; the run is refused whole if any substring is not found
exactly once in its turn."""
import json, sys, collections

EDITS = [
 ("B46",1,15,"، فهنسجل الملاحظة دي في ال warnings ونمشي على اللي مكتوب.","، فامشي على اللي مكتوب زي ما هو."),
 ("B46",5,5,"، فخد بالك من الفرق وهنسجل الملاحظة في ال warnings.","، فخد بالك من الفرق."),
 ("B46",7,10,"، وهنسجلها في ال warnings زي ما هي، ومش هنغيّر النص.","، فخدها زي ما هي، ومش هنغيّر النص."),
 ("B46",9,5,"، والتعارض مسجل في ال warnings.","، وخد بالك إن الشكلين مش متفقين."),
 ("B50",8,9,"، ومكتوبة كده في الـ warnings.","، فخدها زي ما هي."),
 ("R41",5,7,"، فسجلتها في التحذيرات.","، فمتخمنش معناها."),
 ("R41",7,7,"، فسجلتها في التحذيرات.","، فمتخمنش معناها."),
 ("R41",8,9,"وسجلته في التحذيرات، وما نضيفش من بره.","وما نضيفش من بره."),
 ("R41",9,7,"، فسجلت ده في التحذيرات.","، فمتخمنش معناها."),
 ("R44",5,12,"، وهنسجل الفرق ده في التحذيرات لأن القائمة مش بترقمهم.","، والفرق ده خد بالك منه لأن القائمة مش بترقمهم."),
 ("R44",6,7,"، ودي حاجة نسجلها في التحذيرات: النص",": النص"),
 ("R47",3,6,"، والاتنين مسجلين في ال warnings ومش هنختار واحد منهم من دماغنا.","، ومش هنختار واحد منهم من دماغنا، فاذكر الاتنين في الامتحان."),
 ("R51",9,5,"، وهنشوف في ال warnings إن فيه فرق بسيط","، وفيه فرق بسيط"),
 ("R55",5,4,"، وهنرجع للنقطة دي في ال warnings، لأن ال TSH معروف إنه بيتفرز من ال anterior pituitary.","، وده غلط: ال TSH بيتفرز من ال anterior pituitary."),
 ("R62",5,7,"، وده مسجّل في ال warnings.","."),
 ("R62",8,5,"، والاتنين مسجّلين في ال warnings.","، فخد بالك من الفرق."),
 ("R62",12,7,"، وده التفصيل اللي في ال warnings: السطر بيوصف",": السطر بيوصف"),
 ("R62",14,6,"، وده مسجّل في ال warnings.","."),
 ("R67",2,8,"، وأنا مسجلها في الـ warnings.","."),
 ("R67",4,8," أنا مسجل النقطة دي في الـ warnings.",""),
 ("R67",5,12," النقطة دي مسجلها في الـ warnings، ولو جاتلك"," ولو جاتلك"),
 ("R67",6,6,"، وأنا مسجله في الـ warnings.","."),
 ("R68",4,10,"، وهنشوفها في ال warnings.","، والصح إن ال columnar epithelial layer هي الداخلية وال myoepithelial هي الخارجية."),
 ("Z65",6,5,"، وهنرجع للنقطة دي في ال warnings لأنها تستاهل تسأل فيها الدكتور.","، ودي تستاهل تسأل فيها الدكتور."),
]

def main():
    apply = '--apply' in sys.argv
    files = {}
    problems = []
    for lid, si, ti, old, new in EDITS:
        p = f'data/explain/{lid}.json'
        if p not in files:
            files[p] = json.load(open(p, encoding='utf-8'))
        try:
            turn = files[p]['sections'][si-1]['turns'][ti]
        except Exception:
            problems.append(f"{lid} s{si} t{ti}: no such turn"); continue
        tx = turn.get('text') or ''
        if tx.count(old) != 1:
            problems.append(f"{lid} s{si} t{ti}: substring found {tx.count(old)} times")
            continue
        turn['text'] = tx.replace(old, new)
    print(f"edits: {len(EDITS)} | problems: {len(problems)}")
    for x in problems: print("  REFUSED", x)
    if problems:
        return 1
    if apply:
        for p, d in files.items():
            json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print("written:", len(files), "files")
    return 0

sys.exit(main())
