import * as React from "react";
import { useEffect, useState } from "react";
import {
  AlertCircle,
  BrainCircuit,
  Database,
  HeartPulse,
  Layers,
  ShieldAlert,
  Sparkles,
} from "lucide-react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { LanguageToggle } from "@/components/common/LanguageToggle";
import { ThemeToggle } from "@/components/common/ThemeToggle";
import { AppShell } from "@/components/layout/AppShell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useAuth } from "@/contexts/AuthContext";
import { getModelReferenceApi, type ModelReferenceResponse } from "@/lib/api";

function PublicWrapper({ children }: { children: React.ReactNode }) {
  const { user } = useAuth();
  if (user) {
    return <AppShell>{children}</AppShell>;
  }
  return (
    <div className="min-h-screen bg-background text-foreground">
      <header className="sticky top-0 z-30 border-b border-border bg-card/85 backdrop-blur-md">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="med-gradient flex h-9 w-9 items-center justify-center rounded-xl text-white">
              <HeartPulse className="h-5 w-5" aria-hidden="true" />
            </div>
            <span className="text-base font-extrabold tracking-tight">MedRisk AI</span>
          </Link>
          <div className="flex items-center gap-2">
            <LanguageToggle />
            <ThemeToggle />
            <Link to="/login">
              <Button variant="ghost" size="sm">
                Sign In
              </Button>
            </Link>
            <Link to="/register">
              <Button variant="gradient" size="sm">
                Get Started
              </Button>
            </Link>
          </div>
        </div>
      </header>
      <main id="main-content" className="mx-auto max-w-5xl px-4 py-8 sm:px-6">
        {children}
      </main>
    </div>
  );
}

export function ModelMethodPage() {
  const { i18n } = useTranslation();
  const isTa = i18n.language === "ta";
  const [data, setData] = useState<ModelReferenceResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    getModelReferenceApi()
      .then((res) => {
        if (active) setData(res);
      })
      .catch(() => {
        /* fallback copy shown below */
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <PublicWrapper>
      <div className="space-y-6">
        <div className="space-y-2">
          <Badge variant="outline">
            {isTa ? "AI வெளிப்படைத்தன்மை & முறை" : "AI Transparency & Methodology"}
          </Badge>
          <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
            {isTa
              ? "MedRisk AI எவ்வாறு செயல்படுகிறது?"
              : "How MedRisk AI Works — Models, Data & Limits"}
          </h1>
          <p className="max-w-3xl text-sm leading-relaxed text-muted-foreground">
            {isTa
              ? "மருத்துவ அறிவு இல்லாதவர்களும் புரிந்துகொள்ளும் வகையில் எங்கள் பரிசோதனை மாதிரிகள் எவ்வாறு கணக்கிடுகின்றன, எந்தத் தரவுகளில் பயிற்சி பெற்றன, மற்றும் அவற்றின் வரம்புகள் என்ன என்பதை இங்கே காணலாம்."
              : "A clear, honest guide for patients and clinical reviewers explaining how risk percentages are computed, why SHAP reasons appear, what public datasets trained the models, and where AI screening stops."}
          </p>
        </div>

        {/* 4-Stage Pipeline */}
        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Layers className="h-5 w-5 text-primary" aria-hidden="true" />
                <span>1. Hybrid OCR & Unit Normalization</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="text-sm text-muted-foreground">
              Uploaded PDF/image reports are parsed via <strong>pdfplumber</strong> (selectable PDFs) or preprocessed with <strong>OpenCV</strong> (grayscale, deskew, adaptive thresholding) + <strong>Tesseract OCR</strong>, converted to standard clinical units, and always verified by you before scoring.
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <BrainCircuit className="h-5 w-5 text-primary" aria-hidden="true" />
                <span>2. Calibrated Multi-Model ML Pipeline</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="text-sm text-muted-foreground">
              For each disease, Logistic Regression, Random Forest, and XGBoost are compared using 5-fold stratified cross-validation (prioritizing <strong>screening recall</strong> alongside ROC-AUC) and calibrated with Platt scaling (<code>CalibratedClassifierCV</code>) so risk percentages are meaningful.
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Sparkles className="h-5 w-5 text-primary" aria-hidden="true" />
                <span>3. Plain-Language SHAP Explainability</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="text-sm text-muted-foreground">
              <strong>SHAP (SHapley Additive exPlanations)</strong> measures how each lab value (e.g., high fasting glucose or normal creatinine) pushed your personal risk score upward or downward—translated into everyday English and Tamil sentences instead of raw math.
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Database className="h-5 w-5 text-primary" aria-hidden="true" />
                <span>4. Rule-Based Preventive Guidance</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="text-sm text-muted-foreground">
              Personalized diet, activity, retest intervals, warning signs, and specialist referrals are generated deterministically by reviewed rules grounded in <strong>WHO, ICMR-NIN, ADA, AHA, and KDIGO</strong> public guidelines—no unverified generative hallucinations or drug prescriptions.
            </CardContent>
          </Card>
        </div>

        {/* Datasets & Accuracy Metrics */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">
              Training Datasets & Held-Out Benchmark Performance
            </CardTitle>
            <CardDescription>
              Models only use biomarkers realistic for routine lab reports (invasive hospital-only tests are excluded). Risk bands: Low (&lt;33%), Moderate (33%–66%), High (&gt;66%).
            </CardDescription>
          </CardHeader>
          <CardContent className="overflow-x-auto">
            {loading ? (
              <Skeleton className="h-44 w-full" />
            ) : (
              <table className="w-full min-w-[680px] border-collapse text-left text-sm">
                <thead>
                  <tr className="border-b border-border text-xs uppercase text-muted-foreground">
                    <th className="py-2.5 pr-4">Disease</th>
                    <th className="py-2.5 pr-4">Public Dataset</th>
                    <th className="py-2.5 pr-4">Model</th>
                    <th className="py-2.5 pr-4">Accuracy</th>
                    <th className="py-2.5 pr-4">Recall (Screening)</th>
                    <th className="py-2.5">ROC-AUC</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border/70">
                  {(data?.models ?? []).map((m) => {
                    const bt = m.metrics?.best_test ?? {};
                    return (
                      <tr key={m.disease}>
                        <td className="py-2.5 pr-4 font-semibold">{m.display_name}</td>
                        <td className="py-2.5 pr-4 text-xs text-muted-foreground">
                          {m.dataset_source} ({m.dataset_rows} rows)
                        </td>
                        <td className="py-2.5 pr-4">
                          <Badge variant="outline">{m.best_model}</Badge>
                        </td>
                        <td className="py-2.5 pr-4">{(bt.accuracy * 100).toFixed(1)}%</td>
                        <td className="py-2.5 pr-4 font-bold text-primary">
                          {(bt.recall * 100).toFixed(1)}%
                        </td>
                        <td className="py-2.5 font-semibold">{bt.roc_auc.toFixed(3)}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </CardContent>
        </Card>

        {/* Honest Limitations */}
        <Card className="border-amber-200 bg-amber-50/50 dark:border-amber-900 dark:bg-amber-950/20">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base text-amber-900 dark:text-amber-200">
              <ShieldAlert className="h-5 w-5" aria-hidden="true" />
              <span>Important Limitations</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm text-amber-950/90 dark:text-amber-100/90">
            {(data?.limitations ?? [
              "Trained on small public benchmark datasets (303 to 768 rows) with demographic biases.",
              "Not prospectively validated in hospitals or approved as a medical diagnostic device.",
              "A low score does not rule out illness, and a high score is not a diagnosis.",
            ]).map((item, idx) => (
              <div key={idx} className="flex items-start gap-2">
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
                <span>{item}</span>
              </div>
            ))}
          </CardContent>
        </Card>

        <DisclaimerBanner />
      </div>
    </PublicWrapper>
  );
}

export default ModelMethodPage;
