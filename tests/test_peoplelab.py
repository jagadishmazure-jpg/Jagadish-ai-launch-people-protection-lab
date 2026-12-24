import pytest
from peoplelab.core import *
from peoplelab import fixtures as f

def test_selection_rate(): assert selection_rate(80, 100) == 0.8
def test_selection_rate_zero_total_raises():
    with pytest.raises(ValueError): selection_rate(0, 0)
def test_selection_rate_over_total_raises():
    with pytest.raises(ValueError): selection_rate(11, 10)
def test_four_fifths_balanced_passes():
    r = four_fifths(f.BALANCED_GROUPS)
    assert r["passes_screen"] and r["flagged_groups"] == []
def test_four_fifths_flagged_ratio_math():
    r = four_fifths(f.FLAGGED_GROUPS)
    assert r["rates"] == {"Group A": 0.8, "Group B": 0.5}
    assert r["ratios"]["Group B"] == 0.625 and r["flagged_groups"] == ["Group B"]
def test_four_fifths_boundary_080_passes():
    assert four_fifths({"A": (100, 100), "B": (80, 100)})["passes_screen"]
def test_four_fifths_just_below_boundary_flags():
    assert four_fifths({"A": (100, 100), "B": (79, 100)})["flagged_groups"] == ["B"]
def test_four_fifths_small_sample_warned():
    assert set(four_fifths(f.SMALL_GROUPS)["small_sample_groups"]) == {"Group A", "Group B"}
def test_four_fifths_all_zero_no_flag():
    r = four_fifths({"A": (0, 50), "B": (0, 50)})
    assert r["passes_screen"] and r["ratios"] == {"A": 1.0, "B": 1.0}
def test_four_fifths_empty_raises():
    with pytest.raises(ValueError): four_fifths({})
def test_notice_complete_and_missing():
    assert notice_check(f.FULL_NOTICE)["complete"]
    r = notice_check(f.NO_NOTICE)
    assert not r["complete"] and len(r["missing"]) == 5 and r["score"] == 0.0
def test_human_review_effective(): assert human_review_gate(f.REAL_REVIEW)["effective"]
def test_rubber_stamp_not_effective(): assert not human_review_gate(f.RUBBER_STAMP)["effective"]
def test_review_after_effect_not_effective():
    r = human_review_gate(HumanReview(True, True, False, True, True))
    assert not r["effective"]
def test_appeal_usable_and_unusable():
    assert appeal_path_gate(f.FULL_APPEAL)["usable"]
    assert not appeal_path_gate(f.NO_APPEAL)["usable"]
def test_appeal_same_reviewer_not_usable():
    assert not appeal_path_gate(AppealPath(channel_given=True, independent_reviewer=False))["usable"]
def test_good_reasons_complete():
    assert adverse_action_reasons(f.GOOD_REASONS, True, True)["complete"]
def test_generic_reason_incomplete():
    r = adverse_action_reasons(f.GENERIC, True, True)
    assert not r["complete"] and any("generic" in i for i in r["issues"])
def test_no_reasons_incomplete():
    assert any("no reasons" in i for i in adverse_action_reasons([])["issues"])
def test_single_specific_reason_incomplete():
    r = adverse_action_reasons([f.GOOD_REASONS[0]], True, True)
    assert not r["complete"]
def test_reasons_without_sources_or_correction_incomplete():
    r = adverse_action_reasons(f.GOOD_REASONS)
    assert len(r["issues"]) == 2
def _gate(groups, notice, review, appeal, reasons=None, high=True):
    return people_protection_gate(four_fifths(groups), notice_check(notice),
        human_review_gate(review), appeal_path_gate(appeal), reasons, high_impact=high)
def test_gate_ready():
    assert _gate(f.BALANCED_GROUPS, f.FULL_NOTICE, f.REAL_REVIEW, f.FULL_APPEAL,
                 adverse_action_reasons(f.GOOD_REASONS, True, True))["verdict"] == "READY"
def test_gate_flagged_with_controls_is_review():
    assert _gate(f.FLAGGED_GROUPS, f.FULL_NOTICE, f.REAL_REVIEW, f.FULL_APPEAL)["verdict"] == "REVIEW"
def test_gate_flagged_without_controls_pauses():
    assert _gate(f.FLAGGED_GROUPS, f.FULL_NOTICE, f.RUBBER_STAMP, f.NO_APPEAL)["verdict"] == "PAUSE"
def test_gate_no_notice_high_impact_pauses():
    assert _gate(f.BALANCED_GROUPS, f.NO_NOTICE, f.REAL_REVIEW, f.FULL_APPEAL)["verdict"] == "PAUSE"
def test_gate_incomplete_reasons_pause():
    assert _gate(f.BALANCED_GROUPS, f.FULL_NOTICE, f.REAL_REVIEW, f.FULL_APPEAL,
                 adverse_action_reasons(f.GENERIC))["verdict"] == "PAUSE"
