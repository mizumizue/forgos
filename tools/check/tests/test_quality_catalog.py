from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.check import run_checks


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


class QualityCatalogTests(unittest.TestCase):
    def test_orphan_file_not_in_catalog(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root / "quality" / "unit" / "catalog.md",
                "# unit\n\n## 索引\n\n（保証なし）\n",
            )
            _write(
                root / "quality" / "integration" / "catalog.md",
                "# integration\n\n## 索引\n\n（保証なし）\n",
            )
            _write(
                root / "quality" / "unit" / "requirements" / "x.md",
                "---\nlayer: unit\nstatus: draft\nid: unit-x\n---\n\n# X\n",
            )
            result = run_checks(root, skip_spec_tests=True)
            self.assertFalse(result.ok)
            self.assertTrue(
                any(f.code == "QUALITY_CATALOG_ORPHAN_FILE" for f in result.failures)
            )

    def test_catalog_synced(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root / "quality" / "unit" / "requirements" / "x.md",
                "---\nlayer: unit\nstatus: active\nid: unit-x\ngate: hard\n---\n\n"
                "# タイトル必須\n",
            )
            _write(
                root / "quality" / "unit" / "catalog.md",
                "# unit\n\n## 索引\n\n- タイトル必須\n\n---\n\n"
                "## タイトル必須（active）\n\n"
                "- id: `unit-x`\n"
                "- 文書: [requirements/x.md](./requirements/x.md)\n"
                "- related_specs: —\n"
                "- 保証する内容:\n"
                "  - 空なら拒否\n",
            )
            _write(
                root / "quality" / "integration" / "catalog.md",
                "# integration\n\n## 索引\n\n（保証なし）\n",
            )
            result = run_checks(root, skip_spec_tests=True)
            catalog_fails = [
                f
                for f in result.failures
                if f.code.startswith("QUALITY_CATALOG_")
            ]
            self.assertEqual(catalog_fails, [])
