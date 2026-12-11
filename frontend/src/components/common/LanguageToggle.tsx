import { Languages } from "lucide-react";
import { useTranslation } from "react-i18next";

import { setAppLanguage } from "@/i18n";

export function LanguageToggle() {
  const { i18n } = useTranslation();
  const isTamil = i18n.language === "ta";

  const toggle = () => {
    setAppLanguage(isTamil ? "en" : "ta");
  };

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label="Toggle language between English and Tamil"
      className="inline-flex h-9 items-center gap-1.5 rounded-xl border border-border bg-card px-3 text-xs font-semibold text-foreground transition-colors hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
    >
      <Languages className="h-3.5 w-3.5 text-primary" aria-hidden="true" />
      <span>{isTamil ? "தமிழ்" : "EN"}</span>
    </button>
  );
}
