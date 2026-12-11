import { useEffect, useMemo, useState } from "react";
import {
  ArrowDownRight,
  ArrowRight,
  ArrowUpRight,
  GitCompare,
  Minus,
} from "lucide-react";
import { useTranslation } from "react-i18next";
import { Link, useSearchParams } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { EmptyState } from "@/components/common/EmptyState";
import { MedicalTerm } from "@/components/common/MedicalTerm";
import { RiskBadge } from "@/components/common/RiskBadge";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useLabReference } from "@/contexts/LabReferenceContext";
import {
  compareAssessmentsApi,
  listAssessmentsApi,
  type AssessmentRecord,
  type CompareResponse,
} from "@/lib/api";
import { BIOMARKER_SPEC_MAP } from "@/lib/biomarkers";

export function ComparePage() {
  const { t } = useTranslation();
  const { getLocalizedLab } = useLabReference();
  const [searchParams, setSearchParams] = useSearchParams();

  const [assessments, setAssessments] = useState<AssessmentRecord[]>([]);
  const [idA, setIdA] = useState<number | null>(null);
  const [idB, setIdB] = useState<number | null>(null);
  const [comparison, setComparison] = useState<CompareResponse | null>(null);
  const [loadingList, setLoadingList] = useState(true);
  const [loadingCompare, setLoadingCompare] = useState(false);

  useEffect(() => {
    let active = true;
    listAssessmentsApi()
      .then((rows) => {
        if (!active) return;
        setAssessments(rows);
        if (rows.length >= 2) {
          const paramA = Number(searchParams.get("a"));
          const paramB = Number(searchParams.get("b"));
          const validA = rows.some((r) => r.id === paramA)
            ? paramA
            : rows[rows.length - 1].id; // earliest
          const validB = rows.some((r) => r.id === paramB)
            ? paramB
            : rows[0].id; // latest
          setIdA(validA);
          setIdB(validB);
        }
      })
      .catch(() => {
        if (active) setAssessments([]);
      })
      .finally(() => {
        if (active) setLoadingList(false);
      });

    return () => {
      active = false;
    };
  }, [searchParams]);

  useEffect(() => {
    if (!idA || !idB) return;
    let active = true;
    setLoadingCompare(true);
    compareAssessmentsApi(idA, idB)
      .then((res) => {
        if (active) setComparison(res);
      })
      .catch(() => {
        if (active) setComparison(null);
      })
      .finally(() => {
        if (active) setLoadingCompare(false);
      });
    return () => {
      active = false;
    };
  }, [idA, idB]);

  const handleSelectChange = (which: "a" | "b", value: number) => {
    const nextA = which === "a" ? value : idA;
    const nextB = which === "b" ? value : idB;
    if (which === "a") setIdA(value);
    else setIdB(value);
    if (nextA && nextB) {
      setSearchParams({ a: String(nextA), b: String(nextB) });
    }
  };

  const plainSummary = useMemo(() => {
    if (!comparison) return "";
    const improved: string[] = [];
    const worsened: string[] = [];
    Object.values(comparison.disease_changes).forEach((d) => {
      if (d.status === "improved") {
        improved.push(`${d.display_name} (${d.before_percentage}% → ${d.after_percentage}%)`);
      } else if (d.status === "worsened") {
        worsened.push(`${d.display_name} (${d.before_percentage}% → ${d.after_percentage}%)`);
      }
    });

    const parts: string[] = [];
    if (improved.length > 0) {
      parts.push(
        `Great progress: risk improved for ${improved.join(", ")}. Keeping these habits helps protect your long-term organ health.`
      );
    }
    if (worsened.length > 0) {
      parts.push(
        `Attention needed: risk increased for ${worsened.join(", ")}. Review the changed biomarkers below and discuss them with your doctor.`
      );
    }
    if (parts.length === 0) {
      parts.push(
        "Your screening percentages stayed broadly stable between these two reports."
      );
    }
    return parts.join(" ");
  }, [comparison]);

  if (loadingList) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-24 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  if (assessments.length < 2) {
    return (
      <EmptyState
        icon={<GitCompare className="h-7 w-7" />}
        title={t("compare.emptyTitle")}
        description={t("compare.emptyDesc")}
        action={
          <Link to="/new-assessment">
            <Button variant="gradient">Start Another Screening</Button>
          </Link>
        }
      />
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
          {t("compare.title")}
        </h1>
        <p className="mt-1 text-sm text-muted-foreground">
          {t("compare.subtitle")}
        </p>
      </div>

      {/* Report Selectors */}
      <Card>
        <CardContent className="grid gap-4 pt-5 sm:grid-cols-2">
          <div>
            <label className="mb-1.5 block text-xs font-semibold text-muted-foreground">
              {t("compare.baselineLabel")}
            </label>
            <select
              aria-label={t("compare.baselineLabel")}
              value={idA ?? ""}
              onChange={(e) => handleSelectChange("a", Number(e.target.value))}
              className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm font-medium"
            >
              {assessments.map((row) => (
                <option key={row.id} value={row.id}>
                  Report #{row.id} — {new Date(row.created_at).toLocaleDateString()} ({row.source.toUpperCase()})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-muted-foreground">
              {t("compare.followupLabel")}
            </label>
            <select
              aria-label={t("compare.followupLabel")}
              value={idB ?? ""}
              onChange={(e) => handleSelectChange("b", Number(e.target.value))}
              className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm font-medium"
            >
              {assessments.map((row) => (
                <option key={row.id} value={row.id}>
                  Report #{row.id} — {new Date(row.created_at).toLocaleDateString()} ({row.source.toUpperCase()})
                </option>
              ))}
            </select>
          </div>
        </CardContent>
      </Card>

      {loadingCompare ? (
        <Skeleton className="h-64 w-full" />
      ) : comparison ? (
        <>
          {/* Plain-language Summary */}
          <Card className="border-primary/25 bg-accent/30">
            <CardHeader className="pb-2">
              <CardTitle className="text-base">{t("compare.summaryTitle")}</CardTitle>
            </CardHeader>
            <CardContent className="text-sm leading-relaxed">
              {plainSummary}
            </CardContent>
          </Card>

          {/* Side-by-side Disease Risk Cards */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {Object.entries(comparison.disease_changes).map(([diseaseKey, d]) => {
              const badgeVariant =
                d.status === "improved"
                  ? "low"
                  : d.status === "worsened"
                  ? "high"
                  : "outline";
              const statusText =
                d.status === "improved"
                  ? t("compare.improved")
                  : d.status === "worsened"
                  ? t("compare.worsened")
                  : t("compare.same");

              return (
                <Card key={diseaseKey}>
                  <CardContent className="space-y-3 pt-5">
                    <div className="flex items-center justify-between gap-2">
                      <h3 className="font-bold">{d.display_name}</h3>
                      <Badge variant={badgeVariant}>
                        {d.status === "improved" ? (
                          <ArrowDownRight className="h-3.5 w-3.5" />
                        ) : d.status === "worsened" ? (
                          <ArrowUpRight className="h-3.5 w-3.5" />
                        ) : (
                          <Minus className="h-3.5 w-3.5" />
                        )}
                        <span>{statusText}</span>
                      </Badge>
                    </div>

                    <div className="flex items-center justify-between rounded-xl bg-muted/50 px-3 py-2.5 text-sm">
                      <div>
                        <p className="text-[10px] uppercase text-muted-foreground">
                          Before
                        </p>
                        <p className="font-bold">{d.before_percentage}%</p>
                      </div>
                      <ArrowRight className="h-4 w-4 text-muted-foreground" />
                      <div className="text-right">
                        <p className="text-[10px] uppercase text-muted-foreground">
                          After
                        </p>
                        <p className="text-base font-extrabold">{d.after_percentage}%</p>
                      </div>
                    </div>

                    <div className="flex items-center justify-between text-xs text-muted-foreground">
                      <span>
                        Delta:{" "}
                        <strong
                          className={
                            d.delta_percentage < 0
                              ? "text-emerald-600 dark:text-emerald-400"
                              : d.delta_percentage > 0
                              ? "text-red-600 dark:text-red-400"
                              : ""
                          }
                        >
                          {d.delta_percentage > 0 ? "+" : ""}
                          {d.delta_percentage}%
                        </strong>
                      </span>
                      <RiskBadge level={d.after_level} />
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>

          {/* Changed Lab Values Table */}
          <Card>
            <CardHeader>
              <CardTitle>{t("compare.labTableTitle")}</CardTitle>
              <CardDescription>
                Biomarker differences from Report #{comparison.assessment_a.id} to Report #{comparison.assessment_b.id}
              </CardDescription>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              <table className="w-full min-w-[540px] text-left text-sm">
                <thead>
                  <tr className="border-b border-border text-xs uppercase text-muted-foreground">
                    <th className="py-3 pr-4">Biomarker</th>
                    <th className="py-3 pr-4">Before</th>
                    <th className="py-3 pr-4">After</th>
                    <th className="py-3 pr-4">Delta</th>
                    <th className="py-3">Change</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {Object.entries(comparison.lab_changes)
                    .filter(([, item]) => item.before !== null || item.after !== null)
                    .map(([key, item]) => {
                      const spec = BIOMARKER_SPEC_MAP[key];
                      const localized = getLocalizedLab(key, spec?.label ?? key);
                      const unit = spec?.unit ?? "";
                      return (
                        <tr key={key}>
                          <td className="py-3 pr-4 font-medium">
                            {spec || localized.description ? (
                              <MedicalTerm
                                term={localized.label}
                                definition={localized.description || spec?.tooltip || ""}
                              />
                            ) : (
                              localized.label
                            )}
                          </td>
                          <td className="py-3 pr-4 text-muted-foreground">
                            {item.before !== null ? `${item.before} ${unit}` : "—"}
                          </td>
                          <td className="py-3 pr-4 font-semibold">
                            {item.after !== null ? `${item.after} ${unit}` : "—"}
                          </td>
                          <td className="py-3 pr-4">
                            {item.delta !== null
                              ? `${item.delta > 0 ? "+" : ""}${item.delta} ${unit}`
                              : "—"}
                          </td>
                          <td className="py-3">
                            {item.percent_change !== null ? (
                              <Badge variant="outline">
                                {item.percent_change > 0 ? "+" : ""}
                                {item.percent_change}%
                              </Badge>
                            ) : (
                              "—"
                            )}
                          </td>
                        </tr>
                      );
                    })}
                </tbody>
              </table>
            </CardContent>
          </Card>
        </>
      ) : null}

      <DisclaimerBanner />
    </div>
  );
}
