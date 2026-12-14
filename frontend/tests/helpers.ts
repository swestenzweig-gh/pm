import type { Page } from "@playwright/test";

export const signIn = async (page: Page, password = "password") => {
  await page.goto("/login/");
  await page.getByLabel("Username").fill("user");
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
};
