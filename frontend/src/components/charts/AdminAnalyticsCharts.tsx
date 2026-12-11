import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { AdminStatsResponse } from "@/lib/api";

interface AdminAnalyticsChartsProps {
  stats: AdminStatsResponse;
}

export default function AdminAnalyticsCharts({ stats }: AdminAnalyticsChartsProps) {
  const riskChartData = Object.entries(stats.risk_distribution).map(([disease, counts]) => ({
    disease: disease.charAt(0).toUpperCase() + disease.slice(1),
    Low: counts.Low ?? 0,
    Moderate: counts.Moderate ?? 0,
    High: counts.High ?? 0,
  }));

  const weeklyData = stats.assessments_per_week ?? [];

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Risk Distribution by Disease</CardTitle>
          <CardDescription>
            Low, Moderate, and High screening outcomes across all saved assessments
          </CardDescription>
        </CardHeader>
        <CardContent className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={riskChartData} margin={{ top: 10, right: 12, left: -12, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
              <XAxis dataKey="disease" tick={{ fontSize: 12 }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
              <Tooltip />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              <Bar dataKey="Low" stackId="risk" fill="#10B981" radius={[0, 0, 0, 0]} />
              <Bar dataKey="Moderate" stackId="risk" fill="#F59E0B" radius={[0, 0, 0, 0]} />
              <Bar dataKey="High" stackId="risk" fill="#EF4444" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Assessments per Week</CardTitle>
          <CardDescription>
            Weekly screening volume across patient reports
          </CardDescription>
        </CardHeader>
        <CardContent className="h-72">
          {weeklyData.length === 0 ? (
            <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
              No assessment activity recorded yet.
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={weeklyData} margin={{ top: 10, right: 12, left: -12, bottom: 0 }}>
                <defs>
                  <linearGradient id="weeklyTeal" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#0F766E" stopOpacity={0.35} />
                    <stop offset="95%" stopColor="#0F766E" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                <XAxis dataKey="week_label" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Area
                  type="monotone"
                  dataKey="count"
                  name="Assessments"
                  stroke="#0F766E"
                  strokeWidth={2.5}
                  fill="url(#weeklyTeal)"
                />
              </AreaChart>
            </ResponsiveContainer>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
