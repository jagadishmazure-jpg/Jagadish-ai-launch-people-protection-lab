"""People-protection checks. Screening heuristics only -- not legal advice.

- Selection rates by group with the four-fifths (80%) rule as a screening
  flag: a ratio below 0.80 prompts investigation; it neither proves nor
  disproves discrimination, and small samples make ratios unstable.
- Notice, human review, and an appeal path are gates, not decorations.
- An adverse action needs specific principal reasons, not "the model said so".
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Notice:
    ai_use_disclosed: bool = False
    purpose_stated: bool = False
    data_used_stated: bool = False
    human_contact_given: bool = False
    plain_language: bool = False

@dataclass(frozen=True)
class HumanReview:
    reviewer_named: bool = False
    can_override: bool = False
    before_decision_takes_effect: bool = False
    time_and_training: bool = False
    sees_underlying_data: bool = False

@dataclass(frozen=True)
class AppealPath:
    channel_given: bool = False
    deadline_stated: bool = False
    independent_reviewer: bool = False
    no_retaliation_stated: bool = False
    response_time_stated: bool = False

GENERIC_REASONS = {"model score", "algorithm decision", "system decision", "not a fit", "other", "score too low"}

def selection_rate(selected: int, total: int) -> float:
    if total <= 0: raise ValueError("total must be positive")
    if selected < 0 or selected > total: raise ValueError("selected must be between 0 and total")
    return selected / total

def four_fifths(groups: dict, min_sample: int = 30) -> dict:
    """groups: name -> (selected, total). Ratio = group rate / highest rate."""
    if not groups: raise ValueError("at least one group is required")
    rates = {name: selection_rate(s, t) for name, (s, t) in groups.items()}
    highest = max(rates.values())
    ratios, flagged, small = {}, [], []
    for name, rate in rates.items():
        ratio = 1.0 if highest == 0 else rate / highest
        ratios[name] = round(ratio, 4)
        if ratio < 0.80: flagged.append(name)
        if groups[name][1] < min_sample: small.append(name)
    return {"rates": {k: round(v, 4) for k, v in rates.items()}, "highest_rate": round(highest, 4),
            "ratios": ratios, "flagged_groups": flagged, "small_sample_groups": small,
            "passes_screen": not flagged}

def _completeness(obj, labels: dict) -> dict:
    missing = [label for field, label in labels.items() if not getattr(obj, field)]
    total = len(labels)
    return {"complete": not missing, "missing": missing,
            "score": round((total - len(missing)) / total, 4)}

def notice_check(notice: Notice) -> dict:
    return _completeness(notice, {
        "ai_use_disclosed": "AI use is disclosed",
        "purpose_stated": "purpose of the AI use is stated",
        "data_used_stated": "data used is stated",
        "human_contact_given": "a human contact is given",
        "plain_language": "notice is in plain language"})

def human_review_gate(review: HumanReview) -> dict:
    result = _completeness(review, {
        "reviewer_named": "a reviewer is named",
        "can_override": "reviewer can override the AI output",
        "before_decision_takes_effect": "review happens before the decision takes effect",
        "time_and_training": "reviewer has time and training",
        "sees_underlying_data": "reviewer sees the underlying data"})
    # A reviewer who cannot override is a rubber stamp, whatever else is true.
    result["effective"] = bool(review.reviewer_named and review.can_override
                               and review.before_decision_takes_effect)
    return result

def appeal_path_gate(appeal: AppealPath) -> dict:
    result = _completeness(appeal, {
        "channel_given": "appeal channel is given",
        "deadline_stated": "appeal deadline is stated",
        "independent_reviewer": "appeal reviewer is independent of the first decision",
        "no_retaliation_stated": "no-retaliation is stated",
        "response_time_stated": "response time is stated"})
    result["usable"] = bool(appeal.channel_given and appeal.independent_reviewer)
    return result

def adverse_action_reasons(reasons, data_sources_disclosed: bool = False,
                           correction_path_given: bool = False) -> dict:
    cleaned = [r.strip() for r in reasons if r and r.strip()]
    specific = [r for r in cleaned if r.lower() not in GENERIC_REASONS and len(r) >= 12]
    issues = []
    if not cleaned: issues.append("no reasons given for the adverse action")
    if cleaned and not specific: issues.append("reasons are generic, not specific principal reasons")
    if 0 < len(specific) < 2: issues.append("fewer than two specific principal reasons given")
    if not data_sources_disclosed: issues.append("data sources behind the decision are not disclosed")
    if not correction_path_given: issues.append("no path to correct wrong data is given")
    return {"complete": not issues, "issues": issues, "specific_reasons": specific}

def people_protection_gate(fairness, notice, review, appeal, reasons=None,
                           high_impact: bool = True) -> dict:
    """READY / REVIEW / PAUSE for a decision affecting people."""
    pause_reasons, review_reasons = [], []
    if not fairness["passes_screen"]:
        msg = f"four-fifths screen flagged: {', '.join(fairness['flagged_groups'])}"
        # A flagged screen with no effective human review or usable appeal pauses.
        if not review["effective"] or not appeal["usable"]:
            pause_reasons.append(msg + " with no effective human review / usable appeal")
        else:
            review_reasons.append(msg + " -- investigate before expanding use")
    if fairness["small_sample_groups"]:
        review_reasons.append("small samples make selection ratios unstable: "
                              + ", ".join(fairness["small_sample_groups"]))
    if high_impact and not notice["complete"]:
        pause_reasons.append("high-impact use without a complete AI notice")
    elif not notice["complete"]:
        review_reasons.append("AI notice is incomplete")
    if high_impact and not review["effective"]:
        pause_reasons.append("high-impact use without effective human review")
    if high_impact and not appeal["usable"]:
        pause_reasons.append("high-impact use without a usable appeal path")
    if reasons is not None and not reasons["complete"]:
        pause_reasons.append("adverse-action reasons are incomplete")
    verdict = "PAUSE" if pause_reasons else "REVIEW" if review_reasons else "READY"
    return {"verdict": verdict, "pause_reasons": pause_reasons, "review_reasons": review_reasons}
