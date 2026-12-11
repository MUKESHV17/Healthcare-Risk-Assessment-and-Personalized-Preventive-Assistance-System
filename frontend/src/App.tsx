import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import { ProtectedRoute } from "@/components/layout/ProtectedRoute";
import { AuthProvider } from "@/contexts/AuthContext";
import { ThemeProvider } from "@/contexts/ThemeContext";
import { ToastProvider } from "@/contexts/ToastContext";
import { DashboardPage } from "@/pages/DashboardPage";
import { FeaturePlaceholderPage } from "@/pages/FeaturePlaceholderPage";
import { LandingPage } from "@/pages/LandingPage";
import { LoginPage } from "@/pages/LoginPage";
import { RegisterPage } from "@/pages/RegisterPage";

export function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/" element={<LandingPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />

              <Route
                path="/dashboard"
                element={
                  <ProtectedRoute>
                    <DashboardPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/new-assessment"
                element={
                  <ProtectedRoute>
                    <FeaturePlaceholderPage
                      title="New Lab Screening"
                      description="Upload a lab report (PDF/image) with OCR or enter biomarkers manually."
                    />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/assessments/:id"
                element={
                  <ProtectedRoute>
                    <FeaturePlaceholderPage
                      title="Assessment Details & Preventive Plan"
                      description="View your 4-disease gauges, SHAP explanations, Indian diet plan, and PDF export."
                    />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/history"
                element={
                  <ProtectedRoute>
                    <FeaturePlaceholderPage
                      title="Screening History"
                      description="Browse, inspect, or delete your past lab screenings."
                    />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/trends"
                element={
                  <ProtectedRoute>
                    <FeaturePlaceholderPage
                      title="Longitudinal Health Trends"
                      description="Track how your biomarkers and risk percentages change over time."
                    />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/compare"
                element={
                  <ProtectedRoute>
                    <FeaturePlaceholderPage
                      title="Compare Two Reports"
                      description="See side-by-side improved or worsened risks and lab changes."
                    />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/whatif"
                element={
                  <ProtectedRoute>
                    <FeaturePlaceholderPage
                      title="Interactive What-If Simulator"
                      description="Adjust biomarkers with sliders to preview real-time risk impact."
                    />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/hospitals"
                element={
                  <ProtectedRoute>
                    <FeaturePlaceholderPage
                      title="Nearby Hospitals & Clinics"
                      description="Find nearby care facilities by specialty via OpenStreetMap."
                    />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/appointments"
                element={
                  <ProtectedRoute>
                    <FeaturePlaceholderPage
                      title="Demo Doctor Appointments"
                      description="Sample booking flow with Demo – no real appointment is made badge."
                    />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/profile"
                element={
                  <ProtectedRoute>
                    <FeaturePlaceholderPage
                      title="Your Profile & Preferences"
                      description="Update your age, gender, height, weight, and language preference."
                    />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/admin"
                element={
                  <ProtectedRoute adminOnly>
                    <FeaturePlaceholderPage
                      title="Admin Analytics"
                      description="System-wide usage counts and aggregate screening distribution."
                    />
                  </ProtectedRoute>
                }
              />

              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </ToastProvider>
    </ThemeProvider>
  );
}

export default App;
