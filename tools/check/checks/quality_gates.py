"""Hard/soft gates and Assure Coverage mechanical checks."""

from __future__ import annotations

import re
from pathlib import Path

from ..models import Failure
from ..parse import decision_markdown_paths, parse_front_matter
from .spec_test_coverage import (
    _clause_is_exempt,
    _clause_sections,
    _decision_slug,
    _norm_spec_tag,
    _quality_entries_requiring_tests,
    _truthy_false,
)

_RELATED_ANCHOR = re.compile(
    r"(?P<slug>[A-Za-z0-9._/-]+)#(?P<clause>[Dd]\d+)\b"
)


def _gate_value(fm: dict[str, str]) -> str:
    raw = (fm.get("gate") or "hard").strip().lower()
    if raw in {"hard", "soft"}:
        return raw
    return "invalid"


def _collect_related_spec_anchors(root: Path) -> set[str]:
    """Normalize slug#Dn anchors from draft|active unit/integration guarantees."""
    anchors: set[str] = set()
    for fm, _rel in _quality_entries_requiring_tests(root):
        raw = fm.get("related_specs") or ""
        for match in _RELATED_ANCHOR.finditer(raw):
            anchors.add(
                _norm_spec_tag(f"{match.group('slug')}#{match.group('clause')}")
            )
    return anchors


def _decision_clause_set(root: Path) -> dict[str, set[str]]:
    """slug -> set of Dn present as headings."""
    out: dict[str, set[str]] = {}
    for path in decision_markdown_paths(root):
        if path.name == "README.md" or "_template" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        slug = _decision_slug(path)
        clauses = {c for c, _ in _clause_sections(text)}
        if clauses:
            out[slug] = clauses
    return out


def check_quality_hard_gate(root: Path) -> list[Failure]:
    """hard (default) guarantees cannot set test_required: false."""
    failures: list[Failure] = []
    for fm, rel in _quality_entries_requiring_tests(root):
        gate = _gate_value(fm)
        if gate == "invalid":
            failures.append(
                Failure(
                    code="QUALITY_GATE_INVALID",
                    path=rel,
                    message=(
                        f"{rel}: `gate` must be `hard` or `soft` "
                        f"(got {fm.get('gate')!r}; omit for hard)"
                    ),
                )
            )
            continue

        raw_required = fm.get("test_required", "true")
        exempt = _truthy_false(raw_required) or raw_required.strip().lower() == "exempt"
        if gate == "hard" and exempt:
            failures.append(
                Failure(
                    code="QUALITY_HARD_EXEMPT",
                    path=rel,
                    message=(
                        f"{rel}: `gate: hard` (default) cannot use "
                        f"`test_required: false` — use `gate: soft` if "
                        f"exclusion is intentional "
                        f"(see agents/policy/guarantee-gates.md)"
                    ),
                )
            )
    return failures


def check_quality_related_specs(root: Path) -> list[Failure]:
    """related_specs anchors must point at existing decision clauses."""
    failures: list[Failure] = []
    clause_map = _decision_clause_set(root)
    for fm, rel in _quality_entries_requiring_tests(root):
        raw = fm.get("related_specs") or ""
        if not raw.strip() or raw.strip() in {"[]", "—", "-", "none", "null"}:
            continue
        for match in _RELATED_ANCHOR.finditer(raw):
            slug = match.group("slug")
            clause = f"D{match.group('clause')[1:]}"
            anchor = _norm_spec_tag(f"{slug}#{clause}")
            clauses = clause_map.get(slug)
            if clauses is None:
                failures.append(
                    Failure(
                        code="QUALITY_RELATED_SPEC_BAD",
                        path=rel,
                        message=(
                            f"{rel}: related_specs `{anchor}` — "
                            f"no decisions file with slug `{slug}`"
                        ),
                    )
                )
            elif clause not in clauses:
                failures.append(
                    Failure(
                        code="QUALITY_RELATED_SPEC_BAD",
                        path=rel,
                        message=(
                            f"{rel}: related_specs `{anchor}` — "
                            f"`{slug}` has no heading `{clause}`"
                        ),
                    )
                )
    return failures


def check_spec_quality_coverage(root: Path) -> list[Failure]:
    """Each decision Dn must appear in some quality related_specs (Assure Coverage)."""
    failures: list[Failure] = []
    covered = _collect_related_spec_anchors(root)

    for path in decision_markdown_paths(root):
        if path.name == "README.md" or "_template" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        fm = parse_front_matter(text) or {}
        if fm.get("maturity") not in {"draft", "stable", "confirmed"}:
            continue
        slug = _decision_slug(path)
        rel = path.relative_to(root).as_posix()

        file_exempt = fm.get("spec_tests", "required").strip().lower() == "exempt"
        if file_exempt:
            # Same exempt as test coverage (reason checked elsewhere)
            continue

        for clause, body in _clause_sections(text):
            exempt, _reason = _clause_is_exempt(body)
            if exempt:
                continue
            anchor = _norm_spec_tag(f"{slug}#{clause}")
            if anchor not in covered:
                maturity = fm.get("maturity", "draft")
                failures.append(
                    Failure(
                        code="SPEC_QUALITY_COVER_MISSING",
                        path=rel,
                        message=(
                            f"{rel}: {maturity} decision clause `{slug}#{clause}` "
                            f"is not in any draft/active quality `related_specs` "
                            f"(Assure Coverage; exempt: `spec_test: exempt — 理由`)"
                        ),
                    )
                )
    return failures
