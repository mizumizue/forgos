---
layer: unit
stage: requirements
aspect: functional
status: active
gate: hard
id: unit-task-title-required
related_pbi: []
related_issues: []
related_specs: task-creation#D1
---

# 空のタイトルではタスクを作成できない

## 背景

Coverage。タスク作成時のタイトル必須（決め事 D1）。

## 保証内容

- タイトルが空または空白のみのとき作成は拒否される
- 拒否理由は呼び出し側が区別できる

## 検証

- 関連テスト: domain `createTask` 単体（`spec:task-creation#D1` / `quality:unit-task-title-required`）

## 関連

- 対応決め事: `specs/L3/tasks/decisions/task-creation.md` D1
