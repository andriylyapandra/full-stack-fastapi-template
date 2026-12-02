import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense } from "react"

import { UsersService } from "@/client"
import PendingUsers from "@/components/Pending/PendingUsers"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { getAccessErrorKind } from "@/utils"

function getUsersQueryOptions() {
  return {
    queryFn: async () =>
      (await UsersService.readUsers({ query: { skip: 0, limit: 100 } })).data,
    queryKey: ["users", "view"],
  }
}

export const Route = createFileRoute("/_layout/users")({
  component: Users,
  beforeLoad: async () => {
    try {
      const { data: user } = await UsersService.readUserMe()
      if (user.role !== "admin" && user.role !== "manager") {
        throw redirect({ to: "/" })
      }
    } catch (error) {
      const accessError = getAccessErrorKind(error)
      if (accessError === "unauthenticated" || accessError === "inactive") {
        localStorage.removeItem("access_token")
        throw redirect({ to: "/login" })
      }
      if (accessError === "forbidden") {
        throw redirect({ to: "/" })
      }
      throw error
    }
  },
  head: () => ({
    meta: [{ title: "Users - FastAPI Template" }],
  }),
})

function UsersTable() {
  const { data: users } = useSuspenseQuery(getUsersQueryOptions())

  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Name</TableHead>
          <TableHead>Email</TableHead>
          <TableHead>Role</TableHead>
          <TableHead>Status</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {users.data.map((user) => (
          <TableRow key={user.id}>
            <TableCell>{user.full_name || "N/A"}</TableCell>
            <TableCell>{user.email}</TableCell>
            <TableCell>
              {user.role
                ? `${user.role[0].toUpperCase()}${user.role.slice(1)}`
                : "Unknown"}
            </TableCell>
            <TableCell>
              {user.is_active === false ? "Inactive" : "Active"}
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}

function Users() {
  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Users</h1>
        <p className="text-muted-foreground">
          View user accounts. Only Admin can change permissions.
        </p>
      </div>
      <Suspense fallback={<PendingUsers />}>
        <UsersTable />
      </Suspense>
    </div>
  )
}
