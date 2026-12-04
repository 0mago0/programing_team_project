from ..models import PERIOD_ORDER
from .types import ScheduleStats


def schedule_stats(courses, preferred_periods=(), favorites=()):
    days = {}
    outside = 0
    for c in courses:
        for s in c.time_slots:
            days.setdefault(s.day, set()).add(PERIOD_ORDER.index(s.period))
            if preferred_periods and s.period not in preferred_periods:
                outside += 1
    gaps = 0
    early = 0
    for busy in days.values():
        gaps += max(busy) - min(busy) + 1 - len(busy)
        if 0 in busy:
            early += 1
    ratio = 0
    fav = set(favorites)
    if fav:
        ratio = len(fav & {c.course_id for c in courses}) / len(fav)
    return ScheduleStats(len(days), gaps, early, outside, ratio)
