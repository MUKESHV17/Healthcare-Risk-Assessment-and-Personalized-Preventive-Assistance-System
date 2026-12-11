import { useEffect, useState } from "react";
import { Activity, CalendarClock, FilePlus2, History, TrendingDown } from "lucide-react";
import { Link } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { EmptyState } from "@/components/common/EmptyState";
import { RiskGauge } from "@/components/common/RiskGauge";
import { StatCard } from "@/components/common/StatCard";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { useAuth } from "@/contexts/AuthContext";
import { apiClient } from "@/lib/api";

interface AssessmentSummary {
  id: number;
  created_at: string;
  source: string;
  results: {
    predicted_count: number;
    predictions: Record<
      string,
      {
        display_name: string;
        percentage: number;
        level: "Low" | "Moderate" | "High";
      }
    >;
  };
}

export function DashboardPage() {
  const { user } = useAuth();
  const [assessments, setAssessments] = useState<AssessmentSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    apiClient
      .get<AssessmentSummary[]>("/api/v1/assessments")
      .then((res) => {
        if (active) setAssessments(res.data);
      })
      .catch(() => {
        if (active) setAssessments([]);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const latest = assessments[0];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
            Hello, {user?.name ?? "there"}
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Your preventive screening overview and recent biomarkers.
          </p>
        </div>

        <Link to="/new-assessment">
          <Button variant="gradient">
            <FilePlus2 className="h-4 w-4" aria-hidden="true" />
            <span>New Lab Screening</span>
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
          hint="Test how lifestyle changes alter risk"
        />
      </div>

      {loading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-48 w-full" />
          ))}
        </div>
      ) : latest ? (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold">Latest Screening Snapshot</h2>
            <Link
              to={`/assessments/${latest.id}`}
              className="text-sm font-semibold text-primary hover:underline"
            >
              View full report &amp; plan
            </Link>
          </div>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {Object.entries(latest.results.predictions).map(([key, pred]) => (
              <RiskGauge
                key={key}
                title={pred.display_name}
                percentage={pred.percentage}
                level={pred.level}
              />
            ))}
          </div>
        </div>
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
