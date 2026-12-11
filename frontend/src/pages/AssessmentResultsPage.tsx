import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  Activity,
  AlertOctagon,
  ArrowDownRight,
  ArrowRight,
  ArrowUpRight,
  CalendarClock,
  CheckCircle2,
  Download,
  GitCompare,
  Hospital,
  RotateCcw,
  ShieldAlert,
  SlidersHorizontal,
  Stethoscope,
  Trash2,
  Utensils,
} from "lucide-react";
import { useTranslation } from "react-i18next";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  Bar,
  BarChart,
  Cell,
  ResponsiveContainer,
  Tooltip as RechartsTooltip,
  XAxis,
  YAxis,
} from "recharts";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { EmptyState } from "@/components/common/EmptyState";
import { MedicalTerm } from "@/components/common/MedicalTerm";
import { RiskBadge } from "@/components/common/RiskBadge";
import { RiskGauge } from "@/components/common/RiskGauge";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Modal } from "@/components/ui/modal";
import { Skeleton } from "@/components/ui/skeleton";
import { useToast } from "@/contexts/ToastContext";
import { useLabReference } from "@/contexts/LabReferenceContext";
import {
  deleteAssessmentApi,
  downloadAssessmentPdf,
  extractApiError,
  getAssessmentApi,
  listAssessmentsApi,
  whatIfAssessmentApi,
  type AssessmentRecord,
  type WhatIfResponse,
} from "@/lib/api";
import { BIOMARKER_SPEC_MAP, WHATIF_SLIDER_SPECS } from "@/lib/biomarkers";
import { cn } from "@/lib/utils";

type ResultTab = "overview" | "plan" | "labs" | "whatif";

export function AssessmentResultsPage({
  defaultTab = "overview",
  useLatestIfNoId = false,
}: {
  defaultTab?: ResultTab;
  useLatestIfNoId?: boolean;
}) {
  const { id } = useParams<{ id: string }>();
  const { t, i18n } = useTranslation();
  const { toast } = useToast();
  const { getLocalizedLab } = useLabReference();
  const navigate = useNavigate();

  const [assessment, setAssessment] = useState<AssessmentRecord | null>(null);
  const [prevAssessmentId, setPrevAssessmentId] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<ResultTab>(defaultTab);
  const [mealView, setMealView] = useState<"veg" | "non_veg">("veg");
  const [deleteOpen, setDeleteOpen] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [pdfLoading, setPdfLoading] = useState(false);

  // What-If state
  const [sliderValues, setSliderValues] = useState<Record<string, number>>({});
  const [whatIfResult, setWhatIfResult] = useState<WhatIfResponse | null>(null);
  const [whatIfLoading, setWhatIfLoading] = useState(false);

  const isTamil = i18n.language === "ta";

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);

    const load = async () => {
      try {
        const list = await listAssessmentsApi();
        let target: AssessmentRecord;
        if (id) {
          target = await getAssessmentApi(id);
        } else if (useLatestIfNoId && list.length > 0) {
          target = list[0];
        } else {
          if (active) {
            setAssessment(null);
            setLoading(false);
          }
          return;
        }

        if (!active) return;
        setAssessment(target);
        const idx = list.findIndex((item) => item.id === target.id);
        setPrevAssessmentId(idx >= 0 && idx + 1 < list.length ? list[idx + 1].id : null);

        // Initialize slider values from stored verified_values
        const initialSliders: Record<string, number> = {};
        WHATIF_SLIDER_SPECS.forEach((s) => {
          const val = target.verified_values[s.key];
          if (typeof val === "number") {
            initialSliders[s.key] = val;
          }
        });
        setSliderValues(initialSliders);
        setMealView(
          target.plan?.diet_plan?.diet_type === "non_veg" ? "non_veg" : "veg"
        );
      } catch (err) {
        if (active) setError(extractApiError(err, "Could not load assessment."));
      } finally {
        if (active) setLoading(false);
      }
    };

    void load();
    return () => {
      active = false;
    };
  }, [id, useLatestIfNoId]);

  // Debounced What-If call when sliders change
  useEffect(() => {
    if (!assessment || activeTab !== "whatif" || Object.keys(sliderValues).length === 0) {
      return;
    }
    const timer = window.setTimeout(async () => {
      setWhatIfLoading(true);
      try {
        const res = await whatIfAssessmentApi(assessment.id, sliderValues);
        setWhatIfResult(res);
      } catch {
        /* keep prior state on transient error */
      } finally {
        setWhatIfLoading(false);
      }
    }, 350);

    return () => window.clearTimeout(timer);
  }, [sliderValues, assessment, activeTab]);

  const activeSliders = useMemo(() => {
    if (!assessment) return [];
    return WHATIF_SLIDER_SPECS.filter(
      (s) => typeof assessment.verified_values[s.key] === "number"
    );
  }, [assessment]);

  const handleResetSliders = () => {
    if (!assessment) return;
    const reset: Record<string, number> = {};
    WHATIF_SLIDER_SPECS.forEach((s) => {
      const val = assessment.verified_values[s.key];
      if (typeof val === "number") reset[s.key] = val;
    });
    setSliderValues(reset);
    setWhatIfResult(null);
  };

  const handleDownloadPdf = async () => {
    if (!assessment) return;
    setPdfLoading(true);
    try {
      await downloadAssessmentPdf(assessment.id, isTamil ? "ta" : "en");
      toast({ variant: "success", title: t("results.pdfDownloaded") });
    } catch (err) {
      toast({
        variant: "error",
        title: t("results.pdfFailed"),
        description: extractApiError(err),
      });
    } finally {
      setPdfLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!assessment) return;
    setDeleting(true);
    try {
      await deleteAssessmentApi(assessment.id);
      toast({ variant: "success", title: "Assessment deleted" });
      navigate("/history");
    } catch (err) {
      toast({
        variant: "error",
        title: "Delete failed",
        description: extractApiError(err),
      });
    } finally {
      setDeleting(false);
      setDeleteOpen(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-24 w-full" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-52 w-full" />
          ))}
        </div>
      </div>
    );
  }

  if (error || !assessment) {
    return (
      <EmptyState
        title={error ? "Unable to load screening" : "No assessment selected"}
        description={error ?? "Complete a lab screening first to view your results and preventive plan."}
        action={
          <Link to="/new-assessment">
            <Button variant="gradient">Start New Screening</Button>
          </Link>
        }
      />
    );
  }

  const { results, plan, verified_values: labs } = assessment;
  const predictions = results.predictions;
  const notPredicted = results.not_predicted || {};
  const summaryText = isTamil ? plan.summary.ta : plan.summary.en;
  const mealPlanMap =
    plan.diet_plan.sample_meal_plans_all?.[mealView] ?? plan.diet_plan.sample_meal_plan;

  return (
    <div className="space-y-6">
      {/* Top Header & Actions */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant="secondary">
              {new Date(assessment.created_at).toLocaleDateString()} ·{" "}
              {assessment.source.toUpperCase()}
            </Badge>
            <Badge variant="outline">Report #{assessment.id}</Badge>
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
            {t("results.title")}
          </h1>
          <p className="max-w-3xl text-sm leading-relaxed text-muted-foreground">
            {summaryText}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            loading={pdfLoading}
            onClick={handleDownloadPdf}
          >
            {!pdfLoading && <Download className="h-4 w-4" />}
            <span>{pdfLoading ? t("results.downloadingPdf") : t("results.downloadPdf")}</span>
          </Button>

          <Link
            to={
              prevAssessmentId
                ? `/compare?a=${prevAssessmentId}&b=${assessment.id}`
                : "/compare"
            }
          >
            <Button variant="outline" size="sm">
              <GitCompare className="h-4 w-4" />
              <span>{t("results.comparePrev")}</span>
            </Button>
          </Link>

          <Button
            variant="ghost"
            size="sm"
            onClick={() => setDeleteOpen(true)}
            className="text-destructive hover:bg-red-50 dark:hover:bg-red-950/30"
          >
            <Trash2 className="h-4 w-4" />
            <span>{t("results.deleteBtn")}</span>
          </Button>
        </div>
      </div>

      {/* High-Risk Consult Doctor Banner */}
      {plan.safety.consult_doctor_prominent && (
        <div
          role="alert"
          className="flex items-start gap-3 rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-950 dark:border-red-800 dark:bg-red-950/50 dark:text-red-100"
        >
          <AlertOctagon className="mt-0.5 h-5 w-5 shrink-0 text-red-600 dark:text-red-400" />
          <div>
            <p className="font-bold">
              {isTamil
                ? plan.safety.primary_call_to_action_ta
                : plan.safety.primary_call_to_action_en}
            </p>
            <p className="mt-1 text-xs opacity-90">
              {isTamil
                ? plan.safety.no_prescription_note_ta
                : plan.safety.no_prescription_note_en}
            </p>
          </div>
        </div>
      )}

      {/* Tabs */}
      <div
        role="tablist"
        aria-label="Assessment sections"
        className="flex flex-wrap gap-2 border-b border-border pb-3"
      >
        {(
          [
            { id: "overview", label: t("results.tabs.overview") },
            { id: "plan", label: t("results.tabs.plan") },
            { id: "labs", label: t("results.tabs.labs") },
            { id: "whatif", label: t("results.tabs.whatif") },
          ] as const
        ).map((tab) => (
          <button
            key={tab.id}
            role="tab"
            type="button"
            aria-selected={activeTab === tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={cn(
              "rounded-xl px-4 py-2 text-sm font-semibold transition-colors",
              activeTab === tab.id
                ? "med-gradient text-white shadow-sm"
                : "bg-card text-muted-foreground hover:bg-muted hover:text-foreground"
            )}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* TAB 1: OVERVIEW */}
      {activeTab === "overview" && (
        <div className="space-y-6">
          <div className="grid gap-5 lg:grid-cols-2">
            {Object.entries(predictions).map(([diseaseKey, pred]) => {
              const guidance = plan.per_disease?.[diseaseKey];
              const chartData = pred.top_factors.slice(0, 5).map((f) => {
                const localized = getLocalizedLab(f.feature, f.display_name);
                return {
                  name: localized.label.split(" (")[0],
                  impact: Number(f.impact.toFixed(3)),
                  fill: f.direction === "increases_risk" ? "#ef4444" : "#10b981",
                };
              });

              return (
                <Card key={diseaseKey} className="overflow-hidden">
                  <CardContent className="space-y-5 pt-6">
                    <div className="flex flex-col items-center gap-4 sm:flex-row sm:items-start">
                      <div className="w-full shrink-0 sm:w-52">
                        <RiskGauge
                          title={
                            isTamil && guidance
                              ? guidance.display_name_ta
                              : pred.display_name
                          }
                          percentage={pred.percentage}
                          level={pred.level}
                          subtitle={`Model: ${pred.model}`}
                        />
                      </div>

                      <div className="flex-1 space-y-3">
                        <div>
                          <p className="text-xs font-bold uppercase tracking-wider text-primary">
                            {t("results.whatThisMeans")}
                          </p>
                          <p className="mt-1 text-sm leading-relaxed">
                            {guidance
                              ? isTamil
                                ? guidance.why_ta
                                : guidance.why_en
                              : ""}
                          </p>
                        </div>

                        <div>
                          <p className="text-xs font-bold uppercase tracking-wider text-primary">
                            {t("results.whatToDoNext")}
                          </p>
                          <p className="mt-1 text-sm leading-relaxed text-muted-foreground">
                            {guidance
                              ? isTamil
                                ? guidance.what_to_do_ta
                                : guidance.what_to_do_en
                              : ""}
                          </p>
                        </div>
                      </div>
                    </div>

                    {/* Top Factors + SHAP Bar Chart */}
                    <div className="grid gap-4 border-t border-border pt-4 sm:grid-cols-2">
                      <div className="space-y-2">
                        <p className="text-xs font-bold text-muted-foreground">
                          {t("results.keyFactorsTitle")}
                        </p>
                        {pred.top_factors.slice(0, 4).map((factor) => {
                          const up = factor.direction === "increases_risk";
                          const localized = getLocalizedLab(
                            factor.feature,
                            factor.display_name
                          );
                          return (
                            <div
                              key={factor.feature}
                              className="flex items-center justify-between gap-2 rounded-xl bg-muted/50 px-3 py-1.5 text-xs"
                            >
                              <span className="truncate font-medium">
                                {localized.description ? (
                                  <MedicalTerm
                                    term={localized.label}
                                    definition={localized.description}
                                  />
                                ) : (
                                  localized.label
                                )}
                                :{" "}
                                <strong>
                                  {factor.value} {factor.unit}
                                </strong>
                              </span>
                              <span
                                className={cn(
                                  "inline-flex shrink-0 items-center gap-0.5 font-semibold",
                                  up ? "text-red-600 dark:text-red-400" : "text-emerald-600 dark:text-emerald-400"
                                )}
                              >
                                {up ? (
                                  <ArrowUpRight className="h-3.5 w-3.5" />
                                ) : (
                                  <ArrowDownRight className="h-3.5 w-3.5" />
                                )}
                                {up ? "Raises" : "Lowers"}
                              </span>
                            </div>
                          );
                        })}
                      </div>

                      <div className="h-40 w-full">
                        <p className="mb-1 text-xs font-bold text-muted-foreground">
                          {t("results.shapChartTitle")}
                        </p>
                        <ResponsiveContainer width="100%" height="90%">
                          <BarChart
                            data={chartData}
                            layout="vertical"
                            margin={{ top: 4, right: 10, left: 4, bottom: 4 }}
                          >
                            <XAxis type="number" hide />
                            <YAxis
                              type="category"
                              dataKey="name"
                              width={95}
                              tick={{ fontSize: 10 }}
                            />
                            <RechartsTooltip />
                            <Bar dataKey="impact" radius={[4, 4, 4, 4]}>
                              {chartData.map((entry, idx) => (
                                <Cell key={idx} fill={entry.fill} />
                              ))}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>

          {Object.keys(notPredicted).length > 0 && (
            <Card className="border-dashed">
              <CardHeader>
                <CardTitle className="text-base">
                  Diseases not screened due to missing lab values
                </CardTitle>
              </CardHeader>
              <CardContent className="grid gap-3 sm:grid-cols-2">
                {Object.values(notPredicted).map((item) => (
                  <div
                    key={item.disease}
                    className="rounded-xl border border-border bg-muted/40 p-3 text-xs"
                  >
                    <p className="font-bold">{item.display_name}</p>
                    <p className="mt-1 text-muted-foreground">{item.reason}</p>
                  </div>
                ))}
              </CardContent>
            </Card>
          )}
        </div>
      )}

      {/* TAB 2: PREVENTIVE PLAN */}
      {activeTab === "plan" && (
        <div className="space-y-6">
          {/* Diet Plan */}
          <Card>
            <CardHeader>
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2.5">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-accent text-accent-foreground">
                    <Utensils className="h-5 w-5" />
                  </div>
                  <div>
                    <CardTitle>{t("results.dietTitle")}</CardTitle>
                    <CardDescription>
                      Tailored for Indian meals and your risk profile
                    </CardDescription>
                  </div>
                </div>
                <div className="flex rounded-xl border border-border p-1">
                  {(["veg", "non_veg"] as const).map((mode) => (
                    <button
                      key={mode}
                      type="button"
                      onClick={() => setMealView(mode)}
                      className={cn(
                        "rounded-lg px-3 py-1 text-xs font-semibold transition-colors",
                        mealView === mode
                          ? "bg-primary text-primary-foreground"
                          : "text-muted-foreground hover:text-foreground"
                      )}
                    >
                      {mode === "veg" ? "Veg Plan" : "Non-Veg Plan"}
                    </button>
                  ))}
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-5">
              {plan.diet_plan.potassium_caution && (
                <div className="rounded-xl border border-amber-300 bg-amber-50 p-3 text-xs font-medium text-amber-950 dark:border-amber-800 dark:bg-amber-950/40 dark:text-amber-100">
                  {t("results.potassiumWarning")}
                </div>
              )}

              <div className="grid gap-4 md:grid-cols-3">
                <div className="rounded-2xl border border-emerald-200 bg-emerald-50/60 p-4 dark:border-emerald-900 dark:bg-emerald-950/30">
                  <h4 className="text-sm font-bold text-emerald-800 dark:text-emerald-300">
                    {t("results.eatMore")}
                  </h4>
                  <ul className="mt-2.5 space-y-2 text-xs leading-relaxed">
                    {plan.diet_plan.eat_more.map((item, i) => (
                      <li key={i} className="flex gap-2">
                        <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-600" />
                        <span>{isTamil ? item.ta : item.en}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="rounded-2xl border border-amber-200 bg-amber-50/60 p-4 dark:border-amber-900 dark:bg-amber-950/30">
                  <h4 className="text-sm font-bold text-amber-800 dark:text-amber-300">
                    {t("results.limit")}
                  </h4>
                  <ul className="mt-2.5 space-y-2 text-xs leading-relaxed">
                    {plan.diet_plan.limit.map((item, i) => (
                      <li key={i}>• {isTamil ? item.ta : item.en}</li>
                    ))}
                  </ul>
                </div>

                <div className="rounded-2xl border border-red-200 bg-red-50/60 p-4 dark:border-red-900 dark:bg-red-950/30">
                  <h4 className="text-sm font-bold text-red-800 dark:text-red-300">
                    {t("results.avoid")}
                  </h4>
                  <ul className="mt-2.5 space-y-2 text-xs leading-relaxed">
                    {plan.diet_plan.avoid.map((item, i) => (
                      <li key={i}>• {isTamil ? item.ta : item.en}</li>
                    ))}
                  </ul>
                </div>
              </div>

              <div>
                <h4 className="mb-3 text-sm font-bold">{t("results.sampleDay")}</h4>
                <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
                  {Object.entries(mealPlanMap).map(([slot, textObj]) => (
                    <div
                      key={slot}
                      className="rounded-2xl border border-border bg-muted/40 p-3.5"
                    >
                      <p className="text-[11px] font-bold uppercase tracking-wider text-primary">
                        {slot.replace("_", " ")}
                      </p>
                      <p className="mt-1.5 text-xs leading-relaxed">
                        {isTamil ? textObj.ta : textObj.en}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Activity + Lifestyle Targets */}
          <div className="grid gap-5 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Activity className="h-5 w-5 text-primary" />
                  <span>{t("results.activityTitle")}</span>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3 text-sm">
                <div className="flex flex-wrap gap-2">
                  <Badge variant="secondary">
                    {plan.activity_plan.weekly_minutes} min / week
                  </Badge>
                  <Badge variant="outline">
                    {plan.activity_plan.strength_days_per_week} strength days/week
                  </Badge>
                </div>
                <p className="leading-relaxed">
                  {isTamil
                    ? plan.activity_plan.schedule_ta
                    : plan.activity_plan.schedule_en}
                </p>
                <p className="rounded-xl bg-muted/60 p-3 text-xs text-muted-foreground">
                  {isTamil
                    ? plan.activity_plan.safety_note_ta
                    : plan.activity_plan.safety_note_en}
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>{t("results.targetsTitle")}</CardTitle>
              </CardHeader>
              <CardContent className="grid grid-cols-2 gap-3 text-xs">
                <div className="rounded-xl bg-muted/50 p-3">
                  <p className="text-muted-foreground">Target BMI</p>
                  <p className="mt-1 font-bold">
                    {plan.lifestyle_targets.target_bmi_range}
                  </p>
                </div>
                <div className="rounded-xl bg-muted/50 p-3">
                  <p className="text-muted-foreground">Daily Salt Limit</p>
                  <p className="mt-1 font-bold">{plan.lifestyle_targets.salt_limit}</p>
                </div>
                <div className="rounded-xl bg-muted/50 p-3">
                  <p className="text-muted-foreground">Steps Target</p>
                  <p className="mt-1 font-bold">
                    {plan.lifestyle_targets.daily_steps_target}
                  </p>
                </div>
                <div className="rounded-xl bg-muted/50 p-3">
                  <p className="text-muted-foreground">Sleep Goal</p>
                  <p className="mt-1 font-bold">{plan.lifestyle_targets.sleep_hours}</p>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Retest Timeline + Specialists */}
          <div className="grid gap-5 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <CalendarClock className="h-5 w-5 text-primary" />
                  <span>{t("results.retestTitle")}</span>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {plan.retest_schedule.map((item) => (
                  <div
                    key={item.disease}
                    className="flex items-start justify-between gap-3 rounded-xl border border-border p-3"
                  >
                    <div>
                      <p className="text-sm font-bold">
                        {isTamil ? item.test_ta : item.test_en}
                      </p>
                      <p className="text-xs text-muted-foreground">
                        {isTamil ? item.when_ta : item.when_en}
                      </p>
                    </div>
                    <RiskBadge level={item.risk_level as "Low" | "Moderate" | "High"} />
                  </div>
                ))}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Stethoscope className="h-5 w-5 text-primary" />
                  <span>{t("results.specialistsTitle")}</span>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {plan.specialist_recommendations.map((sp) => (
                  <div
                    key={`${sp.disease}-${sp.specialist_en}`}
                    className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border p-3"
                  >
                    <div>
                      <p className="text-sm font-bold">
                        {isTamil ? sp.specialist_ta : sp.specialist_en}
                      </p>
                      <p className="text-xs capitalize text-muted-foreground">
                        Urgency: <strong>{sp.urgency}</strong>
                      </p>
                    </div>
                    <div className="flex gap-2">
                      <Link to={`/hospitals?specialty=${encodeURIComponent(sp.specialist_en)}`}>
                        <Button variant="outline" size="sm">
                          <Hospital className="h-3.5 w-3.5" />
                          <span>{t("results.findHospitals")}</span>
                        </Button>
                      </Link>
                      <Link to={`/appointments?specialty=${encodeURIComponent(sp.specialist_en)}`}>
                        <Button variant="secondary" size="sm">
                          <span>{t("results.bookDemo")}</span>
                        </Button>
                      </Link>
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>

          {/* Warning Signs */}
          <Card className="border-red-200 bg-red-50/70 dark:border-red-900 dark:bg-red-950/30">
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-red-900 dark:text-red-200">
                <ShieldAlert className="h-5 w-5 text-red-600" />
                <span>{t("results.warningSignsTitle")}</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm text-red-950 dark:text-red-100">
              {plan.warning_signs.map((w, idx) => (
                <p key={idx}>• {isTamil ? w.ta : w.en}</p>
              ))}
            </CardContent>
          </Card>
        </div>
      )}

      {/* TAB 3: LAB VALUES */}
      {activeTab === "labs" && (
        <Card>
          <CardHeader>
            <CardTitle>Verified Biomarkers &amp; Normal Ranges</CardTitle>
            <CardDescription>
              Hover or focus any biomarker name for a plain-language explanation.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {Object.entries(labs).map(([key, val]) => {
              const spec = BIOMARKER_SPEC_MAP[key];
              if (!spec) return null;
              const localized = getLocalizedLab(key, spec.label);
              const status =
                val < spec.normalMin
                  ? "low"
                  : val > spec.normalMax
                  ? "high"
                  : "normal";
              const span = Math.max(spec.normalMax - spec.normalMin, 1);
              const barPct = Math.max(
                4,
                Math.min(
                  96,
                  ((val - (spec.normalMin - span * 0.5)) / (span * 2)) * 100
                )
              );

              return (
                <div
                  key={key}
                  className="grid items-center gap-3 rounded-2xl border border-border p-4 sm:grid-cols-12"
                >
                  <div className="sm:col-span-4">
                    <div className="text-sm font-semibold">
                      <MedicalTerm
                        term={localized.label}
                        definition={localized.description || spec.tooltip}
                      />
                    </div>
                    <p className="text-xs text-muted-foreground">
                      Normal: {localized.normalRange ?? spec.normalRange}
                    </p>
                  </div>

                  <div className="text-sm font-bold sm:col-span-2">
                    {val} <span className="text-xs font-normal text-muted-foreground">{spec.unit}</span>
                  </div>

                  <div className="sm:col-span-4">
                    <div className="relative h-2.5 w-full rounded-full bg-muted">
                      <div
                        className="absolute inset-y-0 rounded-full bg-emerald-500/35"
                        style={{ left: "25%", width: "50%" }}
                      />
                      <div
                        className={cn(
                          "absolute top-1/2 h-4 w-4 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-white shadow",
                          status === "normal"
                            ? "bg-emerald-600"
                            : status === "high"
                            ? "bg-red-500"
                            : "bg-amber-500"
                        )}
                        style={{ left: `${barPct}%` }}
                      />
                    </div>
                  </div>

                  <div className="flex justify-end sm:col-span-2">
                    <Badge
                      variant={
                        status === "normal"
                          ? "low"
                          : status === "high"
                          ? "high"
                          : "moderate"
                      }
                    >
                      {status === "normal"
                        ? t("results.labStatusNormal")
                        : status === "high"
                        ? t("results.labStatusHigh")
                        : t("results.labStatusLow")}
                    </Badge>
                  </div>
                </div>
              );
            })}
          </CardContent>
        </Card>
      )}

      {/* TAB 4: WHAT-IF SIMULATOR */}
      {activeTab === "whatif" && (
        <div className="grid gap-6 lg:grid-cols-12">
          <Card className="lg:col-span-5">
            <CardHeader>
              <div className="flex items-center justify-between gap-2">
                <div>
                  <CardTitle className="flex items-center gap-2">
                    <SlidersHorizontal className="h-5 w-5 text-primary" />
                    <span>{t("results.whatIfTitle")}</span>
                  </CardTitle>
                  <CardDescription>{t("results.whatIfSubtitle")}</CardDescription>
                </div>
                <Button variant="ghost" size="sm" onClick={handleResetSliders}>
                  <RotateCcw className="h-3.5 w-3.5" />
                  Reset
                </Button>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              {activeSliders.map((slider) => {
                const currentVal = sliderValues[slider.key] ?? slider.min;
                return (
                  <div key={slider.key} className="space-y-1.5">
                    <div className="flex items-center justify-between text-xs font-semibold">
                      <span>{slider.label}</span>
                      <span className="text-primary">
                        {currentVal} {slider.unit}
                      </span>
                    </div>
                    <input
                      type="range"
                      min={slider.min}
                      max={slider.max}
                      step={slider.step}
                      aria-label={slider.label}
                      value={currentVal}
                      onChange={(e) =>
                        setSliderValues((prev) => ({
                          ...prev,
                          [slider.key]: Number(e.target.value),
                        }))
                      }
                      className="h-2 w-full cursor-pointer accent-teal-700"
                    />
                  </div>
                );
              })}
            </CardContent>
          </Card>

          <div className="space-y-4 lg:col-span-7">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold">
                Simulated Risk Impact {whatIfLoading ? "(Updating...)" : ""}
              </h3>
              <Badge variant="outline">Not saved to history</Badge>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              {Object.entries(predictions).map(([diseaseKey, basePred]) => {
                const sim = whatIfResult?.diseases?.[diseaseKey];
                const afterPct = sim ? sim.new_percentage : basePred.percentage;
                const afterLevel = sim ? sim.new_level : basePred.level;
                const status = sim?.status ?? "same";

                return (
                  <motion.div
                    key={diseaseKey}
                    layout
                    className="rounded-2xl border border-border bg-card p-5 med-card-shadow"
                  >
                    <div className="flex items-center justify-between">
                      <h4 className="font-bold">{basePred.display_name}</h4>
                      <Badge
                        variant={
                          status === "improved"
                            ? "low"
                            : status === "worsened"
                            ? "high"
                            : "outline"
                        }
                      >
                        {status === "improved"
                          ? "Improved"
                          : status === "worsened"
                          ? "Higher"
                          : "Unchanged"}
                      </Badge>
                    </div>

                    <div className="mt-4 flex items-center gap-3 text-sm">
                      <div className="rounded-xl bg-muted/60 px-3 py-2 text-center">
                        <p className="text-[10px] uppercase text-muted-foreground">
                          {t("results.beforeLabel")}
                        </p>
                        <p className="text-lg font-bold">{basePred.percentage}%</p>
                      </div>
                      <ArrowRight className="h-4 w-4 text-muted-foreground" />
                      <div className="rounded-xl bg-accent/60 px-3 py-2 text-center">
                        <p className="text-[10px] uppercase text-muted-foreground">
                          {t("results.afterLabel")}
                        </p>
                        <p className="text-lg font-extrabold">{afterPct}%</p>
                      </div>
                      <div className="ml-auto">
                        <RiskBadge level={afterLevel} />
                      </div>
                    </div>

                    <p className="mt-3 text-xs text-muted-foreground">
                      Risk goes from {basePred.percentage}% to {afterPct}%.
                    </p>
                  </motion.div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      <DisclaimerBanner />

      <Modal
        open={deleteOpen}
        onClose={() => setDeleteOpen(false)}
        title={t("results.deleteConfirmTitle")}
        description={t("results.deleteConfirmDesc")}
      >
        <div className="flex justify-end gap-2">
          <Button variant="outline" onClick={() => setDeleteOpen(false)}>
            Cancel
          </Button>
          <Button variant="destructive" loading={deleting} onClick={handleDelete}>
            {t("results.deleteBtn")}
          </Button>
        </div>
      </Modal>
    </div>
  );
}
