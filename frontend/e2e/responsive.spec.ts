import { expect, test } from "@playwright/test";

const VIEWPORTS = [360, 390, 430, 768, 1024, 1440];

for (const width of VIEWPORTS) {
  test(`zero horizontal overflow at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 840 });
    await page.goto("/");
    await expect(page.getByText("CIT SkillBridge")).toBeVisible();

    const overflow = await page.evaluate(
      () => document.documentElement.scrollWidth > document.documentElement.clientWidth
    );
    expect(overflow).toBe(false);
  });
}

test("theme toggle and primary route navigation work", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/");
  await page.getByRole("button", { name: /Switch to dark mode/i }).click();
  await expect(page.locator("html")).toHaveClass(/dark/);

  await page.getByRole("link", { name: "Sign in" }).click();
  await expect(page.getByText("Sign in to CIT SkillBridge")).toBeVisible();
});
