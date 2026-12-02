import { AxiosError } from "axios"

export type AccessErrorKind = "unauthenticated" | "forbidden" | "inactive"

export const getAccessErrorKind = (
  error: unknown,
): AccessErrorKind | undefined => {
  if (!(error instanceof AxiosError)) {
    return undefined
  }

  const status = error.response?.status
  if (status === 401) {
    return "unauthenticated"
  }
  const detail = (error.response?.data as { detail?: unknown } | undefined)
    ?.detail
  if (status === 403) {
    return detail === "Could not validate credentials"
      ? "unauthenticated"
      : "forbidden"
  }

  if (status === 400 && detail === "Inactive user") {
    return "inactive"
  }

  return undefined
}

function extractErrorMessage(err: Error): string {
  if (err instanceof AxiosError) {
    const errDetail = (err.response?.data as any)?.detail
    if (Array.isArray(errDetail) && errDetail.length > 0) {
      return errDetail[0].msg
    }
    if (typeof errDetail === "string") {
      return errDetail
    }
    return err.message
  }
  return "Something went wrong."
}

export const handleError = function (this: (msg: string) => void, err: Error) {
  const errorMessage = extractErrorMessage(err)
  this(errorMessage)
}

export const getInitials = (name: string): string => {
  return name
    .split(" ")
    .slice(0, 2)
    .map((word) => word[0])
    .join("")
    .toUpperCase()
}
