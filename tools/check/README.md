# Mechanical gates (ForgOS)

不変条件の機械チェック。Approve（Promote / maturity / 最終 `done`）はしない。

## 実行

リポジトリルートで:

```text
python -m tools.check
python -m tools.check --promoted <feature-slug>
python -m tools.check --skip-spec-tests
python -m unittest discover -s tools/check/tests
```

## チェック

| code | 内容 |
|------|------|
| `L23_IMPL_REF` | L2/L3 が `product/...` / `sandbox/...` パスを参照しない（L1 §2.5） |
| `DECISION_FRONT_MATTER` | decisions の `maturity` ∈ draft\|stable\|confirmed |
| `DONE_DRAFT_DECISION` | PBI `status: done` なのにリンク先決め事が `draft`（または欠落） |
| `PROMOTE_SOURCE_LEFTOVER` | `--promoted <slug>` 時に `specs/source/<slug>/` が残っている |
| `SPEC_TEST_MISSING` | draft/stable/confirmed 決め事の `D<n>` に `spec:` タグ付きテストが無い |
| `SPEC_TEST_EXEMPT_NO_REASON` | 除外指定があるのに理由が空 |
| `QUALITY_TEST_MISSING` | draft/active 保証の `id` に `quality:` タグ付きテストが無い |
| `QUALITY_TEST_EXEMPT_NO_REASON` | `test_required: false` なのに理由が空 |
| `QUALITY_ID_MISSING` | draft/active 保証に `id` が無い |
| `QUALITY_HARD_EXEMPT` | `gate: hard`（既定）なのに `test_required: false` |
| `QUALITY_GATE_INVALID` | `gate` が hard/soft 以外 |
| `QUALITY_RELATED_SPEC_BAD` | `related_specs` の `slug#Dn` が実在しない |
| `SPEC_QUALITY_COVER_MISSING` | 決め事 `Dn` がどの保証の `related_specs` にも無い（Assure Coverage） |
| `QUALITY_CATALOG_*` | unit/integration の catalog↔ファイル・id・保証内容・H1（Assure Catalog） |

Hard/Soft・Coverage の正本: `agents/policy/guarantee-gates.md`。

## 仕様↔テスト リンター

- テスト探索: `product/` と `examples/`（Bootstrap 前のデモ）
- **draft も含む**。除外は理由必須（`agents/policy/test-description.md`）
- `--skip-spec-tests` はタグ欠落と `SPEC_QUALITY_COVER_MISSING` をスキップ（catalog / Hard は常時）

**決め事の除外例:**

```markdown
## D3. ブランドトーンは人間が承認する
spec_test: exempt — 主観的なデザイン判断
```

```yaml
spec_tests: exempt
spec_tests_reason: 法務レビューのみ
```

**品質の除外例:** `test_required: false` + `test_exempt_reason: …`

公開 IF: `tools.check.run_checks(root, promoted_slugs=..., skip_spec_tests=...)` → `CheckResult`。
