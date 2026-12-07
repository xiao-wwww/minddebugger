"""Candidate counterevidence policy, evaluated before promotion to production."""

from backend.engine import information


def challenge_question(prior, pool, seen, leader):
    """Prefer a fresh experiment that isolates a previously confounded deviation."""

    def signature(q):
        predictions = q["predictions"]
        return {m for m in prior if predictions[m] != predictions["H00"]}

    past = [signature(q) for q in pool if q["spec"]["family"] in seen]

    def rank(q):
        affected = signature(q)
        # If the leader's deviation is silent, a second misconception can
        # contradict its prediction without being masked by the first one.
        isolated = affected - {leader} if leader not in affected else set()
        new = [
            m
            for m in isolated
            if not any(m in sig and leader not in sig for sig in past)
        ]
        confounded = sum(any(m in sig and leader in sig for sig in past) for m in new)
        novelty = min((len(affected ^ sig) for sig in past), default=0)
        gain = information(prior, q)
        return (
            -confounded,
            -len(new),
            -novelty,
            -round(gain, 12),
            len(q["source"]),
            q["id"],
        )

    fresh = [
        q
        for q in pool
        if q["spec"]["family"] not in seen and information(prior, q) > 1e-12
    ]
    if fresh:
        question = min(fresh, key=rank)
        return question, information(prior, question)
    return None
