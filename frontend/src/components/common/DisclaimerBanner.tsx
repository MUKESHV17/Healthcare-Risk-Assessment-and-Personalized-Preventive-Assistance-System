import { ShieldAlert } from "lucide-react";
import { useTranslation } from "react-i18next";

export function DisclaimerBanner({ compact = false }: { compact?: boolean }) {
  const { t } = useTranslation();

  return (
    <div
      role="note"
      className={
        compact
          ? "flex items-center justify-center gap-2 border-t border-border bg-card/80 px-4 py-2.5 text-xs text-muted-foreground"
          : "flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50/90 px-4 py-3 text-sm text-amber-950 dark:border-amber-800/70 dark:bg-amber-950/40 dark:text-amber-100"
      }
    >
      <ShieldAlert
        className="mt-0.5 h-4 w-4 shrink-0 text-amber-600 dark:text-amber-400"
        aria-hidden="true"
      />
      <span>
        <strong className="font-semibold">{t("app.disclaimer")}</strong>{" "}
        {!compact && <span className="opacity-90">{t("app.disclaimerDetail")}</span>}
      </span>
    </div>
  );
}
