import * as React from "react";
import {
  FileCheck2,
  HeartPulse,
  Lock,
  ShieldCheck,
  Trash2,
} from "lucide-react";
import { Link } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { LanguageToggle } from "@/components/common/LanguageToggle";
import { ThemeToggle } from "@/components/common/ThemeToggle";
import { AppShell } from "@/components/layout/AppShell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/contexts/AuthContext";

function PrivacyShell({ children }: { children: React.ReactNode }) {
  const { user } = useAuth();
  if (user) return <AppShell>{children}</AppShell>;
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
          </div>
        </div>
      </header>
      <main id="main-content" className="mx-auto max-w-4xl px-4 py-8 sm:px-6">
        {children}
      </main>
    </div>
  );
}

export function PrivacyPage() {
  const { user } = useAuth();

  return (
    <PrivacyShell>
      <div className="space-y-6">
        <div className="space-y-2">
          <Badge variant="outline">Privacy & Security Notice</Badge>
          <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
            How MedRisk AI Protects Your Health Data
          </h1>
          <p className="text-sm text-muted-foreground">
            Clear privacy commitments for patients and reviewers. No hidden ad trackers, no third-party data sales, and full user control over stored reports.
          </p>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <FileCheck2 className="h-5 w-5 text-primary" aria-hidden="true" />
                <span>Uploaded Reports Deleted Immediately</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="text-sm text-muted-foreground">
              Lab report PDFs or images uploaded for OCR undergo extension, MIME-type, magic-byte signature, and 10 MB size validation, are parsed in a temporary file, and are <strong>deleted immediately</strong> after biomarker extraction completes.
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Lock className="h-5 w-5 text-primary" aria-hidden="true" />
                <span>Authentication & Access Isolation</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="text-sm text-muted-foreground">
              Passwords are salted and hashed with <strong>bcrypt</strong>. API sessions use signed, expiring JWT tokens, strict CORS origin rules, and server-side ownership checks so every user can view only their own screenings.
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <ShieldCheck className="h-5 w-5 text-primary" aria-hidden="true" />
                <span>External Services & Demo Transparency</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="text-sm text-muted-foreground">
              Nearby hospital lookups query public <strong>OpenStreetMap</strong> Nominatim/Overpass APIs using only city names or approximate coordinates (never personal medical data). Doctor appointments run strictly in <strong>DEMO mode</strong> using fictional doctors.
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Trash2 className="h-5 w-5 text-destructive" aria-hidden="true" />
                <span>Right to Delete Your Account & Data</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-sm text-muted-foreground">
              <p>
                You can delete individual assessments anytime from History, or permanently erase your entire account, assessments, and demo bookings in one click from your Profile.
              </p>
              {user && (
                <Link to="/profile">
                  <Button variant="outline" size="sm">
                    Manage or Delete Account
                  </Button>
                </Link>
              )}
            </CardContent>
          </Card>
        </div>

        <DisclaimerBanner />
      </div>
    </PrivacyShell>
  );
}

export default PrivacyPage;
