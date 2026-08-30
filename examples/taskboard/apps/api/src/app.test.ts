import { describe, expect, it } from "vitest";
import { createApp } from "./app.js";
import { InMemoryTaskRepository } from "./taskRepository.js";

describe("タスク作成 API", () => {
  it("タイトルが空のとき作成要求は拒否される [spec:task-creation#D3] [quality:unit-task-create-api]", async () => {
    const app = createApp({ tasks: new InMemoryTaskRepository() });
    const res = await app.request("/tasks", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ title: "  " }),
    });
    expect(res.status).toBe(400);
  });

  it("有効なタイトルでタスク作成は成功する [spec:task-creation#D3] [quality:unit-task-create-api]", async () => {
    const app = createApp({ tasks: new InMemoryTaskRepository() });
    const res = await app.request("/tasks", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ title: "Buy milk" }),
    });
    expect(res.status).toBe(201);
    const body = await res.json();
    expect(body.title).toBe("Buy milk");
    expect(body.id).toEqual(expect.any(String));
  });
});

describe("タスク一覧 API", () => {
  it("作成済みタスクの一覧を取得できる [spec:task-creation#D4] [quality:unit-task-list-api]", async () => {
    const app = createApp({ tasks: new InMemoryTaskRepository() });
    await app.request("/tasks", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ title: "Buy milk" }),
    });
    const res = await app.request("/tasks");
    expect(res.status).toBe(200);
    const body = await res.json();
    expect(body).toHaveLength(1);
    expect(body[0].title).toBe("Buy milk");
  });
});
