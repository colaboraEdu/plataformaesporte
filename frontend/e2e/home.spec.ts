import { test, expect } from "@playwright/test";

test.describe("BetVision AI — E2E Tests", () => {
  test("landing page loads", async ({ page }) => {
    await page.goto("http://localhost:3100");
    await expect(page.locator("h1")).toContainText("BetVision");
  });

  test("can navigate to login", async ({ page }) => {
    await page.goto("http://localhost:3100");
    await page.click("text=Entrar");
    await expect(page).toHaveURL(/\/login/);
    await expect(page.locator("h2")).toContainText("Entrar");
  });

  test("can navigate to plans", async ({ page }) => {
    await page.goto("http://localhost:3100");
    await page.click("text=Começar Grátis");
    await expect(page).toHaveURL(/\/cadastro/);
  });

  test("login with valid credentials", async ({ page }) => {
    await page.goto("http://localhost:3100/login");
    await page.fill('input[type="email"]', "admin@betvision.ai");
    await page.fill('input[type="password"]', "Admin@123");
    await page.click('button[type="submit"]');
    await page.waitForURL(/\/dashboard/, { timeout: 10000 });
    await expect(page.locator("h1")).toContainText("Dashboard");
  });

  test("protected routes redirect to login", async ({ page }) => {
    await page.goto("http://localhost:3100/dashboard");
    await page.waitForURL(/\/login/, { timeout: 10000 });
    await expect(page).toHaveURL(/\/login/);
  });

  test("can see today matches", async ({ page }) => {
    await page.goto("http://localhost:3100/login");
    await page.fill('input[type="email"]', "admin@betvision.ai");
    await page.fill('input[type="password"]', "Admin@123");
    await page.click('button[type="submit"]');
    await page.waitForURL(/\/dashboard/, { timeout: 10000 });
    await expect(page.locator("text=Partidas Hoje")).toBeVisible({ timeout: 5000 });
  });

  test("navigate to opportunities", async ({ page }) => {
    await page.goto("http://localhost:3100/login");
    await page.fill('input[type="email"]', "admin@betvision.ai");
    await page.fill('input[type="password"]', "Admin@123");
    await page.click('button[type="submit"]');
    await page.waitForURL(/\/dashboard/, { timeout: 10000 });
    await page.click("text=Oportunidades");
    await expect(page).toHaveURL(/\/oportunidades/);
  });

  test("navigate to jogos", async ({ page }) => {
    await page.goto("http://localhost:3100/login");
    await page.fill('input[type="email"]', "admin@betvision.ai");
    await page.fill('input[type="password"]', "Admin@123");
    await page.click('button[type="submit"]');
    await page.waitForURL(/\/dashboard/, { timeout: 10000 });
    await page.click("text=Jogos");
    await expect(page).toHaveURL(/\/jogos/);
  });

  test("navigate to ao vivo", async ({ page }) => {
    await page.goto("http://localhost:3100/login");
    await page.fill('input[type="email"]', "admin@betvision.ai");
    await page.fill('input[type="password"]', "Admin@123");
    await page.click('button[type="submit"]');
    await page.waitForURL(/\/dashboard/, { timeout: 10000 });
    await page.click("text=Ao Vivo");
    await expect(page).toHaveURL(/\/ao-vivo/);
  });

  test("logout works", async ({ page }) => {
    await page.goto("http://localhost:3100/login");
    await page.fill('input[type="email"]', "admin@betvision.ai");
    await page.fill('input[type="password"]', "Admin@123");
    await page.click('button[type="submit"]');
    await page.waitForURL(/\/dashboard/, { timeout: 10000 });
    // Open user menu and logout
    await page.click("text=admin");
    await page.click("text=Sair");
    await expect(page).toHaveURL("/");
  });
});
