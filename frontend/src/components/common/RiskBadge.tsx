import { AlertOctagon, AlertTriangle, CheckCircle2 } from "lucide-react";
import { useTranslation } from "react-i18next";

import { Badge } from "@/components/ui/badge";

export type RiskLevel = "Low" | "Moderate" | "High";

export function RiskBadge({
  level,
  percentage,
}: {
  level: RiskLevel;
  percentage?: number;
}) {
  const { t } = useTranslation();

  const config =
    level === "Low"
      ? { variant: "low" as const, Icon: CheckCircle2, label: t("risk.low") }
      : level === "Moderate"
      ? {
          variant: "moderate" as const,
          Icon: AlertTriangle,
          label: t("risk.moderate"),
        }
      : { variant: "high" as const, Icon: AlertOctagon, label: t("risk.high") };

  const { variant, Icon, label } = config;
  return (
    <Badge variant={variant}>
      <Icon className="h-3.5 w-3.5" aria-hidden="true" />
      <span>{label}</span>
      {percentage !== undefined && <span className="font-bold">({percentage.toFixed(0)}%)</span>}
    </Badge>
  );
}
