from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.check import run_checks


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _empty_catalogs(root: Path) -> None:
    for layer in ("unit", "integration"):
        _write(
            root / "quality" / layer / "catalog.md",
            f"# {layer}\n\n## 索引\n\n（保証なし）\n",
        )


class QualityGatesTests(unittest.TestCase):
    def test_hard_cannot_exempt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _empty_catalogs(root)
            _write(
                root / "quality" / "unit" / "requirements" / "x.md",
                "---\nlayer: unit\nstatus: draft\nid: unit-x\ngate: hard\n"
                "test_required: false\ntest_exempt_reason: vibe\n---\n\n# X\n",
            )
            # Put in catalog so catalog check passes aside from hard
            _write(
                root / "quality" / "unit" / "catalog.md",
                "# unit\n\n## 索引\n\n- X\n\n---\n\n## X（draft）\n\n"
                "- id: `unit-x`\n"
                "- 文書: [requirements/x.md](./requirements/x.md)\n"
                "- 保証する内容:\n"
                "  - x\n",
            )
            result = run_checks(root, skip_spec_tests=True)
            self.assertTrue(any(f.code == "QUALITY_HARD_EXEMPT" for f in result.failures))

    def test_soft_can_exempt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root / "quality" / "unit" / "requirements" / "x.md",
                "---\nlayer: unit\nstatus: draft\nid: unit-x\ngate: soft\n"
                "test_required: false\ntest_exempt_reason: subjective tone\n---\n\n"
                "# Soft X\n",
            )
            _write(
                root / "quality" / "unit" / "catalog.md",
                "# unit\n\n## 索引\n\n- Soft X\n\n---\n\n## Soft X（draft）\n\n"
                "- id: `unit-x`\n"
                "- 文書: [requirements/x.md](./requirements/x.md)\n"
                "- 保証する内容:\n"
                "  - soft\n",
            )
            _write(
                root / "quality" / "integration" / "catalog.md",
                "# integration\n\n## 索引\n\n（保証なし）\n",
            )
            result = run_checks(root, skip_spec_tests=True)
            self.assertFalse(any(f.code == "QUALITY_HARD_EXEMPT" for f in result.failures))
            self.assertFalse(
                any(f.code.startswith("QUALITY_CATALOG_") for f in result.failures)
            )

    def test_related_spec_bad_slug(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root / "quality" / "unit" / "requirements" / "x.md",
                "---\nlayer: unit\nstatus: draft\nid: unit-x\n"
                "related_specs: missing-doc#D1\n---\n\n# X\n",
            )
            _write(
                root / "quality" / "unit" / "catalog.md",
                "# unit\n\n## 索引\n\n- X\n\n---\n\n## X（draft）\n\n"
                "- id: `unit-x`\n"
                "- 文書: [requirements/x.md](./requirements/x.md)\n"
                "- 保証する内容:\n"
                "  - x\n",
            )
            _write(
                root / "quality" / "integration" / "catalog.md",
                "# integration\n\n## 索引\n\n（保証なし）\n",
            )
            result = run_checks(root, skip_spec_tests=True)
            self.assertTrue(
                any(f.code == "QUALITY_RELATED_SPEC_BAD" for f in result.failures)
            )

    def test_spec_quality_cover_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _empty_catalogs(root)
            _write(
                root / "specs" / "L3" / "tasks" / "decisions" / "task-creation.md",
                "---\nlayer: L3\nkind: decisions\nmaturity: draft\n---\n\n"
                "# x\n\n## D1. Title\n\nMust reject.\n",
            )
            result = run_checks(root)
            self.assertTrue(
                any(f.code == "SPEC_QUALITY_COVER_MISSING" for f in result.failures)
            )
