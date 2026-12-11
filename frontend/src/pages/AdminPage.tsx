import { Suspense, lazy, useEffect, useMemo, useState } from "react";
import {
  Activity,
  AlertTriangle,
  BrainCircuit,
  FileSpreadsheet,
  Search,
  ShieldCheck,
  Users,
} from "lucide-react";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { StatCard } from "@/components/common/StatCard";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import {
  extractApiError,
  getAdminStatsApi,
  getAdminUsersApi,
  getModelReferenceApi,
  type AdminStatsResponse,
  type AdminUserSummary,
  type ModelReferenceItem,
} from "@/lib/api";

const LazyAdminAnalyticsCharts = lazy(
  () => import("@/components/charts/AdminAnalyticsCharts")
);

export function AdminPage() {
  const [stats, setStats] = useState<AdminStatsResponse | null>(null);
  const [users, setUsers] = useState<AdminUserSummary[]>([]);
  const [models, setModels] = useState<ModelReferenceItem[]>([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const load = async () => {
      try {
        const [statsRes, usersRes, modelsRes] = await Promise.all([
          getAdminStatsApi(),
          getAdminUsersApi(),
          getModelReferenceApi(),
        ]);
        if (!active) return;
        setStats(statsRes);
        setUsers(usersRes);
        setModels(modelsRes.models ?? []);
      } catch (err) {
        if (active) setError(extractApiError(err, "Unable to load admin analytics."));
      } finally {
        if (active) setLoading(false);
      }
    };
    load();
    return () => {
      active = false;
    };
  }, []);

  const filteredUsers = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return users;
    return users.filter(
      (u) =>
        u.name.toLowerCase().includes(q) ||
        u.email.toLowerCase().includes(q) ||
        u.role.toLowerCase().includes(q)
    );
  }, [users, query]);

  if (loading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-12 w-72" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-28 w-full" />
          ))}
        </div>
        <Skeleton className="h-72 w-full" />
      </div>
    );
  }

  if (error || !stats) {
    return (
      <Card>
        <CardContent className="pt-6 text-sm text-destructive">
          {error ?? "Admin analytics unavailable."}
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-extrabold tracking-tight sm:text-3xl">
            <ShieldCheck className="h-7 w-7 text-primary" aria-hidden="true" />
            <span>Admin Analytics & System Overview</span>
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Aggregate usage, disease risk distribution, registered accounts, and ML benchmark metrics.
          </p>
        </div>
        <Badge variant="outline">Admin Role Only</Badge>
      </div>

      {/* Stat Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Total Users"
          value={stats.user_count}
          hint={`${stats.patient_count} patients · ${stats.admin_count} admin`}
          icon={<Users className="h-5 w-5" aria-hidden="true" />}
        />
        <StatCard
          label="Total Assessments"
          value={stats.assessment_count}
          hint="Saved user screenings"
          icon={<FileSpreadsheet className="h-5 w-5" aria-hidden="true" />}
        />
        <StatCard
          label="High-Risk Screenings"
          value={stats.high_risk_count}
          hint="Assessments with >=1 High band"
          icon={<AlertTriangle className="h-5 w-5" aria-hidden="true" />}
        />
        <StatCard
          label="Audit Events"
          value={stats.audit_log_count}
          hint="Scrubbed non-PII action logs"
          icon={<Activity className="h-5 w-5" aria-hidden="true" />}
        />
      </div>

      {/* Charts */}
      <Suspense fallback={<Skeleton className="h-72 w-full" />}>
        <LazyAdminAnalyticsCharts stats={stats} />
      </Suspense>

      {/* Searchable Users Table */}
      <Card>
        <CardHeader className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <CardTitle className="text-base">Registered Users ({filteredUsers.length})</CardTitle>
            <CardDescription>
              Password hashes and raw clinical payloads are excluded from admin views.
            </CardDescription>
          </div>
          <div className="relative w-full sm:w-72">
            <Search
              className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-muted-foreground"
              aria-hidden="true"
            />
            <input
              type="search"
              aria-label="Search users by name, email, or role"
              placeholder="Search name, email, or role..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="h-10 w-full rounded-xl border border-input bg-background pl-9 pr-3 text-sm"
            />
          </div>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          <table className="w-full min-w-[640px] border-collapse text-left text-sm">
            <thead>
              <tr className="border-b border-border text-xs uppercase text-muted-foreground">
                <th className="py-2.5 pr-4">Name</th>
                <th className="py-2.5 pr-4">Email</th>
                <th className="py-2.5 pr-4">Role</th>
                <th className="py-2.5 pr-4">Demographics</th>
                <th className="py-2.5 pr-4">Language</th>
                <th className="py-2.5 pr-4">Screenings</th>
                <th className="py-2.5">Joined</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/70">
              {filteredUsers.map((u) => (
                <tr key={u.id} className="hover:bg-muted/40">
                  <td className="py-2.5 pr-4 font-semibold">{u.name}</td>
                  <td className="py-2.5 pr-4 text-muted-foreground">{u.email}</td>
                  <td className="py-2.5 pr-4">
                    <Badge variant={u.role === "admin" ? "default" : "secondary"}>
                      {u.role}
                    </Badge>
                  </td>
                  <td className="py-2.5 pr-4 text-xs text-muted-foreground">
                    {u.age ?? "—"} yrs · {u.gender ?? "—"}
                  </td>
                  <td className="py-2.5 pr-4 uppercase text-xs">{u.language}</td>
                  <td className="py-2.5 pr-4 font-semibold">{u.assessment_count}</td>
                  <td className="py-2.5 text-xs text-muted-foreground">
                    {new Date(u.created_at).toLocaleDateString()}
                  </td>
                </tr>
              ))}
              {filteredUsers.length === 0 && (
                <tr>
                  <td colSpan={7} className="py-6 text-center text-muted-foreground">
                    No users matched "{query}".
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </CardContent>
      </Card>

      {/* Model Benchmark Card */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <BrainCircuit className="h-5 w-5 text-primary" aria-hidden="true" />
            <span>Deployed Screening Models & Evaluation Metrics</span>
          </CardTitle>
          <CardDescription>
            Calibrated held-out test set metrics loaded from ML model artifacts (source: docs/MODEL_REPORT.md)
          </CardDescription>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          <table className="w-full min-w-[680px] border-collapse text-left text-sm">
            <thead>
              <tr className="border-b border-border text-xs uppercase text-muted-foreground">
                <th className="py-2.5 pr-4">Condition</th>
                <th className="py-2.5 pr-4">Best Model</th>
                <th className="py-2.5 pr-4">Rows</th>
                <th className="py-2.5 pr-4">Accuracy</th>
                <th className="py-2.5 pr-4">Precision</th>
                <th className="py-2.5 pr-4">Recall</th>
                <th className="py-2.5 pr-4">F1</th>
                <th className="py-2.5">ROC-AUC</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/70">
              {models.map((m) => {
                const bt = m.metrics?.best_test ?? {};
                return (
                  <tr key={m.disease} className="hover:bg-muted/40">
                    <td className="py-2.5 pr-4 font-semibold">{m.display_name}</td>
                    <td className="py-2.5 pr-4">
                      <Badge variant="outline">{m.best_model}</Badge>
                    </td>
                    <td className="py-2.5 pr-4 text-muted-foreground">{m.dataset_rows}</td>
                    <td className="py-2.5 pr-4">{(bt.accuracy * 100).toFixed(1)}%</td>
                    <td className="py-2.5 pr-4">{(bt.precision * 100).toFixed(1)}%</td>
                    <td className="py-2.5 pr-4 font-bold text-primary">
                      {(bt.recall * 100).toFixed(1)}%
                    </td>
                    <td className="py-2.5 pr-4">{(bt.f1 * 100).toFixed(1)}%</td>
                    <td className="py-2.5 font-semibold">{bt.roc_auc.toFixed(3)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </CardContent>
      </Card>

      <DisclaimerBanner />
    </div>
  );
}

export default AdminPage;
