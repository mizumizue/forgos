---
layer: unit
stage: requirements
aspect: functional
status: active
gate: hard
id: unit-task-list-api
related_pbi: []
related_issues: []
related_specs: task-creation#D4
---

# タスク一覧 API は作成済みタスクを返す

## 背景

Coverage。一覧 API（決め事 D4）。

## 保証内容

- 一覧要求は成功する
- 作成済みタスクが配列として返る

## 検証

- 関連テスト: API `GET /tasks`

## 関連

- 対応決め事: `specs/L3/tasks/decisions/task-creation.md` D4
