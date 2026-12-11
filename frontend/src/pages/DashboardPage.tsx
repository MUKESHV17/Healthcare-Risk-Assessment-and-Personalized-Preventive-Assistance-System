import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  CalendarClock,
  FilePlus2,
  GitCompare,
  History,
  Hospital,
  SlidersHorizontal,
  TrendingDown,
} from "lucide-react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";
import {
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip as RechartsTooltip,
  XAxis,
  YAxis,
} from "recharts";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { EmptyState } from "@/components/common/EmptyState";
import { RiskBadge } from "@/components/common/RiskBadge";
import { RiskGauge } from "@/components/common/RiskGauge";
import { StatCard } from "@/components/common/StatCard";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useAuth } from "@/contexts/AuthContext";
import {
  fetchTrendsApi,
  listAssessmentsApi,
  type AssessmentRecord,
  type TrendsResponse,
} from "@/lib/api";

export function DashboardPage() {
  const { user } = useAuth();
  const { t, i18n } = useTranslation();
  const [assessments, setAssessments] = useState<AssessmentRecord[]>([]);
  const [trends, setTrends] = useState<TrendsResponse | null>(null);
  const [loading, setLoading] = useState(true);

  const isTamil = i18n.language === "ta";

  useEffect(() => {
    let active = true;
    Promise.all([listAssessmentsApi(), fetchTrendsApi()])
      .then(([listData, trendData]) => {
        if (!active) return;
        setAssessments(listData);
        setTrends(trendData);
      })
      .catch(() => {
        if (!active) return;
        setAssessments([]);
        setTrends(null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const latest = assessments[0];

  const miniTrendData = useMemo(() => {
    if (!trends) return [];
    const byDate: Record<string, Record<string, string | number>> = {};
    (["diabetes", "heart", "kidney", "liver"] as const).forEach((disease) => {
      const points = trends.risk_series[disease] ?? [];
      points.forEach((p) => {
        const label = new Date(p.date).toLocaleDateString(undefined, {
          month: "short",
          day: "numeric",
        });
        if (!byDate[label]) byDate[label] = { date: label };
        byDate[label][disease] = p.percentage;
      });
    });
    return Object.values(byDate);
  }, [trends]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
            {t("dashboard.greeting", { name: user?.name ?? "there" })}
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            {t("dashboard.subtitle")}
          </p>
        </div>

        <Link to="/new-assessment">
          <Button variant="gradient">
            <FilePlus2 className="h-4 w-4" aria-hidden="true" />
            <span>{t("nav.newAssessment")}</span>
          </Button>
        </Link>
      </div>

      <DisclaimerBanner />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Saved Assessments"
          value={loading ? "—" : assessments.length}
          icon={<History className="h-5 w-5" />}
          hint="Stored securely in your private history"
        />
        <StatCard
          label="Latest Screening"
          value={
            latest
              ? new Date(latest.created_at).toLocaleDateString()
              : "No reports yet"
          }
          icon={<CalendarClock className="h-5 w-5" />}
          hint={latest ? `Source: ${latest.source.toUpperCase()}` : "Upload to start"}
        />
        <StatCard
          label="Screened Conditions"
          value={latest ? latest.results.predicted_count : 4}
          icon={<Activity className="h-5 w-5" />}
          hint="Diabetes, Heart, Kidney & Liver"
        />
        <StatCard
          label="What-If Simulator"
          value="Ready"
          icon={<TrendingDown className="h-5 w-5" />}
          hint="Adjust sliders to preview risk reduction"
        />
      </div>

      {loading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-48 w-full" />
          ))}
        </div>
      ) : latest ? (
        <>
          {/* Latest Risk Summary Cards */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold">Latest Risk Snapshot</h2>
              <Link
                to={`/assessments/${latest.id}`}
                className="text-sm font-semibold text-primary hover:underline"
              >
                {t("dashboard.viewReport")}
              </Link>
            </div>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {Object.entries(latest.results.predictions).map(([key, pred]) => (
                <Link key={key} to={`/assessments/${latest.id}`} className="block">
                  <RiskGauge
                    title={pred.display_name}
                    percentage={pred.percentage}
                    level={pred.level}
                    subtitle={
                      pred.top_factors[0]
                        ? `Top driver: ${pred.top_factors[0].display_name}`
                        : undefined
                    }
                  />
                </Link>
              ))}
            </div>
          </div>

          {/* Mini Trend Chart + Retest Reminders */}
          <div className="grid gap-6 lg:grid-cols-12">
            <Card className="lg:col-span-7">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>{t("dashboard.miniTrendTitle")}</CardTitle>
                    <CardDescription>
                      Risk percentage across your saved screenings
                    </CardDescription>
                  </div>
                  <Link
                    to="/trends"
                    className="text-xs font-semibold text-primary hover:underline"
                  >
                    {t("dashboard.viewAllTrends")}
                  </Link>
                </div>
              </CardHeader>
              <CardContent className="h-64">
                {miniTrendData.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={miniTrendData}>
                      <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                      <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} />
                      <RechartsTooltip />
                      <Legend wrapperStyle={{ fontSize: 11 }} />
                      <Line
                        type="monotone"
                        dataKey="diabetes"
                        name={t("diseases.diabetes")}
                        stroke="#0f766e"
                        strokeWidth={2}
                        dot={{ r: 3 }}
                      />
                      <Line
                        type="monotone"
                        dataKey="heart"
                        name={t("diseases.heart")}
                        stroke="#0284c7"
                        strokeWidth={2}
                        dot={{ r: 3 }}
                      />
                      <Line
                        type="monotone"
                        dataKey="kidney"
                        name={t("diseases.kidney")}
                        stroke="#d97706"
                        strokeWidth={2}
                        dot={{ r: 3 }}
                      />
                      <Line
                        type="monotone"
                        dataKey="liver"
                        name={t("diseases.liver")}
                        stroke="#7c3aed"
                        strokeWidth={2}
                        dot={{ r: 3 }}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                ) : (
                  <p className="text-sm text-muted-foreground">
                    Add a second screening to view longitudinal trend lines.
                  </p>
                )}
              </CardContent>
            </Card>

            <Card className="lg:col-span-5">
              <CardHeader>
                <CardTitle>{t("dashboard.retestRemindersTitle")}</CardTitle>
                <CardDescription>
                  Suggested follow-up checks from your latest plan
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-2.5">
                {(latest.plan?.retest_schedule ?? []).map((item) => (
                  <div
                    key={item.disease}
                    className="flex items-center justify-between gap-2 rounded-xl border border-border p-3"
                  >
                    <div className="min-w-0">
                      <p className="truncate text-xs font-bold">
                        {isTamil ? item.test_ta : item.test_en}
                      </p>
                      <p className="truncate text-[11px] text-muted-foreground">
                        {isTamil ? item.when_ta : item.when_en}
                      </p>
                    </div>
                    <RiskBadge level={item.risk_level as "Low" | "Moderate" | "High"} />
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>

          {/* Quick Actions */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">{t("dashboard.quickActionsTitle")}</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-wrap gap-3">
              <Link to="/new-assessment">
                <Button variant="gradient" size="sm">
                  <FilePlus2 className="h-4 w-4" />
                  New Screening
                </Button>
              </Link>
              <Link to="/whatif">
                <Button variant="outline" size="sm">
                  <SlidersHorizontal className="h-4 w-4" />
                  Try What-If Sliders
                </Button>
              </Link>
              <Link to="/compare">
                <Button variant="outline" size="sm">
                  <GitCompare className="h-4 w-4" />
                  Compare Reports
                </Button>
              </Link>
              <Link to="/hospitals">
                <Button variant="outline" size="sm">
                  <Hospital className="h-4 w-4" />
                  Nearby Hospitals
                </Button>
              </Link>
            </CardContent>
          </Card>
        </>
      ) : (
        <EmptyState
          title="No lab assessments yet"
          description="Upload a PDF or photo of your lab report—or enter values manually—to see your 4-disease screening gauges and personalized plan."
          action={
            <Link to="/new-assessment">
              <Button variant="gradient">Start Your First Screening</Button>
            </Link>
          }
        />
      )}
    </div>
  );
}
