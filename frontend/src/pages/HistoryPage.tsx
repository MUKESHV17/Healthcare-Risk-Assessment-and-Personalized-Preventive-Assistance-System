import { useEffect, useMemo, useState } from "react";
import {
  Calendar,
  Download,
  Eye,
  FilePlus2,
  GitCompare,
  History as HistoryIcon,
  Trash2,
} from "lucide-react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { EmptyState } from "@/components/common/EmptyState";
import { RiskBadge } from "@/components/common/RiskBadge";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Modal } from "@/components/ui/modal";
import { Skeleton } from "@/components/ui/skeleton";
import { useToast } from "@/contexts/ToastContext";
import {
  deleteAssessmentApi,
  downloadAssessmentPdf,
  extractApiError,
  listAssessmentsApi,
  type AssessmentRecord,
} from "@/lib/api";

type DatePreset = "all" | "30d" | "90d" | "180d";
type DiseaseFilter = "all" | "diabetes" | "heart" | "kidney" | "liver";

export function HistoryPage() {
  const { t, i18n } = useTranslation();
  const { toast } = useToast();

  const [assessments, setAssessments] = useState<AssessmentRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [datePreset, setDatePreset] = useState<DatePreset>("all");
  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");
  const [diseaseFilter, setDiseaseFilter] = useState<DiseaseFilter>("all");
  const [deleteTarget, setDeleteTarget] = useState<AssessmentRecord | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [downloadingId, setDownloadingId] = useState<number | null>(null);

  const handleDownloadPdf = async (assessmentId: number) => {
    setDownloadingId(assessmentId);
    try {
      await downloadAssessmentPdf(
        assessmentId,
        i18n.language === "ta" ? "ta" : "en"
      );
      toast({ variant: "success", title: t("results.pdfDownloaded") });
    } catch (err) {
      toast({
        variant: "error",
        title: t("results.pdfFailed"),
        description: extractApiError(err),
      });
    } finally {
      setDownloadingId(null);
    }
  };

  useEffect(() => {
    let active = true;
    listAssessmentsApi()
      .then((rows) => {
        if (active) setAssessments(rows);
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

  const filtered = useMemo(() => {
    const now = Date.now();
    const presetDays: Record<DatePreset, number | null> = {
      all: null,
      "30d": 30,
      "90d": 90,
      "180d": 180,
    };
    const days = presetDays[datePreset];

    return assessments.filter((row) => {
      const ts = new Date(row.created_at).getTime();
      if (days !== null && ts < now - days * 86400 * 1000) return false;
      if (fromDate && ts < new Date(fromDate).getTime()) return false;
      if (toDate && ts > new Date(`${toDate}T23:59:59`).getTime()) return false;

      if (diseaseFilter !== "all") {
        const pred = row.results.predictions[diseaseFilter];
        if (!pred) return false;
      }
      return true;
    });
  }, [assessments, datePreset, fromDate, toDate, diseaseFilter]);

  const handleConfirmDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await deleteAssessmentApi(deleteTarget.id);
      setAssessments((prev) => prev.filter((item) => item.id !== deleteTarget.id));
      toast({ variant: "success", title: "Assessment removed" });
    } catch (err) {
      toast({
        variant: "error",
        title: "Delete failed",
        description: extractApiError(err),
      });
    } finally {
      setDeleting(false);
      setDeleteTarget(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
            {t("history.title")}
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            {t("history.subtitle")}
          </p>
        </div>

        <Link to="/new-assessment">
          <Button variant="gradient">
            <FilePlus2 className="h-4 w-4" />
            <span>{t("nav.newAssessment")}</span>
          </Button>
        </Link>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="grid gap-4 pt-5 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label className="mb-1.5 block text-xs font-semibold text-muted-foreground">
              {t("history.dateFilter")}
            </label>
            <select
              aria-label={t("history.dateFilter")}
              value={datePreset}
              onChange={(e) => setDatePreset(e.target.value as DatePreset)}
              className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
            >
              <option value="all">All time</option>
              <option value="30d">Last 30 days</option>
              <option value="90d">Last 3 months</option>
              <option value="180d">Last 6 months</option>
            </select>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-muted-foreground">
              {t("history.diseaseFilter")}
            </label>
            <select
              aria-label={t("history.diseaseFilter")}
              value={diseaseFilter}
              onChange={(e) => setDiseaseFilter(e.target.value as DiseaseFilter)}
              className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
            >
              <option value="all">All 4 Conditions</option>
              <option value="diabetes">Diabetes</option>
              <option value="heart">Heart Disease</option>
              <option value="kidney">Kidney Disease</option>
              <option value="liver">Liver Disease</option>
            </select>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-muted-foreground">
              From date
            </label>
            <input
              type="date"
              value={fromDate}
              onChange={(e) => setFromDate(e.target.value)}
              className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-muted-foreground">
              To date
            </label>
            <input
              type="date"
              value={toDate}
              onChange={(e) => setToDate(e.target.value)}
              className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
            />
          </div>
        </CardContent>
      </Card>

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-28 w-full" />
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <EmptyState
          icon={<HistoryIcon className="h-7 w-7" />}
          title={t("history.emptyTitle")}
          description={t("history.emptyDesc")}
          action={
            <Link to="/new-assessment">
              <Button variant="gradient">Start New Screening</Button>
            </Link>
          }
        />
      ) : (
        <div className="relative space-y-4 border-l-2 border-border pl-4 sm:pl-6">
          {filtered.map((item, idx) => {
            const older = filtered[idx + 1] ?? assessments[assessments.length - 1];
            const compareHref =
              older && older.id !== item.id
                ? `/compare?a=${older.id}&b=${item.id}`
                : "/compare";

            const entries =
              diseaseFilter === "all"
                ? Object.entries(item.results.predictions)
                : Object.entries(item.results.predictions).filter(
                    ([k]) => k === diseaseFilter
                  );

            return (
              <div key={item.id} className="relative">
                <span className="absolute -left-[25px] top-6 h-3.5 w-3.5 rounded-full border-2 border-card bg-primary sm:-left-[33px]" />
                <Card>
                  <CardContent className="flex flex-col justify-between gap-4 pt-5 md:flex-row md:items-center">
                    <div className="space-y-2.5">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="inline-flex items-center gap-1.5 text-sm font-bold">
                          <Calendar className="h-4 w-4 text-primary" />
                          {new Date(item.created_at).toLocaleDateString(undefined, {
                            year: "numeric",
                            month: "short",
                            day: "numeric",
                          })}
                        </span>
                        <Badge variant="secondary">{item.source.toUpperCase()}</Badge>
                        {item.report_filename && (
                          <span className="text-xs text-muted-foreground">
                            {item.report_filename}
                          </span>
                        )}
                      </div>

                      <div className="flex flex-wrap gap-2">
                        {entries.map(([key, pred]) => (
                          <div
                            key={key}
                            className="flex items-center gap-1.5 rounded-xl bg-muted/50 px-2.5 py-1 text-xs"
                          >
                            <span className="font-semibold">{pred.display_name}:</span>
                            <RiskBadge level={pred.level} percentage={pred.percentage} />
                          </div>
                        ))}
                      </div>
                    </div>

                    <div className="flex shrink-0 flex-wrap items-center gap-2">
                      <Link to={`/assessments/${item.id}`}>
                        <Button variant="outline" size="sm">
                          <Eye className="h-3.5 w-3.5" />
                          <span>{t("history.view")}</span>
                        </Button>
                      </Link>
                      <Button
                        variant="outline"
                        size="sm"
                        loading={downloadingId === item.id}
                        onClick={() => handleDownloadPdf(item.id)}
                        aria-label={`Download PDF report for assessment ${item.id}`}
                      >
                        {downloadingId !== item.id && <Download className="h-3.5 w-3.5" />}
                        <span>
                          {downloadingId === item.id
                            ? t("results.downloadingPdf")
                            : "PDF"}
                        </span>
                      </Button>
                      <Link to={compareHref}>
                        <Button variant="secondary" size="sm">
                          <GitCompare className="h-3.5 w-3.5" />
                          <span>{t("history.compare")}</span>
                        </Button>
                      </Link>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => setDeleteTarget(item)}
                        aria-label={`Delete assessment ${item.id}`}
                        className="text-destructive hover:bg-red-50 dark:hover:bg-red-950/30"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              </div>
            );
          })}
        </div>
      )}

      <DisclaimerBanner />

      <Modal
        open={Boolean(deleteTarget)}
        onClose={() => setDeleteTarget(null)}
        title="Delete this screening record?"
        description="This action permanently removes the selected assessment from your history."
      >
        <div className="flex justify-end gap-2">
          <Button variant="outline" onClick={() => setDeleteTarget(null)}>
            Cancel
          </Button>
          <Button
            variant="destructive"
            loading={deleting}
            onClick={handleConfirmDelete}
          >
            {t("history.delete")}
          </Button>
        </div>
      </Modal>
    </div>
  );
}
