from .base import MatchOutcome, MatchResult, MatchingStrategy


class ExactReferenceMatcher(MatchingStrategy):
    """Same reference and same amount -> confidence 1.0. Everything else is left for the next strategy."""

    name = "exact_reference"

    def match(self, left, right):
        outcome = MatchOutcome()
        remaining = {}
        for entry in right:
            remaining.setdefault(entry.reference, []).append(entry)
        for entry in left:
            candidates = remaining.get(entry.reference, [])
            hit = next((c for c in candidates if c.amount == entry.amount), None)
            if hit is None:
                outcome.unmatched_left.append(entry)
                continue
            candidates.remove(hit)
            outcome.matches.append(MatchResult(entry, hit, 1.0, self.name))
        for leftovers in remaining.values():
            outcome.unmatched_right.extend(leftovers)
        return outcome


class ReferenceOnlyMatcher(MatchingStrategy):
    """
    Same reference, any amount. The amount difference is judged later by the provider's rule
    (a TNG amount mismatch or a Lalamove surcharge is still a match worth showing, not a missing record).
    """

    name = "reference_only"

    def match(self, left, right):
        outcome = MatchOutcome()
        remaining = {}
        for entry in right:
            remaining.setdefault(entry.reference, []).append(entry)
        for entry in left:
            candidates = remaining.get(entry.reference, [])
            if not candidates:
                outcome.unmatched_left.append(entry)
                continue
            outcome.matches.append(MatchResult(entry, candidates.pop(0), 1.0, self.name))
        for leftovers in remaining.values():
            outcome.unmatched_right.extend(leftovers)
        return outcome
