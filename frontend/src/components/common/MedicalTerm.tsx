import { HelpCircle } from "lucide-react";

import { Tooltip } from "@/components/ui/tooltip";

interface MedicalTermProps {
  term: string;
  definition: string;
}

export function MedicalTerm({ term, definition }: MedicalTermProps) {
  return (
    <Tooltip content={definition}>
      <span
        tabIndex={0}
        className="inline-flex cursor-help items-center gap-1 border-b border-dashed border-primary/50 font-medium text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
      >
        <span>{term}</span>
        <HelpCircle className="h-3.5 w-3.5 text-primary" aria-hidden="true" />
      </span>
    </Tooltip>
  );
}
