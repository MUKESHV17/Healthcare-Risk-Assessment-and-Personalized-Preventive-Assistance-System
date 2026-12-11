import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  FileText,
  Keyboard,
  Loader2,
  Plus,
  Sparkles,
} from "lucide-react";
import { useTranslation } from "react-i18next";
import { useNavigate } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { FileDropzone } from "@/components/common/FileDropzone";
import { MedicalTerm } from "@/components/common/MedicalTerm";
import { Stepper } from "@/components/common/Stepper";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import {
  extractApiError,
  extractOcrApi,
  fetchLabReferenceApi,
  predictAssessmentApi,
  type LabReferenceItem,
  type OcrExtractedField,
  type OcrExtractResponse,
} from "@/lib/api";
import { BIOMARKER_SPEC_MAP, BIOMARKER_SPECS, computeBmi } from "@/lib/biomarkers";
import { cn } from "@/lib/utils";

interface EditableMarker {
  key: string;
  value: string;
  confidence?: number;
  needsReview?: boolean;
  sourceText?: string;
}

const LAB_ONLY_KEYS = BIOMARKER_SPECS.filter(
  (s) => s.key !== "resting_bp" && s.key !== "blood_pressure"
).map((s) => s.key);

const DEFAULT_MANUAL_KEYS = [
  "glucose",
  "cholesterol",
  "serum_creatinine",
  "blood_urea",
  "sodium",
  "potassium",
  "hemoglobin",
  "total_bilirubin",
  "direct_bilirubin",
  "alkaline_phosphatase",
  "sgpt",
  "sgot",
  "total_proteins",
  "albumin",
];

export function NewAssessmentPage() {
  const { t, i18n } = useTranslation();
  const { user } = useAuth();
  const { toast } = useToast();
  const navigate = useNavigate();

  const [step, setStep] = useState(0);
  const [source, setSource] = useState<"ocr" | "manual">("ocr");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [ocrProgress, setOcrProgress] = useState(0);
  const [ocrLoading, setOcrLoading] = useState(false);
  const [ocrResult, setOcrResult] = useState<OcrExtractResponse | null>(null);

  const [labRef, setLabRef] = useState<Record<string, LabReferenceItem>>({});
  const [markers, setMarkers] = useState<Record<string, EditableMarker>>({});
  const [addMarkerKey, setAddMarkerKey] = useState("");

  // Step 3: About You + BP + Intake questions
  const [age, setAge] = useState<string>(() => (user?.age ? String(user.age) : ""));
  const [gender, setGender] = useState<"Male" | "Female" | "Other">(
    () => user?.gender ?? "Male"
  );
  const [heightCm, setHeightCm] = useState<string>(() =>
    user?.height_cm ? String(user.height_cm) : "170"
  );
  const [weightKg, setWeightKg] = useState<string>(() =>
    user?.weight_kg ? String(user.weight_kg) : "70"
  );
  const [restingBp, setRestingBp] = useState<string>("120");
  const [diastolicBp, setDiastolicBp] = useState<string>("80");
  const [hypertension, setHypertension] = useState<string>("0");
  const [chestPainType, setChestPainType] = useState<string>("3");
  const [exerciseAngina, setExerciseAngina] = useState<string>("0");
  const [smoking, setSmoking] = useState<string>("never");
  const [activity, setActivity] = useState<string>("moderate");
  const [dietType, setDietType] = useState<string>("veg");
  const [alcohol, setAlcohol] = useState<string>("none");
  const [familyHistory, setFamilyHistory] = useState<string[]>([]);

  // Step 4: Consent & submission
  const [consentChecked, setConsentChecked] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    fetchLabReferenceApi()
      .then((res) => setLabRef(res.labs))
      .catch(() => {
        /* fallback tooltips exist in BIOMARKER_SPEC_MAP */
      });
  }, []);

  useEffect(() => {
    if (!selectedFile || !selectedFile.type.startsWith("image/")) {
      setPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(selectedFile);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [selectedFile]);

  const liveBmi = useMemo(
    () => computeBmi(Number(heightCm), Number(weightKg)),
    [heightCm, weightKg]
  );

  const bmiCategory = useMemo(() => {
    if (liveBmi === null) return null;
    if (liveBmi < 18.5) return "Underweight";
    if (liveBmi < 23.0) return "Normal (Asian-Indian)";
    if (liveBmi < 25.0) return "Overweight";
    return "Obese range";
  }, [liveBmi]);

  const steps = [
    { id: "upload", label: t("assessment.steps.addReport") },
    { id: "verify", label: t("assessment.steps.verify") },
    { id: "about", label: t("assessment.steps.aboutYou") },
    { id: "review", label: t("assessment.steps.review") },
  ];

  const handleFileUpload = async (file: File) => {
    setSelectedFile(file);
    setSource("ocr");
    setOcrLoading(true);
    setOcrProgress(10);
    try {
      const res = await extractOcrApi(file, (pct) => setOcrProgress(pct));
      setOcrResult(res);

      const nextMarkers: Record<string, EditableMarker> = {};
      res.fields.forEach((f: OcrExtractedField) => {
        if (f.name === "resting_bp") {
          setRestingBp(String(f.value));
          return;
        }
        if (f.name === "blood_pressure") {
          setDiastolicBp(String(f.value));
          return;
        }
        nextMarkers[f.name] = {
          key: f.name,
          value: String(f.value),
          confidence: f.confidence,
          needsReview: f.needs_review,
          sourceText: f.source_text,
        };
      });

      // Ensure missing lab-only required fields also appear cleanly for input
      res.all_missing_required_features.forEach((missingKey) => {
        if (LAB_ONLY_KEYS.includes(missingKey) && !nextMarkers[missingKey]) {
          nextMarkers[missingKey] = {
            key: missingKey,
            value: "",
            needsReview: true,
          };
        }
      });

      setMarkers(nextMarkers);
      toast({
        variant: "success",
        title: t("assessment.ocrComplete", {
          count: res.extracted_count,
          method: res.extraction_method,
        }),
      });
      setStep(1);
    } catch (err) {
      toast({
        variant: "error",
        title: "OCR failed",
        description: extractApiError(err, "Could not extract values from this file."),
      });
    } finally {
      setOcrLoading(false);
    }
  };

  const startManualEntry = () => {
    setSource("manual");
    setSelectedFile(null);
    setOcrResult(null);
    const blank: Record<string, EditableMarker> = {};
    DEFAULT_MANUAL_KEYS.forEach((key) => {
      blank[key] = { key, value: "" };
    });
    setMarkers(blank);
    setStep(1);
  };

  const markerErrors = useMemo(() => {
    const errors: Record<string, string> = {};
    Object.values(markers).forEach((m) => {
      if (m.value.trim() === "") return;
      const num = Number(m.value);
      const spec = BIOMARKER_SPEC_MAP[m.key];
      const ref = labRef[m.key];
      const min = ref?.valid_min ?? spec?.min ?? 0;
      const max = ref?.valid_max ?? spec?.max ?? 10000;
      if (Number.isNaN(num)) {
        errors[m.key] = "Enter a valid number.";
      } else if (num < min || num > max) {
        errors[m.key] = `Must be between ${min} and ${max}.`;
      }
    });

    const totBil = Number(markers.total_bilirubin?.value);
    const dirBil = Number(markers.direct_bilirubin?.value);
    if (
      markers.total_bilirubin?.value &&
      markers.direct_bilirubin?.value &&
      !Number.isNaN(totBil) &&
      !Number.isNaN(dirBil) &&
      dirBil > totBil + 0.1
    ) {
      errors.direct_bilirubin = "Direct bilirubin cannot exceed total bilirubin.";
    }

    const totProt = Number(markers.total_proteins?.value);
    const alb = Number(markers.albumin?.value);
    if (
      markers.total_proteins?.value &&
      markers.albumin?.value &&
      !Number.isNaN(totProt) &&
      !Number.isNaN(alb) &&
      alb > totProt + 0.1
    ) {
      errors.albumin = "Albumin cannot exceed total protein.";
    }

    return errors;
  }, [markers, labRef]);

  const missingLabKeys = useMemo(() => {
    const reqLabKeys = BIOMARKER_SPECS.filter(
      (s) => s.requiredFor && s.requiredFor.length > 0 && LAB_ONLY_KEYS.includes(s.key)
    ).map((s) => s.key);
    return reqLabKeys.filter((k) => !markers[k] || markers[k].value.trim() === "");
  }, [markers]);

  const availableToAdd = useMemo(
    () => LAB_ONLY_KEYS.filter((k) => !markers[k]),
    [markers]
  );

  const buildVerifiedPayload = (): Record<string, number> => {
    const out: Record<string, number> = {};
    Object.values(markers).forEach((m) => {
      if (m.value.trim() !== "") {
        const num = Number(m.value);
        if (!Number.isNaN(num)) out[m.key] = num;
      }
    });
    if (age.trim()) out.age = Number(age);
    if (gender === "Male") out.sex = 1;
    if (gender === "Female") out.sex = 0;
    if (liveBmi !== null) out.bmi = liveBmi;
    if (restingBp.trim()) out.resting_bp = Number(restingBp);
    if (diastolicBp.trim()) out.blood_pressure = Number(diastolicBp);
    out.hypertension = Number(hypertension);
    out.chest_pain_type = Number(chestPainType);
    out.exercise_angina = Number(exerciseAngina);
    return out;
  };

  const toggleFamilyHistory = (disease: string) => {
    setFamilyHistory((prev) =>
      prev.includes(disease) ? prev.filter((d) => d !== disease) : [...prev, disease]
    );
  };

  const handleAnalyze = async () => {
    setSubmitting(true);
    try {
      const verifiedValues = buildVerifiedPayload();
      const created = await predictAssessmentApi({
        source,
        raw_values: ocrResult ? ocrResult.extracted_values : verifiedValues,
        verified_values: verifiedValues,
        lifestyle: {
          smoking,
          activity,
          diet_type: dietType,
          alcohol,
          family_history: familyHistory,
        },
        report_filename: selectedFile?.name ?? null,
      });
      toast({
        variant: "success",
        title: "Screening complete",
        description: `Predicted ${created.results.predicted_count} disease risk models.`,
      });
      navigate(`/assessments/${created.id}`);
    } catch (err) {
      toast({
        variant: "error",
        title: "Prediction failed",
        description: extractApiError(err, "Please check your entered values."),
      });
    } finally {
      setSubmitting(false);
    }
  };

  const aboutValid =
    Number(age) >= 1 &&
    Number(age) <= 120 &&
    Number(restingBp) >= 60 &&
    Number(restingBp) <= 260 &&
    Number(diastolicBp) >= 30 &&
    Number(diastolicBp) <= 160 &&
    liveBmi !== null &&
    liveBmi >= 10 &&
    liveBmi <= 80;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
          {t("assessment.pageTitle")}
        </h1>
        <p className="mt-1 text-sm text-muted-foreground">
          {t("assessment.pageSubtitle")}
        </p>
      </div>

      <Card className="p-5">
        <Stepper steps={steps} currentStep={step} />
      </Card>

      {/* STEP 1: Add Report */}
      {step === 0 && (
        <Card>
          <CardHeader>
            <CardTitle>{t("assessment.uploadHeading")}</CardTitle>
            <CardDescription>{t("assessment.uploadSubheading")}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-5">
            <FileDropzone
              onFileSelect={handleFileUpload}
              selectedFilename={selectedFile?.name ?? null}
            />

            {ocrLoading && (
              <motion.div
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                className="space-y-2 rounded-2xl border border-primary/25 bg-accent/50 p-4"
              >
                <div className="flex items-center gap-2.5 text-sm font-semibold text-accent-foreground">
                  <Loader2 className="h-4 w-4 animate-spin text-primary" />
                  <span>{t("assessment.ocrRunning")}</span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
                  <div
                    className="med-gradient h-full transition-all duration-300"
                    style={{ width: `${Math.max(ocrProgress, 20)}%` }}
                  />
                </div>
                <p className="text-xs text-muted-foreground">
                  {t("assessment.ocrProgress", { percent: ocrProgress })}
                </p>
              </motion.div>
            )}

            {selectedFile && !ocrLoading && (
              <div className="flex items-center gap-4 rounded-2xl border border-border bg-muted/40 p-4">
                {previewUrl ? (
                  <img
                    src={previewUrl}
                    alt="Uploaded lab report preview"
                    className="h-20 w-16 rounded-lg border border-border object-cover"
                  />
                ) : (
                  <div className="flex h-16 w-16 items-center justify-center rounded-xl bg-accent text-accent-foreground">
                    <FileText className="h-7 w-7" />
                  </div>
                )}
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-semibold">{selectedFile.name}</p>
                  <p className="text-xs text-muted-foreground">
                    {(selectedFile.size / 1024).toFixed(1)} KB
                  </p>
                </div>
                {ocrResult && (
                  <Button variant="gradient" size="sm" onClick={() => setStep(1)}>
                    {t("assessment.next")}
                  </Button>
                )}
              </div>
            )}

            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-4">
              <p className="text-xs text-muted-foreground">
                Prefer typing your numbers from a printed sheet?
              </p>
              <Button variant="outline" onClick={startManualEntry}>
                <Keyboard className="h-4 w-4" aria-hidden="true" />
                <span>{t("assessment.enterManually")}</span>
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* STEP 2: Verify Values */}
      {step === 1 && (
        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <CardTitle>{t("assessment.verifyHeading")}</CardTitle>
                <CardDescription>{t("assessment.verifySubheading")}</CardDescription>
              </div>
              {ocrResult && (
                <Badge variant="secondary">
                  {t("assessment.ocrComplete", {
                    count: ocrResult.extracted_count,
                    method: ocrResult.extraction_method,
                  })}
                </Badge>
              )}
            </div>
          </CardHeader>
          <CardContent className="space-y-5">
            {missingLabKeys.length > 0 && (
              <div className="rounded-2xl border border-amber-200 bg-amber-50/80 p-4 text-xs text-amber-950 dark:border-amber-800/70 dark:bg-amber-950/40 dark:text-amber-100">
                <p className="font-semibold">{t("assessment.missingInputsTitle")}:</p>
                <p className="mt-1">
                  Fill any values you have below (you can still continue if a specific panel, e.g. liver or kidney, was not tested).
                </p>
              </div>
            )}

            <div className="space-y-3">
              {Object.values(markers).map((item) => {
                const spec = BIOMARKER_SPEC_MAP[item.key];
                const ref = labRef[item.key];
                const label = spec?.label ?? ref?.display_name ?? item.key;
                const unit = ref?.standard_unit ?? spec?.unit ?? "";
                const normalRange = ref?.normal_range_text ?? spec?.normalRange ?? "—";
                const tooltipText =
                  (i18n.language === "ta" ? ref?.description_ta : ref?.description_en) ??
                  spec?.tooltip ??
                  "Clinical biomarker";
                const err = markerErrors[item.key];
                const needsCheck = Boolean(item.needsReview || err);

                return (
                  <div
                    key={item.key}
                    className={cn(
                      "grid items-center gap-3 rounded-2xl border p-4 sm:grid-cols-12",
                      err
                        ? "border-red-300 bg-red-50/40 dark:border-red-800 dark:bg-red-950/20"
                        : needsCheck
                        ? "border-amber-300 bg-amber-50/50 dark:border-amber-700/70 dark:bg-amber-950/20"
                        : "border-border bg-background/60"
                    )}
                  >
                    <div className="sm:col-span-5">
                      <div className="text-sm font-semibold">
                        <MedicalTerm term={label} definition={tooltipText} />
                      </div>
                      <p className="mt-0.5 text-xs text-muted-foreground">
                        Normal: {normalRange}
                      </p>
                    </div>

                    <div className="flex items-center gap-2 sm:col-span-4">
                      <input
                        type="number"
                        step={spec?.step ?? "any"}
                        aria-label={label}
                        value={item.value}
                        onChange={(e) =>
                          setMarkers((prev) => ({
                            ...prev,
                            [item.key]: {
                              ...prev[item.key],
                              value: e.target.value,
                              needsReview: false,
                            },
                          }))
                        }
                        placeholder="Enter value"
                        className="h-10 w-full rounded-xl border border-input bg-card px-3 text-sm font-medium focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                      />
                      <span className="w-16 shrink-0 text-xs font-medium text-muted-foreground">
                        {unit}
                      </span>
                    </div>

                    <div className="flex items-center justify-end gap-2 sm:col-span-3">
                      {item.confidence !== undefined && (
                        <span className="text-xs text-muted-foreground">
                          {Math.round(item.confidence * 100)}% OCR
                        </span>
                      )}
                      {needsCheck ? (
                        <Badge variant="moderate">
                          <AlertTriangle className="h-3 w-3" />
                          <span>{t("assessment.pleaseCheck")}</span>
                        </Badge>
                      ) : item.value.trim() !== "" ? (
                        <Badge variant="low">
                          <CheckCircle2 className="h-3 w-3" />
                          <span>{t("assessment.verifiedOk")}</span>
                        </Badge>
                      ) : null}
                    </div>

                    {err && (
                      <p className="text-xs font-medium text-destructive sm:col-span-12">
                        {err}
                      </p>
                    )}
                  </div>
                );
              })}
            </div>

            {availableToAdd.length > 0 && (
              <div className="flex flex-wrap items-center gap-2 rounded-2xl border border-dashed border-border p-3">
                <select
                  aria-label={t("assessment.addMoreMarker")}
                  value={addMarkerKey}
                  onChange={(e) => setAddMarkerKey(e.target.value)}
                  className="h-9 flex-1 rounded-xl border border-input bg-background px-3 text-xs sm:max-w-xs"
                >
                  <option value="">{t("assessment.addMoreMarker")}...</option>
                  {availableToAdd.map((k) => (
                    <option key={k} value={k}>
                      {BIOMARKER_SPEC_MAP[k]?.label ?? k}
                    </option>
                  ))}
                </select>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  disabled={!addMarkerKey}
                  onClick={() => {
                    if (!addMarkerKey) return;
                    setMarkers((prev) => ({
                      ...prev,
                      [addMarkerKey]: { key: addMarkerKey, value: "" },
                    }));
                    setAddMarkerKey("");
                  }}
                >
                  <Plus className="h-3.5 w-3.5" />
                  Add
                </Button>
              </div>
            )}

            <div className="flex justify-between pt-2">
              <Button variant="outline" onClick={() => setStep(0)}>
                <ArrowLeft className="h-4 w-4" />
                {t("assessment.back")}
              </Button>
              <Button
                variant="gradient"
                disabled={Object.keys(markerErrors).length > 0}
                onClick={() => setStep(2)}
              >
                {t("assessment.next")}
                <ArrowRight className="h-4 w-4" />
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* STEP 3: About You */}
      {step === 2 && (
        <Card>
          <CardHeader>
            <CardTitle>{t("assessment.aboutHeading")}</CardTitle>
            <CardDescription>{t("assessment.aboutSubheading")}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("auth.age")}
                </label>
                <input
                  type="number"
                  min={1}
                  max={120}
                  value={age}
                  onChange={(e) => setAge(e.target.value)}
                  placeholder="45"
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                />
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("auth.gender")}
                </label>
                <select
                  value={gender}
                  onChange={(e) =>
                    setGender(e.target.value as "Male" | "Female" | "Other")
                  }
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                >
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                  <option value="Other">Other</option>
                </select>
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("assessment.heightCm")}
                </label>
                <input
                  type="number"
                  min={50}
                  max={250}
                  value={heightCm}
                  onChange={(e) => setHeightCm(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                />
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("assessment.weightKg")}
                </label>
                <input
                  type="number"
                  min={15}
                  max={300}
                  value={weightKg}
                  onChange={(e) => setWeightKg(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                />
              </div>
            </div>

            {liveBmi !== null && (
              <div className="flex flex-wrap items-center justify-between gap-2 rounded-2xl border border-border bg-accent/40 px-4 py-3 text-sm">
                <span>
                  {t("assessment.liveBmi")}:{" "}
                  <strong className="text-base">{liveBmi} kg/m²</strong>
                </span>
                {bmiCategory && <Badge variant="secondary">{bmiCategory}</Badge>}
              </div>
            )}

            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("assessment.systolicBp")}
                </label>
                <input
                  type="number"
                  min={60}
                  max={260}
                  value={restingBp}
                  onChange={(e) => setRestingBp(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                />
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("assessment.diastolicBp")}
                </label>
                <input
                  type="number"
                  min={30}
                  max={160}
                  value={diastolicBp}
                  onChange={(e) => setDiastolicBp(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                />
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("assessment.hypertension")}
                </label>
                <select
                  value={hypertension}
                  onChange={(e) => setHypertension(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                >
                  <option value="0">No</option>
                  <option value="1">Yes</option>
                </select>
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("assessment.chestPain")}
                </label>
                <select
                  value={chestPainType}
                  onChange={(e) => setChestPainType(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                >
                  <option value="3">No chest discomfort</option>
                  <option value="2">Non-heart / muscular pain</option>
                  <option value="1">Occasional atypical discomfort</option>
                  <option value="0">Typical chest tightness</option>
                </select>
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("assessment.exerciseAngina")}
                </label>
                <select
                  value={exerciseAngina}
                  onChange={(e) => setExerciseAngina(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                >
                  <option value="0">No</option>
                  <option value="1">Yes</option>
                </select>
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("assessment.dietType")}
                </label>
                <select
                  value={dietType}
                  onChange={(e) => setDietType(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                >
                  <option value="veg">Vegetarian</option>
                  <option value="eggetarian">Eggetarian</option>
                  <option value="non_veg">Non-Vegetarian</option>
                </select>
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("assessment.activityLevel")}
                </label>
                <select
                  value={activity}
                  onChange={(e) => setActivity(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                >
                  <option value="sedentary">Sedentary (mostly sitting)</option>
                  <option value="light">Light (1–2 walks/week)</option>
                  <option value="moderate">Moderate (3–4 walks/week)</option>
                  <option value="active">Active (5+ days/week)</option>
                </select>
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("assessment.smoking")}
                </label>
                <select
                  value={smoking}
                  onChange={(e) => setSmoking(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                >
                  <option value="never">Never</option>
                  <option value="former">Former smoker</option>
                  <option value="current">Current smoker</option>
                </select>
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold">
                  {t("assessment.alcohol")}
                </label>
                <select
                  value={alcohol}
                  onChange={(e) => setAlcohol(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                >
                  <option value="none">None</option>
                  <option value="occasional">Occasional</option>
                  <option value="regular">Regular</option>
                </select>
              </div>
            </div>

            <div>
              <span className="mb-2 block text-xs font-semibold">
                {t("assessment.familyHistory")}
              </span>
              <div className="flex flex-wrap gap-2">
                {["diabetes", "heart", "kidney", "liver"].map((d) => {
                  const checked = familyHistory.includes(d);
                  return (
                    <button
                      key={d}
                      type="button"
                      onClick={() => toggleFamilyHistory(d)}
                      className={cn(
                        "rounded-xl border px-3.5 py-2 text-xs font-semibold capitalize transition-colors",
                        checked
                          ? "border-primary bg-accent text-accent-foreground"
                          : "border-border bg-card text-muted-foreground hover:bg-muted"
                      )}
                    >
                      {d}
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="flex justify-between pt-2">
              <Button variant="outline" onClick={() => setStep(1)}>
                <ArrowLeft className="h-4 w-4" />
                {t("assessment.back")}
              </Button>
              <Button
                variant="gradient"
                disabled={!aboutValid}
                onClick={() => setStep(3)}
              >
                {t("assessment.next")}
                <ArrowRight className="h-4 w-4" />
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* STEP 4: Review & Analyze */}
      {step === 3 && (
        <Card>
          <CardHeader>
            <CardTitle>{t("assessment.reviewHeading")}</CardTitle>
            <CardDescription>{t("assessment.reviewSubheading")}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-5">
            <div className="grid gap-3 sm:grid-cols-3">
              <div className="rounded-2xl border border-border bg-muted/40 p-4">
                <p className="text-xs text-muted-foreground">Profile &amp; BMI</p>
                <p className="mt-1 text-sm font-bold">
                  {age} yrs · {gender} · BMI {liveBmi ?? "—"}
                </p>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  BP {restingBp}/{diastolicBp} mmHg
                </p>
              </div>
              <div className="rounded-2xl border border-border bg-muted/40 p-4">
                <p className="text-xs text-muted-foreground">Habits</p>
                <p className="mt-1 text-sm font-bold capitalize">
                  {dietType.replace("_", "-")} · {activity}
                </p>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  Smoking: {smoking} · Alcohol: {alcohol}
                </p>
              </div>
              <div className="rounded-2xl border border-border bg-muted/40 p-4">
                <p className="text-xs text-muted-foreground">Biomarkers Ready</p>
                <p className="mt-1 text-sm font-bold">
                  {Object.keys(buildVerifiedPayload()).length} values verified
                </p>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  Source: {source.toUpperCase()}
                </p>
              </div>
            </div>

            <DisclaimerBanner />

            <label className="flex cursor-pointer items-start gap-3 rounded-2xl border border-border bg-card p-4">
              <input
                type="checkbox"
                checked={consentChecked}
                onChange={(e) => setConsentChecked(e.target.checked)}
                className="mt-0.5 h-4 w-4 accent-teal-700"
              />
              <span className="text-sm font-medium">{t("assessment.consentLabel")}</span>
            </label>

            <div className="flex justify-between pt-2">
              <Button variant="outline" onClick={() => setStep(2)}>
                <ArrowLeft className="h-4 w-4" />
                {t("assessment.back")}
              </Button>
              <Button
                variant="gradient"
                size="lg"
                disabled={!consentChecked}
                loading={submitting}
                onClick={handleAnalyze}
              >
                <Sparkles className="h-4 w-4" />
                <span>{t("assessment.analyzeBtn")}</span>
              </Button>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
