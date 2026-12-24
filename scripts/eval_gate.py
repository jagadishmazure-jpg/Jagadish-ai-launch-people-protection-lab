import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from peoplelab.core import *
from peoplelab import fixtures as f
checks = []
def check(name, ok, detail=""):
    checks.append(ok); print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")

fair = four_fifths(f.FLAGGED_GROUPS)
check("four-fifths-flags-0.625-ratio", fair["ratios"]["Group B"] == 0.625 and fair["flagged_groups"] == ["Group B"], fair["ratios"])
check("balanced-groups-pass-screen", four_fifths(f.BALANCED_GROUPS)["passes_screen"] is True)
check("exactly-0.80-passes", four_fifths({"A": (100, 100), "B": (80, 100)})["passes_screen"] is True)
check("rubber-stamp-review-not-effective", human_review_gate(f.RUBBER_STAMP)["effective"] is False)
check("no-appeal-not-usable", appeal_path_gate(f.NO_APPEAL)["usable"] is False)
check("generic-reason-incomplete", adverse_action_reasons(f.GENERIC)["complete"] is False)
check("specific-reasons-complete", adverse_action_reasons(f.GOOD_REASONS, True, True)["complete"] is True)
g = people_protection_gate(fair, notice_check(f.FULL_NOTICE), human_review_gate(f.RUBBER_STAMP), appeal_path_gate(f.NO_APPEAL))
check("flagged-without-controls-pauses", g["verdict"] == "PAUSE", g["verdict"])
print(f"evaluation gate: {'PASSED' if all(checks) else 'FAILED'} ({sum(checks)}/{len(checks)} checks)")
raise SystemExit(0 if all(checks) else 1)
