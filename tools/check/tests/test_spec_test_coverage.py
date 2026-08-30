from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.check import run_checks


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


class SpecTestCoverageTests(unittest.TestCase):
    def test_draft_clause_requires_spec_tag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root / "specs" / "L2" / "decisions" / "task-creation.md",
                "---\nlayer: L2\nkind: decisions\nmaturity: draft\n---\n\n"
                "# x\n\n## D1. Title\n\nMust reject.\n",
            )
            result = run_checks(root)
            self.assertFalse(result.ok)
            self.assertTrue(any(f.code == "SPEC_TEST_MISSING" for f in result.failures))

    def test_exempt_clause_with_reason(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root / "specs" / "L2" / "decisions" / "brand.md",
                "---\nlayer: L2\nkind: decisions\nmaturity: stable\n---\n\n"
                "# Brand\n\n## D1. Tone\n\n"
                "spec_test: exempt — 主観判断\n\nHuman tone.\n",
            )
            result = run_checks(root)
            self.assertTrue(result.ok, [f.message for f in result.failures])

    def test_tagged_test_satisfies_clause(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root / "specs" / "L2" / "decisions" / "task-creation.md",
                "---\nlayer: L2\nkind: decisions\nmaturity: stable\n---\n\n"
                "# x\n\n## D1. Title\n\nMust reject.\n",
            )
            _write(
                root / "product" / "a.test.ts",
                'it("タイトルが空のとき拒否 [spec:task-creation#D1] '
                '[quality:unit-task-title-required]", () => {})\n',
            )
            _write(
                root / "quality" / "unit" / "requirements" / "title.md",
                "---\nlayer: unit\nstatus: active\nid: unit-task-title-required\n"
                "gate: hard\nrelated_specs: task-creation#D1\n---\n\n"
                "# 空タイトル拒否\n",
            )
            _write(
                root / "quality" / "unit" / "catalog.md",
                "# unit\n\n## 索引\n\n- 空タイトル拒否\n\n---\n\n"
                "## 空タイトル拒否（active）\n\n"
                "- id: `unit-task-title-required`\n"
                "- 文書: [requirements/title.md](./requirements/title.md)\n"
                "- 保証する内容:\n"
                "  - 空なら拒否\n",
            )
            _write(
                root / "quality" / "integration" / "catalog.md",
                "# integration\n\n## 索引\n\n（保証なし）\n",
            )
            result = run_checks(root)
            self.assertTrue(result.ok, [f.message for f in result.failures])

    def test_draft_quality_requires_tag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "specs" / "L2" / "decisions").mkdir(parents=True)
            _write(
                root / "quality" / "unit" / "requirements" / "x.md",
                "---\nlayer: unit\nstage: requirements\naspect: functional\n"
                "status: draft\nid: unit-x\nrelated_specs: []\n---\n\n# X\n",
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
            result = run_checks(root)
            self.assertFalse(result.ok)
            self.assertTrue(
                any(f.code == "QUALITY_TEST_MISSING" for f in result.failures)
            )

    def test_skip_spec_tests(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root / "specs" / "L2" / "decisions" / "task-creation.md",
                "---\nlayer: L2\nkind: decisions\nmaturity: stable\n---\n\n"
                "# x\n\n## D1. Title\n\nMust reject.\n",
            )
            result = run_checks(root, skip_spec_tests=True)
            self.assertTrue(result.ok)


if __name__ == "__main__":
    unittest.main()
