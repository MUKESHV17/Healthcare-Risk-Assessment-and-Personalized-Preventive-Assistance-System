import * as React from "react";
import { useState } from "react";
import { Save, UserCircle2 } from "lucide-react";
import { useTranslation } from "react-i18next";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import { setAppLanguage } from "@/i18n";
import { extractApiError, updateProfileApi } from "@/lib/api";

export function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const { t } = useTranslation();
  const { toast } = useToast();

  const [name, setName] = useState(user?.name ?? "");
  const [age, setAge] = useState(user?.age ? String(user.age) : "");
  const [gender, setGender] = useState<"Male" | "Female" | "Other">(
    user?.gender ?? "Male"
  );
  const [heightCm, setHeightCm] = useState(
    user?.height_cm ? String(user.height_cm) : ""
  );
  const [weightKg, setWeightKg] = useState(
    user?.weight_kg ? String(user.weight_kg) : ""
  );
  const [language, setLanguage] = useState<"en" | "ta">(user?.language ?? "en");
  const [saving, setSaving] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await updateProfileApi({
        name,
        age: age ? Number(age) : null,
        gender,
        height_cm: heightCm ? Number(heightCm) : null,
        weight_kg: weightKg ? Number(weightKg) : null,
        language,
      });
      setAppLanguage(language);
      await refreshUser();
      toast({ variant: "success", title: t("profile.savedToast") });
    } catch (err) {
      toast({
        variant: "error",
        title: "Save failed",
        description: extractApiError(err),
      });
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
          {t("profile.title")}
        </h1>
        <p className="mt-1 text-sm text-muted-foreground">
          {t("profile.subtitle")}
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <UserCircle2 className="h-5 w-5 text-primary" />
            <span>{user?.email}</span>
          </CardTitle>
          <CardDescription>{t("profile.cardDesc")}</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSave} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-xs font-semibold">
                  {t("auth.name")}
                </label>
                <input
                  type="text"
                  required
                  minLength={2}
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                />
              </div>

              <div>
                <label className="mb-1 block text-xs font-semibold">
                  {t("profile.languageLabel")}
                </label>
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value as "en" | "ta")}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                >
                  <option value="en">English</option>
                  <option value="ta">தமிழ் (Tamil)</option>
                </select>
              </div>

              <div>
                <label className="mb-1 block text-xs font-semibold">
                  {t("auth.age")}
                </label>
                <input
                  type="number"
                  min={1}
                  max={120}
                  value={age}
                  onChange={(e) => setAge(e.target.value)}
                  className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
                />
              </div>

              <div>
                <label className="mb-1 block text-xs font-semibold">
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
                <label className="mb-1 block text-xs font-semibold">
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
                <label className="mb-1 block text-xs font-semibold">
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

            <Button type="submit" variant="gradient" loading={saving}>
              <Save className="h-4 w-4" />
              <span>{t("profile.saveBtn")}</span>
            </Button>
          </form>
        </CardContent>
      </Card>

      <DisclaimerBanner />
    </div>
  );
}
