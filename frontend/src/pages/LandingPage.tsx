import { motion } from "framer-motion";
import {
  Activity,
  ArrowRight,
  FileText,
  FileUp,
  HeartPulse,
  Hospital,
  Languages,
  ShieldCheck,
  SlidersHorizontal,
  Sparkles,
  Utensils,
} from "lucide-react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { LanguageToggle } from "@/components/common/LanguageToggle";
import { MedicalTerm } from "@/components/common/MedicalTerm";
import { RiskBadge } from "@/components/common/RiskBadge";
import { RiskGauge } from "@/components/common/RiskGauge";
import { ThemeToggle } from "@/components/common/ThemeToggle";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const FEATURES = [
  {
    icon: FileUp,
    title: "OCR Report Scan + Verify",
    desc: "Upload PDF or phone-camera photos. Verify and edit every lab value before scoring.",
  },
  {
    icon: Sparkles,
    title: "Plain-Language SHAP Reasons",
    desc: "No black boxes—see exactly which lab value pushed your risk up or down in simple words.",
  },
  {
    icon: Utensils,
    title: "Indian-Food Preventive Plan",
    desc: "Actionable veg, non-veg, and eggetarian meal ideas with ragi, dal, idli/dosa portions, and retest dates.",
  },
  {
    icon: SlidersHorizontal,
    title: "Interactive What-If Sliders",
    desc: "Adjust blood sugar, BMI, or blood pressure to preview how lifestyle improvements lower risk.",
  },
  {
    icon: Languages,
    title: "Bilingual English + Tamil",
    desc: "Switch instantly between English and Tamil across tooltips, explanations, and guidance.",
  },
  {
    icon: Hospital,
    title: "Nearby Hospitals & PDF Export",
    desc: "Find real nearby specialists via OpenStreetMap and download a clean doctor-ready PDF.",
  },
];

export function LandingPage() {
  const { t } = useTranslation();

  return (
    <div className="min-h-screen bg-background text-foreground">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:rounded-xl focus:bg-primary focus:px-4 focus:py-2 focus:text-sm focus:font-semibold focus:text-primary-foreground focus:shadow-lg"
      >
        Skip to main content
      </a>
      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-border bg-card/85 backdrop-blur-md">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="med-gradient flex h-9 w-9 items-center justify-center rounded-xl text-white shadow-sm">
              <HeartPulse className="h-5 w-5" aria-hidden="true" />
            </div>
            <div>
              <span className="block text-base font-extrabold tracking-tight">
                {t("app.name")}
              </span>
              <span className="hidden text-[11px] text-muted-foreground sm:block">
                {t("app.tagline")}
              </span>
            </div>
          </Link>

          <div className="flex items-center gap-2">
            <Link
              to="/model-method"
              className="hidden rounded-lg px-2.5 py-1.5 text-xs font-semibold text-muted-foreground hover:bg-muted hover:text-foreground md:inline-flex"
            >
              {t("nav.modelMethod")}
            </Link>
            <Link
              to="/privacy"
              className="hidden rounded-lg px-2.5 py-1.5 text-xs font-semibold text-muted-foreground hover:bg-muted hover:text-foreground md:inline-flex"
            >
              {t("nav.privacy")}
            </Link>
            <LanguageToggle />
            <ThemeToggle />
            <Link to="/login" className={buttonVariants({ variant: "ghost", size: "sm" })}>
              {t("nav.signIn")}
            </Link>
            <Link to="/register" className={buttonVariants({ variant: "gradient", size: "sm" })}>
              {t("nav.getStarted")}
            </Link>
          </div>
        </div>
      </header>

      <main id="main-content" tabIndex={-1}>
        {/* Hero */}
        <section className="mx-auto max-w-6xl px-4 py-12 sm:px-6 lg:py-16">
          <div className="grid items-center gap-10 lg:grid-cols-12">
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.35 }}
              className="space-y-6 lg:col-span-7"
            >
              <Badge variant="secondary" className="px-3 py-1">
                <Activity className="h-3.5 w-3.5 text-primary" aria-hidden="true" />
                <span>{t("landing.badge")}</span>
              </Badge>

              <h1 className="text-3xl font-extrabold leading-tight tracking-tight sm:text-5xl">
                {t("landing.heroTitle")}
              </h1>

              <p className="max-w-xl text-base leading-relaxed text-muted-foreground sm:text-lg">
                {t("landing.heroSubtitle")}
              </p>

              <div className="flex flex-wrap items-center gap-3">
                <Link to="/register" className={buttonVariants({ variant: "gradient", size: "lg" })}>
                  <span>{t("landing.startScreening")}</span>
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Link>
                <Link to="/login" className={buttonVariants({ variant: "outline", size: "lg" })}>
                  {t("landing.demoLogin")}
                </Link>
              </div>

              <DisclaimerBanner />
            </motion.div>

            {/* Live Visual Preview Card */}
            <motion.div
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.45, delay: 0.1 }}
              className="space-y-4 lg:col-span-5"
            >
              <div className="grid grid-cols-2 gap-4">
                <RiskGauge
                  title="Diabetes"
                  percentage={22}
                  level="Low"
                  subtitle="Glucose 94 mg/dL"
                />
                <RiskGauge
                  title="Heart"
                  percentage={48}
                  level="Moderate"
                  subtitle="Cholesterol 218 mg/dL"
                />
              </div>

              <Card>
                <CardContent className="flex items-center justify-between gap-3 pt-5">
                  <div className="space-y-1 text-sm">
                    <div className="font-semibold">
                      Key marker:{" "}
                      <MedicalTerm
                        term="Creatinine"
                        definition="A waste product your kidneys filter out of your blood."
                      />
                    </div>
                    <p className="text-xs text-muted-foreground">
                      Plain-language medical tooltips on every biomarker.
                    </p>
                  </div>
                  <RiskBadge level="Low" percentage={11} />
                </CardContent>
              </Card>
            </motion.div>
          </div>
        </section>

        {/* 3-Step How It Works */}
        <section className="border-y border-border bg-card/60 py-14">
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <div className="text-center">
              <h2 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
                {t("landing.howItWorksTitle")}
              </h2>
            </div>

            <div className="mt-10 grid gap-6 md:grid-cols-3">
              {[
                {
                  icon: FileUp,
                  title: t("landing.step1Title"),
                  desc: t("landing.step1Desc"),
                },
                {
                  icon: Activity,
                  title: t("landing.step2Title"),
                  desc: t("landing.step2Desc"),
                },
                {
                  icon: FileText,
                  title: t("landing.step3Title"),
                  desc: t("landing.step3Desc"),
                },
              ].map((step) => {
                const Icon = step.icon;
                return (
                  <Card key={step.title}>
                    <CardHeader>
                      <div className="med-gradient mb-2 flex h-11 w-11 items-center justify-center rounded-xl text-white">
                        <Icon className="h-5 w-5" aria-hidden="true" />
                      </div>
                      <CardTitle>{step.title}</CardTitle>
                    </CardHeader>
                    <CardContent className="text-sm leading-relaxed text-muted-foreground">
                      {step.desc}
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          </div>
        </section>

        {/* Feature Grid */}
        <section className="mx-auto max-w-6xl px-4 py-14 sm:px-6">
          <h2 className="text-center text-2xl font-extrabold tracking-tight sm:text-3xl">
            {t("landing.featuresTitle")}
          </h2>
          <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map((feat) => {
              const Icon = feat.icon;
              return (
                <Card key={feat.title} className="hover:border-primary/40">
                  <CardHeader>
                    <div className="mb-2 flex h-10 w-10 items-center justify-center rounded-xl bg-accent text-accent-foreground">
                      <Icon className="h-5 w-5" aria-hidden="true" />
                    </div>
                    <CardTitle className="text-base">{feat.title}</CardTitle>
                  </CardHeader>
                  <CardContent className="text-sm leading-relaxed text-muted-foreground">
                    {feat.desc}
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </section>

        {/* Trust & CTA */}
        <section className="mx-auto max-w-4xl px-4 pb-16 sm:px-6">
          <Card className="overflow-hidden border-primary/25">
            <div className="med-gradient p-8 text-white sm:p-10">
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-teal-100">
                <ShieldCheck className="h-4 w-4" aria-hidden="true" />
                <span>{t("landing.trustTitle")}</span>
              </div>
              <h2 className="mt-2 text-2xl font-extrabold sm:text-3xl">
                Ready to check your lab numbers clearly?
              </h2>
              <p className="mt-2 max-w-2xl text-sm text-teal-50/95">
                MedRisk AI provides calibrated screening estimates, never prescribes
                medicines, and helps you prepare informed questions for your doctor.
              </p>
              <div className="mt-6 flex flex-wrap gap-3">
                <Link
                  to="/register"
                  className={buttonVariants({
                    size: "lg",
                    className: "bg-white text-teal-800 hover:bg-teal-50",
                  })}
                >
                  {t("landing.startScreening")}
                </Link>
                <Link
                  to="/login"
                  className={buttonVariants({
                    variant: "outline",
                    size: "lg",
                    className: "border-white/50 bg-transparent text-white hover:bg-white/10",
                  })}
                >
                  {t("landing.demoLogin")}
                </Link>
              </div>
            </div>
          </Card>
        </section>
      </main>

      <footer className="border-t border-border bg-card/60">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-4 text-xs text-muted-foreground sm:px-6">
          <span>MedRisk AI — Preventive Health Screening</span>
          <div className="flex items-center gap-4">
            <Link to="/model-method" className="font-medium hover:text-foreground underline-offset-4 hover:underline">
              {t("nav.modelMethod")}
            </Link>
            <Link to="/privacy" className="font-medium hover:text-foreground underline-offset-4 hover:underline">
              {t("nav.privacy")}
            </Link>
          </div>
        </div>
        <DisclaimerBanner compact />
      </footer>
    </div>
  );
}
