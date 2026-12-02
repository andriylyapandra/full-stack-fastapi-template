import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense } from "react"

import { MetricsService, UsersService } from "@/client"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { getAccessErrorKind } from "@/utils"

function getMetricsQueryOptions() {
  return {
    queryFn: async () => (await MetricsService.readMetrics()).data,
    queryKey: ["metrics"],
  }
}

export const Route = createFileRoute("/_layout/metrics")({
  component: Metrics,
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
    meta: [{ title: "Metrics - FastAPI Template" }],
  }),
})

function MetricsContent() {
  const { data: metrics } = useSuspenseQuery(getMetricsQueryOptions())

  return (
    <Card className="max-w-2xl">
      <CardHeader>
        <CardTitle>Metrics</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-muted-foreground" role="status">
          {metrics.message}
        </p>
      </CardContent>
    </Card>
  )
}

function Metrics() {
  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Metrics</h1>
        <p className="text-muted-foreground">
          Account metrics are not available yet.
        </p>
      </div>
      <Suspense fallback={<p role="status">Loading metrics…</p>}>
        <MetricsContent />
      </Suspense>
    </div>
  )
}
