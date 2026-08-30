import { describe, expect, it } from "vitest";
import { createTask } from "./createTask.js";

describe("タスク作成", () => {
  it("タイトルが空のときタスク作成は拒否される [spec:task-creation#D1] [quality:unit-task-title-required]", () => {
    const result = createTask({ title: "   " });
    expect(result.ok).toBe(false);
    if (!result.ok) {
      expect(result.error).toBe("TITLE_REQUIRED");
    }
  });

  it("タイトルが100文字を超えるときタスク作成は拒否される [spec:task-creation#D2] [quality:unit-task-title-length]", () => {
    const result = createTask({ title: "a".repeat(101) });
    expect(result.ok).toBe(false);
    if (!result.ok) {
      expect(result.error).toBe("TITLE_TOO_LONG");
    }
  });

  it("前後空白を除いたタイトルでタスクを作成できる [spec:task-creation#D1] [quality:unit-task-title-required]", () => {
    const result = createTask({ title: "  Buy milk  " });
    expect(result.ok).toBe(true);
    if (result.ok) {
      expect(result.task.title).toBe("Buy milk");
      expect(result.task.id).toMatch(
        /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i,
      );
    }
  });
});
