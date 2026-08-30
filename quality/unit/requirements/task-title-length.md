---
layer: unit
stage: requirements
aspect: functional
status: active
gate: hard
id: unit-task-title-length
related_pbi: []
related_issues: []
related_specs: task-creation#D2
---

# タイトルはトリム後1〜100文字とする

## 背景

Coverage。タイトル長（決め事 D2）。

## 保証内容

- トリム後 101 文字以上のタイトルでは作成は拒否される
- 拒否理由は呼び出し側が区別できる

## 検証

- 関連テスト: domain `createTask` 単体

## 関連

- 対応決め事: `specs/L3/tasks/decisions/task-creation.md` D2
