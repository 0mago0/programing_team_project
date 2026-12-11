def compare_solutions(run_a, run_b):
    set_a = {frozenset(c.course_id for c in sched) for sched in run_a}
    set_b = {frozenset(c.course_id for c in sched) for sched in run_b}
    return len(run_a) == len(run_b) and set_a == set_b
