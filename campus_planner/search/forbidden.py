from campus_planner.models import Course, TimeSlot

def hits_forbidden(
    courses: list[Course],
    forbidden_slots: list[TimeSlot],
) -> list[TimeSlot]:
    forbidden_set = set(forbidden_slots)
    seen: set[TimeSlot] = set()
    hits: list[TimeSlot] = []

    for course in courses:
        for slot in course.time_slots:
            if slot in forbidden_set and slot not in seen:
                seen.add(slot)
                hits.append(slot)
    return hits