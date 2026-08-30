# 保証ゲートの軽量区分（正本）

品質保証を **Hard / Soft** と **検証段** で分ける。実装前ゲート・タグ付けの上に載る区分であり、製品決め事（What）ではない。

## Hard / Soft

| `gate` | 意味 | テスト除外 |
|--------|------|------------|
| `hard`（**既定**） | 不変条件（拒否境界・認可・秘密漏洩防止・公開契約の破綻など）。平均スコアに溶かさない | **不可**（`test_required: false` 禁止） |
| `soft` | トレードオフ可（文言の丁寧さ・関連性の好みなど） | 理由付きで可 |

Front matter:

```yaml
gate: hard   # または soft。省略時は hard
```

機械検査: `python -m tools.check`（`QUALITY_HARD_EXEMPT`）。

## 検証段（二段・方針）

| 段 | いつ | 中身 |
|----|------|------|
| **commit**（既定・FW） | 毎コミット／Implement | 決定論の単体・内部結合（`quality/unit`・`integration`） |
| **change**（任意） | プロンプト・モデル・検索など非決定論の変更時 | 校正済み judge／baseline 差分など（主に `system` 任意記録） |

FW の機械ゲート正本は commit 段まで。change 段は製品が必要になったら `quality/system` に記録する（必須化しない）。

## Assure 由来の機械検査

次は `/assure` 手順のうち、機械で落とせるものを `tools.check` が検査する。

| 観点 | コード |
|------|--------|
| catalog ↔ 保証ファイル突合、id・保証する内容・H1 | `QUALITY_CATALOG_*` |
| `related_specs` が実在する `slug#Dn` を指す | `QUALITY_RELATED_SPEC_BAD` |
| 決め事の各 `Dn` がいずれかの draft/active 保証の `related_specs` に載る | `SPEC_QUALITY_COVER_MISSING` |

除外は決め事側の `spec_test: exempt`／`spec_tests: exempt`（理由必須）に合わせる。

## リファレンス

- 実装前ゲート: `agents/policy/pre-implement-guarantee.md`
- テスト記述: `agents/policy/test-description.md`
- Assure: `agents/engineering/assure/playbook.md`
- 置き場: `quality/README.md`
