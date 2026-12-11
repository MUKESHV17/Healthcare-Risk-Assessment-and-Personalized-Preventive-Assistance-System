import * as React from "react";
import { useState } from "react";
import { Save, ShieldAlert, Trash2, UserCircle2 } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Link, useNavigate } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Modal } from "@/components/ui/modal";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import { setAppLanguage } from "@/i18n";
import { deleteMyAccountApi, extractApiError, updateProfileApi } from "@/lib/api";

export function ProfilePage() {
  const { user, refreshUser, logout } = useAuth();
  const { t } = useTranslation();
  const { toast } = useToast();
  const navigate = useNavigate();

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
  const [deleteOpen, setDeleteOpen] = useState(false);
  const [confirmWord, setConfirmWord] = useState("");
  const [deletingAccount, setDeletingAccount] = useState(false);

  const handleDeleteAccount = async () => {
    if (confirmWord !== "DELETE") return;
    setDeletingAccount(true);
    try {
      await deleteMyAccountApi();
      toast({
        variant: "success",
        title: t("profile.deletedToast"),
      });
      logout();
      navigate("/");
    } catch (err) {
      toast({
        variant: "error",
        title: "Account deletion failed",
        description: extractApiError(err),
      });
    } finally {
      setDeletingAccount(false);
      setDeleteOpen(false);
    }
  };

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

      <Card className="border-destructive/40 bg-red-50/40 dark:bg-red-950/20">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base text-destructive">
            <ShieldAlert className="h-5 w-5" aria-hidden="true" />
            <span>{t("profile.dangerTitle")}</span>
          </CardTitle>
          <CardDescription>{t("profile.dangerDesc")}</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap items-center justify-between gap-3">
          <Link
            to="/privacy"
            className="text-xs font-semibold text-primary underline underline-offset-4"
          >
            Read our Privacy & Data Security Notice
          </Link>
          <Button
            variant="destructive"
            size="sm"
            onClick={() => {
              setConfirmWord("");
              setDeleteOpen(true);
            }}
          >
            <Trash2 className="h-4 w-4" aria-hidden="true" />
            <span>{t("profile.deleteAccountBtn")}</span>
          </Button>
        </CardContent>
      </Card>

      <Modal
        open={deleteOpen}
        onClose={() => setDeleteOpen(false)}
        title={t("profile.deleteConfirmTitle")}
        description={t("profile.deleteConfirmDesc")}
      >
        <div className="space-y-4">
          <div>
            <label
              htmlFor="confirm-delete-input"
              className="mb-1.5 block text-xs font-semibold"
            >
              Type <span className="font-mono text-destructive">DELETE</span> to confirm
            </label>
            <input
              id="confirm-delete-input"
              type="text"
              value={confirmWord}
              onChange={(e) => setConfirmWord(e.target.value)}
              placeholder="DELETE"
              className="h-10 w-full rounded-xl border border-input bg-background px-3 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setDeleteOpen(false)}>
              Cancel
            </Button>
            <Button
              variant="destructive"
              disabled={confirmWord !== "DELETE"}
              loading={deletingAccount}
              onClick={handleDeleteAccount}
            >
              {t("profile.deleteAccountBtn")}
            </Button>
          </div>
        </div>
      </Modal>

      <DisclaimerBanner />
    </div>
  );
}
