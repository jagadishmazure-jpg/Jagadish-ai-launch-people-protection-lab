"""Fictional groups and controls. No real people or decisions."""
from .core import Notice, HumanReview, AppealPath

BALANCED_GROUPS = {"Group A": (80, 100), "Group B": (76, 100), "Group C": (72, 100)}
FLAGGED_GROUPS = {"Group A": (80, 100), "Group B": (50, 100)}
SMALL_GROUPS = {"Group A": (8, 10), "Group B": (5, 10)}
FULL_NOTICE = Notice(True, True, True, True, True)
NO_NOTICE = Notice()
REAL_REVIEW = HumanReview(True, True, True, True, True)
RUBBER_STAMP = HumanReview(reviewer_named=True, can_override=False,
                           before_decision_takes_effect=True, time_and_training=False,
                           sees_underlying_data=False)
FULL_APPEAL = AppealPath(True, True, True, True, True)
NO_APPEAL = AppealPath()
GOOD_REASONS = ["Required licence for the role was not on file",
                "Two years of directly relevant experience were not evidenced"]
GENERIC = ["model score"]
