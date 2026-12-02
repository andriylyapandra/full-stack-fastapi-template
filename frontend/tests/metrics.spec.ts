import { expect, test } from "@playwright/test"

import { createManager } from "./utils/privateApi"
import { randomEmail, randomPassword } from "./utils/random"
import { logInUser } from "./utils/user"

test("Admin can view the metrics placeholder", async ({ page }) => {
  await page.goto("/")
  await expect(page.getByRole("link", { name: "Metrics" })).toBeVisible()
  await page.getByRole("link", { name: "Metrics" }).click()

  await expect(page.getByRole("heading", { name: "Metrics" })).toBeVisible()
  await expect(
    page.getByRole("status").getByText("Metrics are not implemented yet."),
  ).toBeVisible()
})

test.describe("Manager metrics access", () => {
  test.use({ storageState: { cookies: [], origins: [] } })

  test("Manager can view the metrics placeholder", async ({ page }) => {
    const email = randomEmail()
    const password = randomPassword()
    await createManager({ email, password })
    await logInUser(page, email, password)

    await expect(page.getByRole("link", { name: "Metrics" })).toBeVisible()
    await page.getByRole("link", { name: "Metrics" }).click()

    await expect(page.getByRole("heading", { name: "Metrics" })).toBeVisible()
    await expect(
      page.getByRole("status").getByText("Metrics are not implemented yet."),
    ).toBeVisible()
  })
})
