"""Catalog ↔ guarantee file consistency (Assure step 2, mechanical)."""

from __future__ import annotations

import re
from pathlib import Path

from ..models import Failure
from ..parse import parse_front_matter

_SECTION = re.compile(
    r"^##\s+(?P<title>.+?)\s*(?:（(?P<status>draft|active|retired)）)?\s*$",
    re.MULTILINE,
)
_ID_LINE = re.compile(r"^-\s*id:\s*`?(?P<id>[A-Za-z0-9._-]+)`?\s*$", re.MULTILINE)
_DOC_LINK = re.compile(
    r"^-\s*文書:\s*\[.*?\]\((?P<link>[^)]+)\)\s*$",
    re.MULTILINE,
)
_GUARANTEE_BLOCK = re.compile(
    r"^-\s*保証する内容:\s*\n(?P<body>(?:^[ \t]*-.+\n?)+)",
    re.MULTILINE,
)
_H1 = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)


def _layer_dirs(root: Path) -> list[tuple[str, Path]]:
    out: list[tuple[str, Path]] = []
    for layer in ("unit", "integration"):
        base = root / "quality" / layer
        if base.is_dir():
            out.append((layer, base))
    return out


def _guarantee_files(base: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(base.rglob("*.md")):
        if path.name in {"README.md", "catalog.md"}:
            continue
        files.append(path)
    return files


def _parse_catalog_entries(catalog_text: str) -> list[dict[str, str]]:
    """Return entries with title, id, link, has_guarantee_body."""
    # Skip index section: find first ## after 索引 separator, or all ## except 索引
    entries: list[dict[str, str]] = []
    matches = list(_SECTION.finditer(catalog_text))
    for i, match in enumerate(matches):
        title = match.group("title").strip()
        if title == "索引":
            continue
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(catalog_text)
        body = catalog_text[start:end]
        id_m = _ID_LINE.search(body)
        doc_m = _DOC_LINK.search(body)
        g_m = _GUARANTEE_BLOCK.search(body)
        entries.append(
            {
                "title": title,
                "status": (match.group("status") or "").strip(),
                "id": (id_m.group("id") if id_m else "").strip(),
                "link": (doc_m.group("link") if doc_m else "").strip(),
                "has_guarantee": bool(
                    g_m and any(line.strip().startswith("-") for line in (g_m.group("body") or "").splitlines())
                ),
            }
        )
    return entries


def _file_h1(text: str) -> str:
    m = _H1.search(text)
    return m.group(1).strip() if m else ""


def check_quality_catalog(root: Path) -> list[Failure]:
    failures: list[Failure] = []
    for layer, base in _layer_dirs(root):
        catalog_path = base / "catalog.md"
        rel_catalog = catalog_path.relative_to(root).as_posix()
        if not catalog_path.is_file():
            failures.append(
                Failure(
                    code="QUALITY_CATALOG_MISSING",
                    path=rel_catalog,
                    message=f"{rel_catalog}: quality/{layer}/catalog.md is required",
                )
            )
            continue

        catalog_text = catalog_path.read_text(encoding="utf-8")
        entries = _parse_catalog_entries(catalog_text)
        catalog_ids: set[str] = set()
        catalog_links: dict[str, str] = {}

        for entry in entries:
            eid = entry["id"]
            if not eid:
                failures.append(
                    Failure(
                        code="QUALITY_CATALOG_ID_MISSING",
                        path=rel_catalog,
                        message=(
                            f"{rel_catalog}: catalog section "
                            f"「{entry['title']}」 needs `- id: ...`"
                        ),
                    )
                )
            else:
                if eid in catalog_ids:
                    failures.append(
                        Failure(
                            code="QUALITY_CATALOG_ID_DUP",
                            path=rel_catalog,
                            message=f"{rel_catalog}: duplicate catalog id `{eid}`",
                        )
                    )
                catalog_ids.add(eid)

            if not entry["has_guarantee"]:
                failures.append(
                    Failure(
                        code="QUALITY_CATALOG_BODY_MISSING",
                        path=rel_catalog,
                        message=(
                            f"{rel_catalog}: catalog section "
                            f"「{entry['title']}」 needs `- 保証する内容:` with bullets"
                        ),
                    )
                )

            link = entry["link"]
            if not link:
                failures.append(
                    Failure(
                        code="QUALITY_CATALOG_DOC_MISSING",
                        path=rel_catalog,
                        message=(
                            f"{rel_catalog}: catalog section "
                            f"「{entry['title']}」 needs `- 文書: [..](..)`"
                        ),
                    )
                )
                continue

            # Resolve relative to catalog file
            target = (catalog_path.parent / link).resolve()
            try:
                target.relative_to(root.resolve())
            except ValueError:
                failures.append(
                    Failure(
                        code="QUALITY_CATALOG_DOC_BAD",
                        path=rel_catalog,
                        message=f"{rel_catalog}: document link escapes repo: {link}",
                    )
                )
                continue

            if not target.is_file():
                failures.append(
                    Failure(
                        code="QUALITY_CATALOG_DOC_BAD",
                        path=rel_catalog,
                        message=(
                            f"{rel_catalog}: catalog 「{entry['title']}」 "
                            f"points to missing file `{link}`"
                        ),
                    )
                )
                continue

            catalog_links[eid or link] = link
            text = target.read_text(encoding="utf-8")
            fm = parse_front_matter(text) or {}
            file_id = (fm.get("id") or "").strip()
            if eid and file_id and eid != file_id:
                failures.append(
                    Failure(
                        code="QUALITY_CATALOG_ID_MISMATCH",
                        path=rel_catalog,
                        message=(
                            f"{rel_catalog}: catalog id `{eid}` != "
                            f"file id `{file_id}` ({link})"
                        ),
                    )
                )
            h1 = _file_h1(text)
            if h1 and entry["title"] and h1 != entry["title"]:
                failures.append(
                    Failure(
                        code="QUALITY_CATALOG_TITLE_MISMATCH",
                        path=rel_catalog,
                        message=(
                            f"{rel_catalog}: catalog title 「{entry['title']}」 "
                            f"!= file H1 「{h1}」 ({link})"
                        ),
                    )
                )

        # File → catalog: draft|active guarantees must appear in catalog by id
        for path in _guarantee_files(base):
            rel = path.relative_to(root).as_posix()
            text = path.read_text(encoding="utf-8")
            fm = parse_front_matter(text) or {}
            if fm.get("status") not in {"draft", "active"}:
                continue
            qid = (fm.get("id") or "").strip()
            if not qid:
                continue  # QUALITY_ID_MISSING handled elsewhere
            if qid not in catalog_ids:
                failures.append(
                    Failure(
                        code="QUALITY_CATALOG_ORPHAN_FILE",
                        path=rel,
                        message=(
                            f"{rel}: {fm.get('status')} guarantee `id: {qid}` "
                            f"is not listed in quality/{layer}/catalog.md"
                        ),
                    )
                )

    return failures
