import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import { ProtectedRoute } from "@/components/layout/ProtectedRoute";
import { AuthProvider } from "@/contexts/AuthContext";
import { LabReferenceProvider } from "@/contexts/LabReferenceContext";
import { ThemeProvider } from "@/contexts/ThemeContext";
import { ToastProvider } from "@/contexts/ToastContext";
import { AppointmentsPage } from "@/pages/AppointmentsPage";
import { AssessmentResultsPage } from "@/pages/AssessmentResultsPage";
import { ComparePage } from "@/pages/ComparePage";
import { DashboardPage } from "@/pages/DashboardPage";
import { FeaturePlaceholderPage } from "@/pages/FeaturePlaceholderPage";
import { HistoryPage } from "@/pages/HistoryPage";
import { HospitalsPage } from "@/pages/HospitalsPage";
import { LandingPage } from "@/pages/LandingPage";
import { LoginPage } from "@/pages/LoginPage";
import { NewAssessmentPage } from "@/pages/NewAssessmentPage";
import { ProfilePage } from "@/pages/ProfilePage";
import { RegisterPage } from "@/pages/RegisterPage";
import { TrendsPage } from "@/pages/TrendsPage";

export function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        <AuthProvider>
          <LabReferenceProvider>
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
                      <NewAssessmentPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/assessments/:id"
                  element={
                    <ProtectedRoute>
                      <AssessmentResultsPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/history"
                  element={
                    <ProtectedRoute>
                      <HistoryPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/trends"
                  element={
                    <ProtectedRoute>
                      <TrendsPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/compare"
                  element={
                    <ProtectedRoute>
                      <ComparePage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/whatif"
                  element={
                    <ProtectedRoute>
                      <AssessmentResultsPage defaultTab="whatif" useLatestIfNoId />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/hospitals"
                  element={
                    <ProtectedRoute>
                      <HospitalsPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/appointments"
                  element={
                    <ProtectedRoute>
                      <AppointmentsPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/profile"
                  element={
                    <ProtectedRoute>
                      <ProfilePage />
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
          </LabReferenceProvider>
        </AuthProvider>
      </ToastProvider>
    </ThemeProvider>
  );
}

export default App;
