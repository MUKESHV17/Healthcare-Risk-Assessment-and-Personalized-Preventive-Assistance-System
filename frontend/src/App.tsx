import { Suspense, lazy, useEffect } from "react";
import { useTranslation } from "react-i18next";
import { BrowserRouter, Route, Routes, useLocation } from "react-router-dom";

import { ProtectedRoute } from "@/components/layout/ProtectedRoute";
import { Skeleton } from "@/components/ui/skeleton";
import { AuthProvider } from "@/contexts/AuthContext";
import { LabReferenceProvider } from "@/contexts/LabReferenceContext";
import { ThemeProvider } from "@/contexts/ThemeContext";
import { ToastProvider } from "@/contexts/ToastContext";

const LandingPage = lazy(() =>
  import("@/pages/LandingPage").then((m) => ({ default: m.LandingPage }))
);
const LoginPage = lazy(() =>
  import("@/pages/LoginPage").then((m) => ({ default: m.LoginPage }))
);
const RegisterPage = lazy(() =>
  import("@/pages/RegisterPage").then((m) => ({ default: m.RegisterPage }))
);
const DashboardPage = lazy(() =>
  import("@/pages/DashboardPage").then((m) => ({ default: m.DashboardPage }))
);
const NewAssessmentPage = lazy(() =>
  import("@/pages/NewAssessmentPage").then((m) => ({ default: m.NewAssessmentPage }))
);
const AssessmentResultsPage = lazy(() =>
  import("@/pages/AssessmentResultsPage").then((m) => ({
    default: m.AssessmentResultsPage,
  }))
);
const HistoryPage = lazy(() =>
  import("@/pages/HistoryPage").then((m) => ({ default: m.HistoryPage }))
);
const TrendsPage = lazy(() =>
  import("@/pages/TrendsPage").then((m) => ({ default: m.TrendsPage }))
);
const ComparePage = lazy(() =>
  import("@/pages/ComparePage").then((m) => ({ default: m.ComparePage }))
);
const HospitalsPage = lazy(() =>
  import("@/pages/HospitalsPage").then((m) => ({ default: m.HospitalsPage }))
);
const AppointmentsPage = lazy(() =>
  import("@/pages/AppointmentsPage").then((m) => ({ default: m.AppointmentsPage }))
);
const ProfilePage = lazy(() =>
  import("@/pages/ProfilePage").then((m) => ({ default: m.ProfilePage }))
);
const AdminPage = lazy(() => import("@/pages/AdminPage"));
const ModelMethodPage = lazy(() => import("@/pages/ModelMethodPage"));
const PrivacyPage = lazy(() => import("@/pages/PrivacyPage"));
const NotFoundPage = lazy(() => import("@/pages/NotFoundPage"));

const ROUTE_TITLES: Record<string, string> = {
  "/": "MedRisk AI — Preventive Health Screening",
  "/login": "Sign In | MedRisk AI",
  "/register": "Create Account | MedRisk AI",
  "/dashboard": "Dashboard | MedRisk AI",
  "/new-assessment": "New Screening | MedRisk AI",
  "/history": "Screening History | MedRisk AI",
  "/trends": "Longitudinal Trends | MedRisk AI",
  "/compare": "Compare Reports | MedRisk AI",
  "/whatif": "What-If Simulator | MedRisk AI",
  "/hospitals": "Nearby Hospitals | MedRisk AI",
  "/appointments": "Demo Appointments | MedRisk AI",
  "/profile": "Profile & Data Privacy | MedRisk AI",
  "/admin": "Admin Analytics | MedRisk AI",
  "/model-method": "Model & Method | MedRisk AI",
  "/privacy": "Privacy & Security Notice | MedRisk AI",
};

function RouteMetaSync() {
  const { pathname } = useLocation();
  const { i18n } = useTranslation();

  useEffect(() => {
    document.documentElement.lang = i18n.language === "ta" ? "ta" : "en";
  }, [i18n.language]);

  useEffect(() => {
    if (pathname.startsWith("/assessments/")) {
      document.title = "Assessment Results | MedRisk AI";
      return;
    }
    document.title = ROUTE_TITLES[pathname] ?? "MedRisk AI — Preventive Health Screening";
  }, [pathname]);

  return null;
}

function RouteFallback() {
  return (
    <div className="mx-auto max-w-5xl space-y-4 p-6">
      <Skeleton className="h-10 w-64" />
      <Skeleton className="h-36 w-full" />
      <Skeleton className="h-36 w-full" />
    </div>
  );
}

export function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        <AuthProvider>
          <LabReferenceProvider>
            <BrowserRouter>
              <RouteMetaSync />
              <Suspense fallback={<RouteFallback />}>
                <Routes>
                  <Route path="/" element={<LandingPage />} />
                  <Route path="/login" element={<LoginPage />} />
                  <Route path="/register" element={<RegisterPage />} />
                  <Route path="/model-method" element={<ModelMethodPage />} />
                  <Route path="/privacy" element={<PrivacyPage />} />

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
                        <AdminPage />
                      </ProtectedRoute>
                    }
                  />

                  <Route path="*" element={<NotFoundPage />} />
                </Routes>
              </Suspense>
            </BrowserRouter>
          </LabReferenceProvider>
        </AuthProvider>
      </ToastProvider>
    </ThemeProvider>
  );
}

export default App;
