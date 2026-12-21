"""
Matching is a Strategy. Today: exact / reference rules. Later: add an ML strategy that extends
MatchingStrategy and returns confidence < 1.0. Nothing else changes.
Pure Python, no Django.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal


@dataclass(frozen=True)
class Entry:
    reference: str
    amount: Decimal
    key: str = ""          # lets the caller find its own record again after matching


@dataclass(frozen=True)
class MatchResult:
    left: Entry
    right: Entry
    confidence: float
    strategy: str


@dataclass
class MatchOutcome:
    matches: list = field(default_factory=list)
    unmatched_left: list = field(default_factory=list)
    unmatched_right: list = field(default_factory=list)


class MatchingStrategy(ABC):
    name: str

    @abstractmethod
    def match(self, left: list, right: list) -> MatchOutcome:
        """left = our records, right = provider records."""
