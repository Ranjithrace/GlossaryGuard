from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Iterable


@dataclass(frozen=True)
class GlossaryEntry:
    source: str
    target: str


@dataclass(frozen=True)
class GlossaryFinding:
    source: str
    expected_target: str
    source_present: bool
    target_present: bool
    status: str

    def to_dict(self) -> dict:
        return asdict(self)


def _contains(text: str, term: str) -> bool:
    return term.casefold() in text.casefold()


def check_glossary(
    source_text: str,
    translated_text: str,
    glossary: Iterable[GlossaryEntry],
) -> list[GlossaryFinding]:
    """Check whether glossary targets appear when their source terms appear.

    This is deliberately deterministic: it does not try to judge translation quality.
    It answers one narrow question reliably: if a controlled source term is used,
    did the approved target term survive in the translation?
    """
    findings: list[GlossaryFinding] = []

    for entry in glossary:
        source_present = _contains(source_text, entry.source)
        target_present = _contains(translated_text, entry.target)

        if not source_present:
            status = "not_applicable"
        elif target_present:
            status = "pass"
        else:
            status = "missing_required_term"

        findings.append(
            GlossaryFinding(
                source=entry.source,
                expected_target=entry.target,
                source_present=source_present,
                target_present=target_present,
                status=status,
            )
        )

    return findings


def score_findings(findings: Iterable[GlossaryFinding]) -> tuple[int, int, float]:
    applicable = [f for f in findings if f.source_present]
    if not applicable:
        return 0, 0, 100.0

    passed = sum(1 for f in applicable if f.status == "pass")
    total = len(applicable)
    score = round((passed / total) * 100, 1)
    return passed, total, score
