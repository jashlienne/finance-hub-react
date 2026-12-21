from .base import MatchOutcome


class MatchingPipeline:
    """Runs strategies in order; each one only sees what the previous ones could not match."""

    def __init__(self, strategies):
        self._strategies = list(strategies)

    def run(self, left, right) -> MatchOutcome:
        total = MatchOutcome(unmatched_left=list(left), unmatched_right=list(right))
        for strategy in self._strategies:
            step = strategy.match(total.unmatched_left, total.unmatched_right)
            total.matches.extend(step.matches)
            total.unmatched_left = step.unmatched_left
            total.unmatched_right = step.unmatched_right
        return total
