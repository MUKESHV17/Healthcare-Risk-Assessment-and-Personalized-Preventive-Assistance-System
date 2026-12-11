import { Sparkles } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { EmptyState } from "@/components/common/EmptyState";
import { Button } from "@/components/ui/button";

export function FeaturePlaceholderPage({
  title,
  description,
}: {
  title: string;
  description: string;
}) {
  const { t } = useTranslation();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight">{title}</h1>
        <p className="mt-1 text-sm text-muted-foreground">{description}</p>
      </div>

      <DisclaimerBanner />

      <EmptyState
        icon={<Sparkles className="h-7 w-7" aria-hidden="true" />}
        title={title}
        description={t("common.comingSoon")}
        action={
          <Link to="/dashboard">
            <Button variant="outline">Back to Dashboard</Button>
          </Link>
        }
      />
    </div>
  );
}
