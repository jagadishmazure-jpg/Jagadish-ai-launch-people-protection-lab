import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from peoplelab.core import *
from peoplelab import fixtures as f

def show(label, groups, notice, review, appeal, reasons=None):
    fair = four_fifths(groups)
    g = people_protection_gate(fair, notice_check(notice), human_review_gate(review),
                               appeal_path_gate(appeal), reasons)
    print(f"{label}: gate={g['verdict']} rates={fair['rates']} ratios={fair['ratios']} flagged={fair['flagged_groups']}")
    for r in g["pause_reasons"] + g["review_reasons"]: print(f"  - {r}")
    return g

def main():
    print("AI launch people protection lab (fictional, offline; not legal advice)")
    show("Balanced rates, full controls", f.BALANCED_GROUPS, f.FULL_NOTICE, f.REAL_REVIEW, f.FULL_APPEAL,
         adverse_action_reasons(f.GOOD_REASONS, True, True))
    show("Flagged rates, full controls", f.FLAGGED_GROUPS, f.FULL_NOTICE, f.REAL_REVIEW, f.FULL_APPEAL)
    show("Flagged rates, rubber stamp, no appeal", f.FLAGGED_GROUPS, f.FULL_NOTICE, f.RUBBER_STAMP, f.NO_APPEAL)
    show("No notice on a high-impact use", f.BALANCED_GROUPS, f.NO_NOTICE, f.REAL_REVIEW, f.FULL_APPEAL)
    show("Generic adverse-action reason", f.BALANCED_GROUPS, f.FULL_NOTICE, f.REAL_REVIEW, f.FULL_APPEAL,
         adverse_action_reasons(f.GENERIC))
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
