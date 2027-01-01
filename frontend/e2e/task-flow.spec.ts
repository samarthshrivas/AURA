import { expect, test } from "@playwright/test";

test("dashboard shows navigation and get-started action", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
  await expect(page.getByRole("navigation", { name: "Main navigation" })).toBeVisible();
  await expect(page.getByRole("link", { name: "New research task" })).toBeVisible();
});

test("create task -> run list -> run detail flow", async ({ page }) => {
  const objective = `E2E research objective ${Date.now()}`;

  await page.goto("/tasks/new");
  await page.getByRole("button", { name: "Create research run" }).click();
  await expect(page.getByText("Objective must be between 3 and 2000 characters.")).toBeVisible();

  await page.getByLabel("Research objective").fill(objective);
  await page.getByRole("button", { name: "Create research run" }).click();
  await expect(page.getByRole("heading", { name: "Run created" })).toBeVisible();

  await page.getByRole("link", { name: "View runs" }).click();
  await expect(page.getByRole("heading", { name: "Runs" })).toBeVisible();
  await expect(page.getByRole("link", { name: objective })).toBeVisible();

  await page.getByRole("link", { name: objective }).click();
  await expect(page.getByRole("heading", { name: objective })).toBeVisible();
  await expect(page.getByText("No plan has been created yet.")).toBeVisible();
  await expect(page.getByText("Report is not available yet.")).toBeVisible();
});
