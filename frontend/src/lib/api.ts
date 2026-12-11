import axios, { type AxiosProgressEvent } from "axios";

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

const TOKEN_STORAGE_KEY = "medrisk_token";

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
});

apiClient.interceptors.request.use((config) => {
  const token = getStoredToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401) {
      setStoredToken(null);
      window.dispatchEvent(new CustomEvent("medrisk:unauthorized"));
    }
    return Promise.reject(error);
  }
);

export interface UserProfile {
  id: number;
  name: string;
  email: string;
  role: "patient" | "admin";
  age?: number | null;
  gender?: "Male" | "Female" | "Other" | null;
  height_cm?: number | null;
  weight_kg?: number | null;
  language: "en" | "ta";
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in_minutes: number;
  user: UserProfile;
}

export interface HealthStatusResponse {
  status: string;
  app: string;
  environment: string;
  version: string;
  disclaimer: string;
}

export interface LabReferenceItem {
  display_name: string;
  display_name_ta: string;
  standard_unit: string;
  normal_min: number;
  normal_max: number;
  normal_range_text: string;
  valid_min: number;
  valid_max: number;
  description_en: string;
  description_ta: string;
}

export interface OcrExtractedField {
  name: string;
  display_name: string;
  value: number;
  unit: string;
  confidence: number;
  source_text: string;
  needs_review: boolean;
  is_abnormal: boolean;
  normal_range: string;
}

export interface OcrExtractResponse {
  filename: string;
  extraction_method: string;
  extracted_count: number;
  fields: OcrExtractedField[];
  extracted_values: Record<string, number>;
  missing_required_by_disease: Record<string, string[]>;
  all_missing_required_features: string[];
  raw_text_preview: string;
  disclaimer: string;
}

export interface ShapFactor {
  feature: string;
  display_name: string;
  value: number;
  unit: string;
  normal_range: string;
  imputed: boolean;
  impact: number;
  direction: "increases_risk" | "decreases_risk" | "neutral";
}

export interface DiseasePrediction {
  disease: string;
  display_name: string;
  model: string;
  probability: number;
  percentage: number;
  level: "Low" | "Moderate" | "High";
  imputed_optional_features: string[];
  top_factors: ShapFactor[];
  all_factors?: ShapFactor[];
}

export interface BilingualText {
  en: string;
  ta: string;
}

export interface PreventivePlan {
  language: string;
  summary: BilingualText;
  per_disease: Record<
    string,
    {
      disease: string;
      display_name_en: string;
      display_name_ta: string;
      risk_level: "Low" | "Moderate" | "High";
      probability: number;
      percentage: number;
      why_en: string;
      why_ta: string;
      what_to_do_en: string;
      what_to_do_ta: string;
    }
  >;
  diet_plan: {
    diet_type: string;
    potassium_caution: boolean;
    eat_more: BilingualText[];
    limit: BilingualText[];
    avoid: BilingualText[];
    sample_meal_plan: Record<string, BilingualText>;
    sample_meal_plans_all?: Record<string, Record<string, BilingualText>>;
  };
  activity_plan: {
    weekly_minutes: number;
    strength_days_per_week: number;
    intensity: string;
    schedule_en: string;
    schedule_ta: string;
    safety_note_en: string;
    safety_note_ta: string;
    habit_notes_en: string[];
    habit_notes_ta: string[];
  };
  retest_schedule: Array<{
    disease: string;
    risk_level: string;
    test_en: string;
    test_ta: string;
    when_en: string;
    when_ta: string;
    months: number;
  }>;
  warning_signs: Array<{
    disease: string;
    en: string;
    ta: string;
  }>;
  specialist_recommendations: Array<{
    disease: string;
    risk_level: string;
    specialist_en: string;
    specialist_ta: string;
    specialist: string;
    urgency: "routine" | "soon" | "urgent";
  }>;
  lifestyle_targets: {
    target_bmi_range: string;
    current_bmi: number | null;
    current_weight_kg: number | null;
    target_weight_range_kg: string | null;
    salt_limit: string;
    daily_steps_target: string;
    sleep_hours: string;
    smoking_target_en: string;
    alcohol_target_en: string;
  };
  safety: {
    consult_doctor_prominent: boolean;
    primary_call_to_action_en: string;
    primary_call_to_action_ta: string;
    no_prescription_note_en: string;
    no_prescription_note_ta: string;
    disclaimer_en: string;
    disclaimer_ta: string;
  };
  disclaimer: string;
}

export interface AssessmentRecord {
  id: number;
  user_id: number;
  created_at: string;
  source: "manual" | "ocr";
  raw_values: Record<string, unknown>;
  verified_values: Record<string, number>;
  lifestyle?: {
    smoking?: string;
    activity?: string;
    diet_type?: string;
    alcohol?: string;
    family_history?: string[];
  } | null;
  results: {
    predictions: Record<string, DiseasePrediction>;
    not_predicted: Record<
      string,
      {
        disease: string;
        display_name: string;
        missing_features: string[];
        reason: string;
      }
    >;
    predicted_count: number;
    disclaimer: string;
  };
  plan: PreventivePlan;
  report_filename?: string | null;
  disclaimer: string;
}

export interface WhatIfResponse {
  assessment_id: number;
  simulated_values: Record<string, number>;
  diseases: Record<
    string,
    {
      disease: string;
      display_name: string;
      baseline_probability: number | null;
      baseline_percentage: number | null;
      baseline_level: "Low" | "Moderate" | "High" | null;
      new_probability: number;
      new_percentage: number;
      new_level: "Low" | "Moderate" | "High";
      delta_probability: number | null;
      delta_percentage: number | null;
      status: "improved" | "worsened" | "same" | "new";
      top_factors: ShapFactor[];
    }
  >;
  not_predicted: Record<string, unknown>;
  saved: boolean;
  disclaimer: string;
}

export interface TrendsResponse {
  assessments_count: number;
  risk_series: Record<
    string,
    Array<{
      assessment_id: number;
      date: string;
      probability: number;
      percentage: number;
      level: "Low" | "Moderate" | "High";
    }>
  >;
  lab_series: Record<
    string,
    Array<{
      assessment_id: number;
      date: string;
      value: number;
    }>
  >;
  overall_summary: Record<
    string,
    {
      earliest_percentage: number;
      latest_percentage: number;
      delta_percentage: number;
      status: string;
    }
  >;
  disclaimer: string;
}

export async function fetchHealthStatus(): Promise<HealthStatusResponse> {
  const { data } = await apiClient.get<HealthStatusResponse>("/health");
  return data;
}

export async function loginApi(payload: {
  email: string;
  password: string;
}): Promise<TokenResponse> {
  const { data } = await apiClient.post<TokenResponse>(
    "/api/v1/auth/login",
    payload
  );
  return data;
}

export async function registerApi(payload: {
  name: string;
  email: string;
  password: string;
  age?: number;
  gender?: "Male" | "Female" | "Other";
  language?: "en" | "ta";
}): Promise<TokenResponse> {
  const { data } = await apiClient.post<TokenResponse>(
    "/api/v1/auth/register",
    payload
  );
  return data;
}

export async function fetchMeApi(): Promise<UserProfile> {
  const { data } = await apiClient.get<UserProfile>("/api/v1/auth/me");
  return data;
}

export async function fetchLabReferenceApi(): Promise<{
  version: string;
  labs: Record<string, LabReferenceItem>;
}> {
  const { data } = await apiClient.get("/api/v1/reference/labs");
  return data;
}

export async function extractOcrApi(
  file: File,
  onProgress?: (percent: number) => void
): Promise<OcrExtractResponse> {
  const form = new FormData();
  form.append("file", file);
  const { data } = await apiClient.post<OcrExtractResponse>(
    "/api/v1/ocr/extract",
    form,
    {
      headers: { "Content-Type": "multipart/form-data" },
      onUploadProgress: (evt: AxiosProgressEvent) => {
        if (onProgress && evt.total) {
          onProgress(Math.round((evt.loaded * 100) / evt.total));
        }
      },
    }
  );
  return data;
}

export async function predictAssessmentApi(payload: {
  source: "manual" | "ocr";
  raw_values?: Record<string, unknown>;
  verified_values: Record<string, number>;
  lifestyle: {
    smoking: string;
    activity: string;
    diet_type: string;
    alcohol: string;
    family_history: string[];
  };
  report_filename?: string | null;
}): Promise<AssessmentRecord> {
  const { data } = await apiClient.post<AssessmentRecord>(
    "/api/v1/assessments/predict",
    payload
  );
  return data;
}

export async function listAssessmentsApi(): Promise<AssessmentRecord[]> {
  const { data } = await apiClient.get<AssessmentRecord[]>("/api/v1/assessments");
  return data;
}

export async function getAssessmentApi(id: number | string): Promise<AssessmentRecord> {
  const { data } = await apiClient.get<AssessmentRecord>(`/api/v1/assessments/${id}`);
  return data;
}

export async function deleteAssessmentApi(id: number): Promise<{ deleted: boolean; id: number }> {
  const { data } = await apiClient.delete<{ deleted: boolean; id: number }>(
    `/api/v1/assessments/${id}`
  );
  return data;
}

export async function whatIfAssessmentApi(
  assessmentId: number,
  modifiedValues: Record<string, number>
): Promise<WhatIfResponse> {
  const { data } = await apiClient.post<WhatIfResponse>(
    "/api/v1/assessments/whatif",
    {
      assessment_id: assessmentId,
      modified_values: modifiedValues,
    }
  );
  return data;
}

export async function fetchTrendsApi(): Promise<TrendsResponse> {
  const { data } = await apiClient.get<TrendsResponse>("/api/v1/trends");
  return data;
}

export interface CompareResponse {
  assessment_a: { id: number; created_at: string; source: string };
  assessment_b: { id: number; created_at: string; source: string };
  disease_changes: Record<
    string,
    {
      display_name: string;
      before_probability: number;
      after_probability: number;
      before_percentage: number;
      after_percentage: number;
      delta_probability: number;
      delta_percentage: number;
      before_level: "Low" | "Moderate" | "High";
      after_level: "Low" | "Moderate" | "High";
      status: "improved" | "worsened" | "same";
    }
  >;
  lab_changes: Record<
    string,
    {
      before: number | null;
      after: number | null;
      delta: number | null;
      percent_change: number | null;
      direction: "increased" | "decreased" | "unchanged" | "unavailable";
    }
  >;
  disclaimer: string;
}

export async function compareAssessmentsApi(
  a: number,
  b: number
): Promise<CompareResponse> {
  const { data } = await apiClient.get<CompareResponse>(
    `/api/v1/assessments/compare`,
    { params: { a, b } }
  );
  return data;
}

export async function updateProfileApi(payload: {
  name?: string;
  age?: number | null;
  gender?: "Male" | "Female" | "Other" | null;
  height_cm?: number | null;
  weight_kg?: number | null;
  language?: "en" | "ta";
}): Promise<UserProfile> {
  const { data } = await apiClient.put<UserProfile>("/api/v1/users/me", payload);
  return data;
}

export interface HospitalItem {
  id: string;
  name: string;
  amenity: string;
  specialty_tag?: string | null;
  specialty_match: boolean;
  address: string;
  phone?: string | null;
  lat: number;
  lng: number;
  distance_km: number;
  osm_directions_url: string;
  google_maps_url: string;
}

export interface HospitalSearchResponse {
  center: { lat: number; lng: number } | null;
  resolved_location: string;
  radius_m: number;
  specialty: string;
  count: number;
  hospitals: HospitalItem[];
  fallback_used: boolean;
  notice?: string | null;
  disclaimer: string;
}

export async function searchHospitalsApi(params: {
  lat?: number;
  lng?: number;
  city?: string;
  radius?: number;
  specialty?: string;
}): Promise<HospitalSearchResponse> {
  const { data } = await apiClient.get<HospitalSearchResponse>("/api/v1/hospitals", {
    params,
  });
  return data;
}

export interface SampleDoctor {
  id: string;
  name: string;
  specialty: string;
  hospital: string;
  city: string;
  experience_years: number;
  languages: string[];
  fee_inr: number;
  slots: string[];
}

export interface DemoAppointment {
  id: number;
  user_id: number;
  doctor_name: string;
  specialty: string;
  hospital: string;
  datetime: string;
  status: "scheduled" | "cancelled" | "completed";
  is_demo: boolean;
}

export async function listSampleDoctorsApi(specialty?: string): Promise<{
  demo_badge: string;
  doctors: SampleDoctor[];
}> {
  const { data } = await apiClient.get("/api/v1/appointments/doctors", {
    params: specialty ? { specialty } : undefined,
  });
  return data;
}

export async function listAppointmentsApi(): Promise<DemoAppointment[]> {
  const { data } = await apiClient.get<DemoAppointment[]>("/api/v1/appointments");
  return data;
}

export async function createAppointmentApi(payload: {
  doctor_name: string;
  specialty: string;
  hospital: string;
  datetime: string;
}): Promise<DemoAppointment> {
  const { data } = await apiClient.post<DemoAppointment>(
    "/api/v1/appointments",
    payload
  );
  return data;
}

export async function updateAppointmentApi(
  id: number,
  payload: { datetime?: string; status?: "scheduled" | "cancelled" }
): Promise<DemoAppointment> {
  const { data } = await apiClient.patch<DemoAppointment>(
    `/api/v1/appointments/${id}`,
    payload
  );
  return data;
}

export async function downloadAssessmentPdfApi(
  id: number,
  lang: "en" | "ta" = "en"
): Promise<Blob> {
  const { data } = await apiClient.get<Blob>(
    `/api/v1/assessments/${id}/report`,
    {
      params: { lang },
      responseType: "blob",
    }
  );
  return data;
}

export async function downloadAssessmentPdf(
  id: number,
  lang: "en" | "ta" = "en"
): Promise<void> {
  const blob = await downloadAssessmentPdfApi(id, lang);
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `medrisk_report_${id}_${lang}.pdf`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export interface AdminUserSummary {
  id: number;
  name: string;
  email: string;
  role: string;
  age?: number | null;
  gender?: string | null;
  language: string;
  created_at: string;
  assessment_count: number;
}

export interface WeeklyAssessmentBucket {
  week_start: string;
  week_label: string;
  count: number;
}

export interface AdminStatsResponse {
  user_count: number;
  patient_count: number;
  admin_count: number;
  assessment_count: number;
  high_risk_count: number;
  risk_distribution: Record<string, { Low: number; Moderate: number; High: number }>;
  assessments_per_week: WeeklyAssessmentBucket[];
  audit_log_count: number;
  disclaimer: string;
}

export interface ModelMetricRow {
  model: string;
  cv_roc_auc: number;
  cv_recall: number;
  accuracy: number;
  precision: number;
  recall: number;
  f1: number;
  roc_auc: number;
}

export interface ModelReferenceItem {
  disease: string;
  display_name: string;
  dataset_source: string;
  best_model: string;
  calibration_method: string;
  dataset_rows: number;
  positive_rate: number;
  required_features: string[];
  optional_features: string[];
  metrics: {
    best_test: Record<string, number>;
    all_models: ModelMetricRow[];
  };
  trained_at: string;
}

export interface ModelReferenceResponse {
  models: ModelReferenceItem[];
  risk_bands: Record<string, string>;
  limitations: string[];
  disclaimer: string;
}

export async function getAdminStatsApi(): Promise<AdminStatsResponse> {
  const { data } = await apiClient.get<AdminStatsResponse>("/api/v1/admin/stats");
  return data;
}

export async function getAdminUsersApi(): Promise<AdminUserSummary[]> {
  const { data } = await apiClient.get<AdminUserSummary[]>("/api/v1/admin/users");
  return data;
}

export async function getModelReferenceApi(): Promise<ModelReferenceResponse> {
  const { data } = await apiClient.get<ModelReferenceResponse>("/api/v1/reference/models");
  return data;
}

export async function deleteMyAccountApi(): Promise<{ deleted: boolean; message: string }> {
  const { data } = await apiClient.delete<{ deleted: boolean; message: string }>(
    "/api/v1/users/me"
  );
  return data;
}

export function extractApiError(err: unknown, fallback = "Something went wrong."): string {
  if (axios.isAxiosError(err)) {
    const data = err.response?.data as
      | { error?: { message?: string }; detail?: string | { message?: string } }
      | undefined;
    if (data?.error?.message) return data.error.message;
    if (typeof data?.detail === "string") return data.detail;
    if (data?.detail && typeof data.detail === "object" && "message" in data.detail) {
      return data.detail.message || fallback;
    }
    return err.message || fallback;
  }
  return err instanceof Error ? err.message : fallback;
}
