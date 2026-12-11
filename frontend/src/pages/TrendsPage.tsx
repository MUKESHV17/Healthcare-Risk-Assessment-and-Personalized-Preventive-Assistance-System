import { useEffect, useMemo, useState } from "react";
import { Activity, Sparkles, TrendingDown, TrendingUp } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";
import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceArea,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip as RechartsTooltip,
  XAxis,
  YAxis,
} from "recharts";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { EmptyState } from "@/components/common/EmptyState";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useLabReference } from "@/contexts/LabReferenceContext";
import { fetchTrendsApi, type TrendsResponse } from "@/lib/api";
import { BIOMARKER_SPEC_MAP } from "@/lib/biomarkers";

interface MetricOption {
  key: string;
  label: string;
  unit: string;
  normalMin: number;
  normalMax: number;
  lowerIsBetter: boolean;
}

const METRIC_OPTIONS: MetricOption[] = [
  {
    key: "glucose",
    label: "Blood Glucose",
    unit: "mg/dL",
    normalMin: 70,
    normalMax: 99,
    lowerIsBetter: true,
  },
  {
    key: "hba1c",
    label: "HbA1c",
    unit: "%",
    normalMin: 4.0,
    normalMax: 5.6,
    lowerIsBetter: true,
  },
  {
    key: "cholesterol",
    label: "Total Cholesterol",
    unit: "mg/dL",
    normalMin: 100,
    normalMax: 200,
    lowerIsBetter: true,
  },
  {
    key: "ldl",
    label: "LDL Cholesterol",
    unit: "mg/dL",
    normalMin: 0,
    normalMax: 100,
    lowerIsBetter: true,
  },
  {
    key: "serum_creatinine",
    label: "Serum Creatinine",
    unit: "mg/dL",
    normalMin: 0.6,
    normalMax: 1.3,
    lowerIsBetter: true,
  },
  {
    key: "sgpt",
    label: "SGPT / ALT",
    unit: "U/L",
    normalMin: 7,
    normalMax: 56,
    lowerIsBetter: true,
  },
  {
    key: "resting_bp",
    label: "Systolic BP",
    unit: "mmHg",
    normalMin: 90,
    normalMax: 120,
    lowerIsBetter: true,
  },
  {
    key: "bmi",
    label: "BMI",
    unit: "kg/m²",
    normalMin: 18.5,
    normalMax: 23.5,
    lowerIsBetter: true,
  },
];

type RangeFilter = "all" | "180d" | "90d" | "30d";

export function TrendsPage() {
  const { t } = useTranslation();
  const { getLocalizedLab } = useLabReference();
  const [trends, setTrends] = useState<TrendsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedMetric, setSelectedMetric] = useState("glucose");
  const [rangeFilter, setRangeFilter] = useState<RangeFilter>("all");

  useEffect(() => {
    let active = true;
    fetchTrendsApi()
      .then((data) => {
        if (!active) return;
        setTrends(data);
        const firstAvailable = METRIC_OPTIONS.find(
          (m) => (data.lab_series[m.key] ?? []).length > 0
        );
        if (firstAvailable) setSelectedMetric(firstAvailable.key);
      })
      .catch(() => {
        if (active) setTrends(null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const cutoffMs = useMemo(() => {
    const daysMap: Record<RangeFilter, number | null> = {
      all: null,
      "180d": 180,
      "90d": 90,
      "30d": 30,
    };
    const d = daysMap[rangeFilter];
    return d === null ? null : Date.now() - d * 86400 * 1000;
  }, [rangeFilter]);

  const activeMetricSpec =
    METRIC_OPTIONS.find((m) => m.key === selectedMetric) ?? METRIC_OPTIONS[0];

  const availableMetrics = useMemo(() => {
    if (!trends) return METRIC_OPTIONS;
    const withData = METRIC_OPTIONS.filter(
      (m) => (trends.lab_series[m.key] ?? []).length > 0
    );
    return withData.length > 0 ? withData : METRIC_OPTIONS;
  }, [trends]);

  const labChartData = useMemo(() => {
    if (!trends) return [];
    const pts = trends.lab_series[selectedMetric] ?? [];
    return pts
      .filter((p) => (cutoffMs ? new Date(p.date).getTime() >= cutoffMs : true))
      .map((p) => ({
        date: new Date(p.date).toLocaleDateString(undefined, {
          month: "short",
          day: "numeric",
        }),
        value: p.value,
      }));
  }, [trends, selectedMetric, cutoffMs]);

  const riskChartData = useMemo(() => {
    if (!trends) return [];
    const byDate: Record<string, Record<string, string | number>> = {};
    (["diabetes", "heart", "kidney", "liver"] as const).forEach((disease) => {
      const pts = trends.risk_series[disease] ?? [];
      pts
        .filter((p) => (cutoffMs ? new Date(p.date).getTime() >= cutoffMs : true))
        .forEach((p) => {
          const label = new Date(p.date).toLocaleDateString(undefined, {
            month: "short",
            day: "numeric",
          });
          if (!byDate[label]) byDate[label] = { date: label };
          byDate[label][disease] = p.percentage;
        });
    });
    return Object.values(byDate);
  }, [trends, cutoffMs]);

  const insightChips = useMemo(() => {
    if (!trends) return [];
    const chips: Array<{ text: string; tone: "improved" | "warning" }> = [];

    METRIC_OPTIONS.forEach((opt) => {
      const pts = trends.lab_series[opt.key] ?? [];
      if (pts.length < 2) return;
      const first = pts[0].value;
      const last = pts[pts.length - 1].value;
      if (first === 0) return;
      const pctChange = Math.round(((last - first) / first) * 100);
      if (Math.abs(pctChange) < 4) return;

      const months = Math.max(
        1,
        Math.round(
          (new Date(pts[pts.length - 1].date).getTime() -
            new Date(pts[0].date).getTime()) /
            (30 * 86400 * 1000)
        )
      );
      if (opt.lowerIsBetter && pctChange < 0) {
        chips.push({
          text: `${opt.label} improved ${Math.abs(pctChange)}% over ${months} month${months > 1 ? "s" : ""}`,
          tone: "improved",
        });
      } else if (opt.lowerIsBetter && pctChange > 0) {
        chips.push({
          text: `${opt.label} rose ${pctChange}% — consider a retest`,
          tone: "warning",
        });
      }
    });

    Object.entries(trends.overall_summary).forEach(([disease, sum]) => {
      if (sum.status === "improved") {
        chips.push({
          text: `${disease.charAt(0).toUpperCase() + disease.slice(1)} risk dropped ${Math.abs(sum.delta_percentage).toFixed(1)} pts`,
          tone: "improved",
        });
      } else if (sum.status === "worsened") {
        chips.push({
          text: `${disease.charAt(0).toUpperCase() + disease.slice(1)} risk increased ${sum.delta_percentage.toFixed(1)} pts`,
          tone: "warning",
        });
      }
    });

    return chips.slice(0, 6);
  }, [trends]);

  const labDomain = useMemo(() => {
    const vals = labChartData.map((d) => d.value);
    const minVal = Math.min(...vals, activeMetricSpec.normalMin);
    const maxVal = Math.max(...vals, activeMetricSpec.normalMax);
    const pad = Math.max((maxVal - minVal) * 0.15, 2);
    return [Math.max(0, Math.floor(minVal - pad)), Math.ceil(maxVal + pad)];
  }, [labChartData, activeMetricSpec]);

  if (loading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-20 w-full" />
        <Skeleton className="h-72 w-full" />
        <Skeleton className="h-72 w-full" />
      </div>
    );
  }

  if (!trends || trends.assessments_count === 0) {
    return (
      <EmptyState
        icon={<Activity className="h-7 w-7" />}
        title={t("trends.emptyTitle")}
        description={t("trends.emptyDesc")}
        action={
          <Link to="/new-assessment">
            <Button variant="gradient">Start New Screening</Button>
          </Link>
        }
      />
    );
  }

  const refTooltip = BIOMARKER_SPEC_MAP[selectedMetric];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
            {t("trends.title")}
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            {t("trends.subtitle")}
          </p>
        </div>

        <div className="flex flex-wrap gap-3">
          <div>
            <label className="mb-1 block text-[11px] font-semibold text-muted-foreground">
              {t("trends.selectMetric")}
            </label>
            <select
              aria-label={t("trends.selectMetric")}
              value={selectedMetric}
              onChange={(e) => setSelectedMetric(e.target.value)}
              className="h-9 rounded-xl border border-input bg-card px-3 text-xs font-semibold"
            >
              {availableMetrics.map((m) => (
                <option key={m.key} value={m.key}>
                  {getLocalizedLab(m.key, m.label).label} ({m.unit})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-1 block text-[11px] font-semibold text-muted-foreground">
              {t("trends.selectRange")}
            </label>
            <select
              aria-label={t("trends.selectRange")}
              value={rangeFilter}
              onChange={(e) => setRangeFilter(e.target.value as RangeFilter)}
              className="h-9 rounded-xl border border-input bg-card px-3 text-xs font-semibold"
            >
              <option value="all">All Time</option>
              <option value="180d">Last 6 Months</option>
              <option value="90d">Last 3 Months</option>
              <option value="30d">Last 30 Days</option>
            </select>
          </div>
        </div>
      </div>

      {/* Auto-generated Insight Chips */}
      {insightChips.length > 0 && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-base">
              <Sparkles className="h-4 w-4 text-primary" />
              <span>{t("trends.insightsTitle")}</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            {insightChips.map((chip, idx) => (
              <Badge
                key={idx}
                variant={chip.tone === "improved" ? "low" : "moderate"}
                className="px-3 py-1 text-xs"
              >
                {chip.tone === "improved" ? (
                  <TrendingDown className="h-3.5 w-3.5" />
                ) : (
                  <TrendingUp className="h-3.5 w-3.5" />
                )}
                <span>{chip.text}</span>
              </Badge>
            ))}
          </CardContent>
        </Card>
      )}

      {/* Lab Value AreaChart with Normal Range Band */}
      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <CardTitle>{t("trends.labChartTitle")}</CardTitle>
              <CardDescription>
                {activeMetricSpec.label} ({activeMetricSpec.unit}) — shaded green band shows normal range ({activeMetricSpec.normalMin}–{activeMetricSpec.normalMax} {activeMetricSpec.unit})
              </CardDescription>
            </div>
            {refTooltip && (
              <Badge variant="outline">Normal: {refTooltip.normalRange}</Badge>
            )}
          </div>
        </CardHeader>
        <CardContent className="h-64 sm:h-80">
          {labChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={labChartData}
                margin={{ top: 10, right: 16, left: 0, bottom: 4 }}
              >
                <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis domain={labDomain} tick={{ fontSize: 11 }} width={46} />
                <RechartsTooltip
                  formatter={(value: number) => [
                    `${value} ${activeMetricSpec.unit}`,
                    activeMetricSpec.label,
                  ]}
                />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <ReferenceArea
                  y1={activeMetricSpec.normalMin}
                  y2={activeMetricSpec.normalMax}
                  fill="#10b981"
                  fillOpacity={0.14}
                  ifOverflow="extendDomain"
                />
                <ReferenceLine
                  y={activeMetricSpec.normalMax}
                  stroke="#10b981"
                  strokeDasharray="4 4"
                />
                <Area
                  type="monotone"
                  dataKey="value"
                  name={`${activeMetricSpec.label} (${activeMetricSpec.unit})`}
                  stroke="#0f766e"
                  fill="#0f766e"
                  fillOpacity={0.18}
                  strokeWidth={2.5}
                  dot={{ r: 4 }}
                />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-sm text-muted-foreground">
              No measurements recorded for {activeMetricSpec.label} in this date range.
            </p>
          )}
        </CardContent>
      </Card>

      {/* 4-Disease Risk Over Time LineChart */}
      <Card>
        <CardHeader>
          <CardTitle>{t("trends.riskChartTitle")}</CardTitle>
          <CardDescription>
            Calibrated screening probability (%) over time — dashed lines show 33% (Moderate) and 66% (High) thresholds
          </CardDescription>
        </CardHeader>
        <CardContent className="h-64 sm:h-80">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart
              data={riskChartData}
              margin={{ top: 10, right: 16, left: 0, bottom: 4 }}
            >
              <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
              <XAxis dataKey="date" tick={{ fontSize: 11 }} />
              <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} width={46} />
              <RechartsTooltip formatter={(value: number) => `${value}%`} />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              <ReferenceLine y={33} stroke="#f59e0b" strokeDasharray="4 4" />
              <ReferenceLine y={66} stroke="#ef4444" strokeDasharray="4 4" />
              <Line
                type="monotone"
                dataKey="diabetes"
                name={t("diseases.diabetes")}
                stroke="#0f766e"
                strokeWidth={2.5}
                dot={{ r: 4 }}
              />
              <Line
                type="monotone"
                dataKey="heart"
                name={t("diseases.heart")}
                stroke="#0284c7"
                strokeWidth={2.5}
                dot={{ r: 4 }}
              />
              <Line
                type="monotone"
                dataKey="kidney"
                name={t("diseases.kidney")}
                stroke="#d97706"
                strokeWidth={2.5}
                dot={{ r: 4 }}
              />
              <Line
                type="monotone"
                dataKey="liver"
                name={t("diseases.liver")}
                stroke="#7c3aed"
                strokeWidth={2.5}
                dot={{ r: 4 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <DisclaimerBanner />
    </div>
  );
}
