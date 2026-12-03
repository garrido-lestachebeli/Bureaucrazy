import math

CASES_PER_DAY = 5
# Day 1 is two minutes. The clock is down to one minute on day 3 and about 40
# seconds on day 4. After that it sheds only a second or two a day and levels
# off near 12 seconds, short of the range where a decision is no longer possible.
_EARLY_LIMITS = {1: 120, 2: 90, 3: 60, 4: 40}
_LATE_FLOOR = 12
_LATE_SPAN = 28
_LATE_TAU = 18
# A stamp that arrives just after zero still counts, so the click is not lost in transit.
TIMER_GRACE_SECONDS = 2


def time_limit_for_day(day: int) -> int:
    day = max(int(day), 1)
    if day in _EARLY_LIMITS:
        return _EARLY_LIMITS[day]
    remaining = _LATE_SPAN * math.exp(-(day - 4) / _LATE_TAU)
    return max(_LATE_FLOOR, round(_LATE_FLOOR + remaining))
