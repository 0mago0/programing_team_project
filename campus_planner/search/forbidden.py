def hits_forbidden(courses, forbidden_slots):
    hits = []
    for course in courses:
        for slot in course.time_slots:
            if slot in forbidden_slots and slot not in hits:
                hits.append(slot)
    return hits