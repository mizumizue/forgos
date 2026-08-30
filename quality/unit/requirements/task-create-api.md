---
layer: unit
stage: requirements
aspect: functional
status: active
gate: hard
id: unit-task-create-api
related_pbi: []
related_issues: []
related_specs: task-creation#D3
---

# 有効なタイトルでタスク作成 API は成功する

## 背景

Coverage。作成 API（決め事 D3）。

## 保証内容

- 有効なタイトルの作成要求は成功し、識別子とタイトルを返す
- 不正なタイトルの作成要求はクライアント誤りとして拒否される

## 検証

- 関連テスト: API `POST /tasks`

## 関連

- 対応決め事: `specs/L3/tasks/decisions/task-creation.md` D3
