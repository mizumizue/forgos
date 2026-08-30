# unit 保証カタログ

このファイルだけで、単体レイヤが **何を保証しているか** が分かることを優先する。個別文書は検証手順・証拠・背景の詳細。運用: [`../README.md`](../README.md)。語彙・タグ: [`agents/policy/test-description.md`](../../agents/policy/test-description.md)。

## 索引

- 空のタイトルではタスクを作成できない
- タイトルはトリム後1〜100文字とする
- 有効なタイトルでタスク作成 API は成功する
- タスク一覧 API は作成済みタスクを返す

---

## 空のタイトルではタスクを作成できない（active）

- id: `unit-task-title-required`
- 文書: [requirements/task-title-required.md](./requirements/task-title-required.md)
- related_specs: `task-creation#D1`
- 保証する内容:
  - タイトルが空または空白のみのとき作成は拒否される
  - 拒否理由は呼び出し側が区別できる

## タイトルはトリム後1〜100文字とする（active）

- id: `unit-task-title-length`
- 文書: [requirements/task-title-length.md](./requirements/task-title-length.md)
- related_specs: `task-creation#D2`
- 保証する内容:
  - トリム後 101 文字以上のタイトルでは作成は拒否される
  - 拒否理由は呼び出し側が区別できる

## 有効なタイトルでタスク作成 API は成功する（active）

- id: `unit-task-create-api`
- 文書: [requirements/task-create-api.md](./requirements/task-create-api.md)
- related_specs: `task-creation#D3`
- 保証する内容:
  - 有効なタイトルの作成要求は成功し、識別子とタイトルを返す
  - 不正なタイトルの作成要求はクライアント誤りとして拒否される

## タスク一覧 API は作成済みタスクを返す（active）

- id: `unit-task-list-api`
- 文書: [requirements/task-list-api.md](./requirements/task-list-api.md)
- related_specs: `task-creation#D4`
- 保証する内容:
  - 一覧要求は成功する
  - 作成済みタスクが配列として返る
