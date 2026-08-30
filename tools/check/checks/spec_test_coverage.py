from __future__ import annotations

import re
from pathlib import Path

from ..models import Failure
from ..parse import decision_markdown_paths, parse_front_matter

# ### D1. / ## D1
_CLAUSE_HEADING = re.compile(r"^#{2,3}\s*[Dd](\d+)\b[^\n]*\n?", re.MULTILINE)

_SPEC_TAG = re.compile(r"spec:([A-Za-z0-9._/-]+#[Dd]\d+)")
_QUALITY_TAG = re.compile(r"quality:([A-Za-z0-9._-]+)")

# Clause body markers (until next D heading)
_CLAUSE_EXEMPT = re.compile(
    r"(?:^|\n)\s*(?:<!--\s*)?spec_test:\s*exempt"
    r"(?:\s*[—\-–]\s*(?P<reason>[^\n<]+))?(?:\s*-->)?",
    re.IGNORECASE,
)
_CLAUSE_EXEMPT_REASON_LINE = re.compile(
    r"(?:^|\n)\s*spec_test_reason:\s*(?P<reason>\S[^\n]*)",
    re.IGNORECASE,
)

_TEST_SUFFIXES = (
    ".test.ts",
    ".test.tsx",
    ".test.js",
    ".test.jsx",
    ".test.mjs",
    ".test.cjs",
    ".spec.ts",
    ".spec.tsx",
    ".spec.js",
    ".spec.jsx",
    "_test.py",
    "_test.go",
)


def _decision_slug(path: Path) -> str:
    return path.stem


def _clause_sections(text: str) -> list[tuple[str, str]]:
    """Return [(Dn, body_including_heading), ...] for each decision clause."""
    matches = list(_CLAUSE_HEADING.finditer(text))
    sections: list[tuple[str, str]] = []
    for i, match in enumerate(matches):
        clause = f"D{match.group(1)}"
        start = match.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        sections.append((clause, text[start:end]))
    return sections


def _clause_is_exempt(body: str) -> tuple[bool, str]:
    m = _CLAUSE_EXEMPT.search(body)
    if not m:
        return False, ""
    reason = (m.group("reason") or "").strip()
    if not reason:
        rm = _CLAUSE_EXEMPT_REASON_LINE.search(body)
        if rm:
            reason = rm.group("reason").strip()
    return True, reason


def _is_test_file(path: Path) -> bool:
    name = path.name
    if name.startswith("test_") and name.endswith(".py"):
        return True
    return any(name.endswith(suf) for suf in _TEST_SUFFIXES)


def _iter_test_files(root: Path) -> list[Path]:
    """Scan product/ and examples/ (starter demos before Bootstrap)."""
    files: list[Path] = []
    for base_name in ("product", "examples"):
        base = root / base_name
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if any(part.startswith(".") for part in path.parts):
                continue
            if "node_modules" in path.parts or "dist" in path.parts:
                continue
            if _is_test_file(path):
                files.append(path)
    return sorted(files)


def collect_spec_tags(root: Path) -> set[str]:
    tags: set[str] = set()
    for path in _iter_test_files(root):
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in _SPEC_TAG.finditer(text):
            tags.add(match.group(1))
    return tags


def collect_quality_tags(root: Path) -> set[str]:
    tags: set[str] = set()
    for path in _iter_test_files(root):
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in _QUALITY_TAG.finditer(text):
            tags.add(match.group(1))
    return tags


def _quality_entries_requiring_tests(root: Path) -> list[tuple[dict[str, str], str]]:
    """Return (front_matter, rel) for draft|active unit/integration guarantees."""
    found: list[tuple[dict[str, str], str]] = []
    for layer in ("unit", "integration"):
        base = root / "quality" / layer
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.md")):
            if path.name in {"README.md", "catalog.md"}:
                continue
            text = path.read_text(encoding="utf-8")
            fm = parse_front_matter(text) or {}
            if fm.get("status") not in {"draft", "active"}:
                continue
            found.append((fm, path.relative_to(root).as_posix()))
    return found


def _norm_spec_tag(tag: str) -> str:
    if "#" not in tag:
        return tag
    slug, _, clause = tag.partition("#")
    if not clause:
        return tag
    num = clause[1:] if clause[0] in "Dd" else clause
    return f"{slug}#D{num}"


def _truthy_false(value: str | None) -> bool:
    if value is None:
        return False
    return value.strip().lower() in {"false", "no", "0", "exempt"}


def check_spec_test_coverage(root: Path) -> list[Failure]:
    """Draft/stable decision clauses must have a matching spec: tag unless exempt."""
    failures: list[Failure] = []
    spec_tags_norm = {_norm_spec_tag(t) for t in collect_spec_tags(root)}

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
            reason = (fm.get("spec_tests_reason") or "").strip()
            if not reason:
                failures.append(
                    Failure(
                        code="SPEC_TEST_EXEMPT_NO_REASON",
                        path=rel,
                        message=(
                            f"{rel}: `spec_tests: exempt` requires "
                            f"`spec_tests_reason` (non-empty)"
                        ),
                    )
                )
            continue

        for clause, body in _clause_sections(text):
            exempt, reason = _clause_is_exempt(body)
            if exempt:
                if not reason:
                    failures.append(
                        Failure(
                            code="SPEC_TEST_EXEMPT_NO_REASON",
                            path=rel,
                            message=(
                                f"{rel}: `{slug}#{clause}` has "
                                f"`spec_test: exempt` but no reason "
                                f"(use `spec_test: exempt — 理由` or "
                                f"`spec_test_reason:`)"
                            ),
                        )
                    )
                continue

            anchor = f"{slug}#{clause}"
            if _norm_spec_tag(anchor) not in spec_tags_norm:
                maturity = fm.get("maturity", "draft")
                failures.append(
                    Failure(
                        code="SPEC_TEST_MISSING",
                        path=rel,
                        message=(
                            f"{rel}: {maturity} decision clause `{anchor}` has no "
                            f"product/ test tagged `spec:{anchor}` "
                            f"(exempt: `spec_test: exempt — 理由` / "
                            f"file `spec_tests: exempt`)"
                        ),
                    )
                )
    return failures


def check_quality_test_coverage(root: Path) -> list[Failure]:
    """Draft/active quality guarantees must have a matching quality: tag unless exempt."""
    failures: list[Failure] = []
    quality_tags = collect_quality_tags(root)
    for fm, rel in _quality_entries_requiring_tests(root):
        qid = fm.get("id")
        status = fm.get("status", "draft")
        if not qid:
            failures.append(
                Failure(
                    code="QUALITY_ID_MISSING",
                    path=rel,
                    message=(
                        f"{rel}: {status} guarantee requires front matter `id` "
                        f"(quality:<id> test tag)"
                    ),
                )
            )
            continue

        raw_required = fm.get("test_required", "true")
        if _truthy_false(raw_required) or raw_required.strip().lower() == "exempt":
            reason = (fm.get("test_exempt_reason") or "").strip()
            if not reason:
                failures.append(
                    Failure(
                        code="QUALITY_TEST_EXEMPT_NO_REASON",
                        path=rel,
                        message=(
                            f"{rel}: `test_required: false` (or exempt) requires "
                            f"`test_exempt_reason` (non-empty)"
                        ),
                    )
                )
            continue

        if qid not in quality_tags:
            failures.append(
                Failure(
                    code="QUALITY_TEST_MISSING",
                    path=rel,
                    message=(
                        f"{rel}: {status} guarantee `id: {qid}` has no product/ "
                        f"test tagged `quality:{qid}` "
                        f"(exempt: `test_required: false` + `test_exempt_reason`)"
                    ),
                )
            )
    return failures
