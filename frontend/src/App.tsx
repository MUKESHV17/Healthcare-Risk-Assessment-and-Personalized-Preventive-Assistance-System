import { useEffect, useState } from "react";
import { Activity, FileUp, HeartPulse, ShieldAlert, Stethoscope } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { fetchHealthStatus, type HealthStatusResponse } from "@/lib/api";

const SCREENING_AREAS = [
  {
    title: "Diabetes Risk",
    detail: "Blood sugar, HbA1c, BMI & metabolic screening",
  },
  {
    title: "Heart Disease Risk",
    detail: "Cholesterol, blood pressure & cardiac indicators",
  },
  {
    title: "Kidney Disease Risk",
    detail: "Creatinine, urea, albumin & filtration markers",
  },
  {
    title: "Liver Disease Risk",
    detail: "Bilirubin, SGOT/SGPT enzymes & protein balance",
  },
];

export function App() {
  const [health, setHealth] = useState<HealthStatusResponse | null>(null);
  const [checking, setChecking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const checkBackend = async () => {
    setChecking(true);
    setError(null);
    try {
      const data = await fetchHealthStatus();
      setHealth(data);
    } catch {
      setError("Backend API offline (start uvicorn on port 8000)");
    } finally {
      setChecking(false);
    }
  };

  useEffect(() => {
    void checkBackend();
  }, []);

  return (
    <div className="min-h-screen bg-background text-foreground">
      <header className="border-b border-border bg-card">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-primary-foreground">
              <HeartPulse className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-lg font-bold tracking-tight">MedRisk AI</h1>
              <p className="text-xs text-muted-foreground">
                Preventive Health Screening Assistant
              </p>
            </div>
          </div>

          <Badge variant={health ? "default" : "secondary"}>
            {health ? `API: ${health.status.toUpperCase()}` : "API: Checking..."}
          </Badge>
        </div>
      </header>

      <main className="mx-auto max-w-5xl space-y-6 px-6 py-10">
        <div className="rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-900 flex items-center gap-2.5">
          <ShieldAlert className="h-4 w-4 shrink-0 text-amber-700" />
          <span>
            <strong>Important:</strong> This is a screening aid, not a diagnosis.
            Always consult a qualified physician for medical decisions.
          </span>
        </div>

        <section className="space-y-3">
          <Badge variant="outline">Phase 1 — Foundation Ready</Badge>
          <h2 className="text-3xl font-bold tracking-tight">
            Understand your lab report in plain language.
          </h2>
          <p className="max-w-2xl text-muted-foreground">
            Upload a lab report or enter biomarkers manually to estimate risk for
            four chronic conditions, see SHAP-powered explanations, and receive a
            personalized Indian-diet and preventive care plan.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <Button disabled>
              <FileUp className="h-4 w-4" />
              Upload Lab Report (Phase 3)
            </Button>
            <Button variant="outline" onClick={checkBackend} disabled={checking}>
              <Activity className="h-4 w-4" />
              {checking ? "Checking API..." : "Verify Backend Connection"}
            </Button>
          </div>
          {error && <p className="text-sm text-destructive">{error}</p>}
          {health && (
            <p className="text-xs text-muted-foreground">
              Connected to {health.app} v{health.version} ({health.environment})
            </p>
          )}
        </section>

        <section className="grid gap-4 sm:grid-cols-2">
          {SCREENING_AREAS.map((area) => (
            <Card key={area.title}>
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center gap-2 text-base">
                  <Stethoscope className="h-4 w-4 text-primary" />
                  {area.title}
                </CardTitle>
                <CardDescription>{area.detail}</CardDescription>
              </CardHeader>
              <CardContent>
                <span className="text-xs text-muted-foreground">
                  ML model &amp; SHAP explainer scheduled in Phase 2
                </span>
              </CardContent>
            </Card>
          ))}
        </section>
      </main>
    </div>
  );
}

export default App;
