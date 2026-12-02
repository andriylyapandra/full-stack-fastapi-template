// Note: the `PrivateService` is only available when generating the client
// for local environments
import { LoginService, PrivateService } from "../../src/client"
import { client } from "../../src/client/client.gen"
import { firstSuperuser, firstSuperuserPassword } from "../config"

client.setConfig({
  baseURL: `${process.env.VITE_API_URL}`,
})

let adminAccessToken: Promise<string> | undefined

const getAdminAccessToken = () => {
  adminAccessToken ??= LoginService.loginAccessToken({
    body: {
      username: firstSuperuser,
      password: firstSuperuserPassword,
    },
  }).then(({ data }) => data.access_token)

  return adminAccessToken
}

export const createUser = async ({
  email,
  password,
}: {
  email: string
  password: string
}) => {
  const accessToken = await getAdminAccessToken()
  const response = await PrivateService.createUser({
    body: {
      email,
      password,
      is_verified: true,
      full_name: "Test User",
    },
    headers: { Authorization: `Bearer ${accessToken}` },
  })
  return response.data
}

export const createManager = async ({
  email,
  password,
}: {
  email: string
  password: string
}) => {
  const accessToken = await getAdminAccessToken()
  const response = await fetch(`${process.env.VITE_API_URL}/api/v1/users/`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      email,
      password,
      full_name: "Test Manager",
      role: "manager",
      is_active: true,
    }),
  })

  if (!response.ok) {
    throw new Error(`Failed to create Manager: ${response.status}`)
  }

  return response.json()
}

export const setUserActive = async (userId: string, isActive: boolean) => {
  const accessToken = await getAdminAccessToken()
  const response = await fetch(
    `${process.env.VITE_API_URL}/api/v1/users/${userId}`,
    {
      method: "PATCH",
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ is_active: isActive }),
    },
  )

  if (!response.ok) {
    throw new Error(`Failed to update user status: ${response.status}`)
  }

  return response.json()
}
