"""Repair the links of a plan: names the model varied ("sala reservada" for "reserva de la sala") and circles."""

from src.names import _hits, _key


def link_names(plan):
    """A copy of the plan. A name with no match, or with a tie between tasks, stays as it was."""
    names = [t["name"] for t in plan["tasks"]]
    known = {_key(n) for n in names}

    def find(name, own):
        if _key(name) in known:
            return name
        ranked = sorted(((_hits(name, n) + _hits(n, name), n) for n in names if n != own), reverse=True)
        tie = len(ranked) > 1 and ranked[0][0] == ranked[1][0]
        return ranked[0][1] if ranked and ranked[0][0] > 0 and not tie else name

    return {**plan, "tasks": [{**t, "depends_on": [{**d, "task": find(d["task"], t["name"])} for d in t["depends_on"]]}
                              for t in plan["tasks"]]}


def drop_circles(plan):
    """A copy without impossible circles. In each circle, the link to a task named later (or to itself) goes."""
    place = {_key(t["name"]): i for i, t in enumerate(plan["tasks"])}
    after = [[place.get(_key(d["task"])) for d in t["depends_on"]] for t in plan["tasks"]]

    def reaches(start, goal):
        seen, pending = set(), [start]
        while pending:
            i = pending.pop()
            if i == goal:
                return True
            if i is not None and i not in seen:
                seen.add(i)
                pending += after[i]
        return False

    return {**plan, "tasks": [{**t, "depends_on": [d for d, j in zip(t["depends_on"], after[i])
                                                   if j is None or j < i or not reaches(j, i)]}
                              for i, t in enumerate(plan["tasks"])]}


def repair(plan):
    return drop_circles(link_names(plan))
