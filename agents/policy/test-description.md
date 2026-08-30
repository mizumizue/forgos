# テストの書き方・命名・タグ（正本）

テスト名（および describe / 見出し）は、**人間が一目で目的を分かる粒度**で書く。語彙は **一般的なシステム用語** と、**仕様（L2/L3）に載っているドメイン用語** に限る。あわせて **仕様 ID と品質保証 ID をタグ付け**する。

## 粒度

- **1 テスト = 1 つの観測可能な目的**（誰が／何が、どんな条件で、どうなるか）
- 名前を読んだだけで「何を保証しようとしているか」が分かること
- 複数の独立した目的を 1 名に詰めない
- 内部手順の列挙や実装ステップの要約にしない（How ではなく What）

## 語彙

| 使ってよい | 使わない |
|------------|----------|
| 仕様の決め事・用語・ユースケースに出るドメイン語 | 仕様に無い社内スラング、実装専用ニックネーム |
| 一般的なシステム用語（作成、更新、削除、取得、拒否、認可、認証、検証、タイムアウト、競合、永続化、一覧、検索 など） | クラス名／メソッド名／ファイル名そのもの |
| 公開インターフェース上の契約語（成功、失敗理由が区別できる、など） | モック・スパイ・プライベート関数など検証手段の語を名前の主語にする |

フレームワーク固有のアサーション API 名をテスト名の中心にしない。使わない語: 継ぎ目、シーム。

## ID タグ付け（必須）

各テストに、根拠となる ID をタグとして付ける。機械検索できる形を優先する。

| 種別 | 形式 | いつ |
|------|------|------|
| 仕様（Coverage） | `spec:<decision-slug>#D<n>` | 決め事の条を検証するとき。複数条なら複数タグ |
| 仕様（usecase） | `spec:usecases/<slug>` または `spec:UC-<slug>` | ユースケース単位のとき |
| 品質保証 | `quality:<id>` | 対応する保証文書の `id`（必須）。Discovery のみでも付ける |

- **Coverage:** `spec:` と `quality:` の両方
- **Discovery（決め事外）:** `quality:` のみ（`spec:` は付けない）
- タグはテスト名末尾、またはランナーが保持するアノテーション／コメントのどちらか。リポジトリ内で一方に揃える

### 表記例

```text
タイトルが空のときタスク作成は拒否される [spec:task-creation#D1] [quality:unit-task-title-required]
```

### ID の正

- **決め事の条:** 決め事本文で `D1`, `D2`, … と番号付けた条。アンカーは `<decision-slug>#D<n>`
- **品質保証:** 保証文書 front matter の `id`（例: `unit-task-title-required`）

### 機械検査

```text
python -m tools.check
```

- **draft/stable/confirmed** 決め事の各 `D<n>` → `product/` または `examples/` に `spec:<slug>#D<n>` 必須
- **draft/active** 保証の各 `id` → 同上に `quality:<id>` 必須
- `retired` のみ対象外。一時回避は `--skip-spec-tests`

### テスト不能なときの除外

| 対象 | 書き方 |
|------|--------|
| 決め事ファイル全体 | `spec_tests: exempt` + `spec_tests_reason: …` |
| 条だけ | `spec_test: exempt — 理由` |
| 品質保証 | `test_required: false` + `test_exempt_reason: …`（**`gate: soft` のみ**。hard は不可） |

理由なしの除外は失敗する。Hard/Soft・Coverage: `agents/policy/guarantee-gates.md`。詳細: `tools/check/README.md`。

## リファレンス

- TDD: `agents/engineering/tdd/playbook.md`
- 実装前ゲート: `agents/policy/pre-implement-guarantee.md`
- 保証雛形: `quality/_template/guarantee.md`
- L1 E13 / E14: `specs/L1/engineering-baseline.md`
