import { useEffect, useState } from "react";
import { motion } from "framer-motion";

import { RiskBadge, type RiskLevel } from "@/components/common/RiskBadge";

interface RiskGaugeProps {
  title: string;
  percentage: number;
  level: RiskLevel;
  subtitle?: string;
}

export function RiskGauge({ title, percentage, level, subtitle }: RiskGaugeProps) {
  const clamped = Math.max(0, Math.min(100, percentage));
  const [displayPct, setDisplayPct] = useState(0);

  useEffect(() => {
    let frame = 0;
    const steps = 24;
    const timer = window.setInterval(() => {
      frame += 1;
      const next = Math.round((clamped * frame) / steps);
      setDisplayPct(next);
      if (frame >= steps) {
        setDisplayPct(Math.round(clamped));
        window.clearInterval(timer);
      }
    }, 20);
    return () => window.clearInterval(timer);
  }, [clamped]);

  const radius = 64;
  const circumference = Math.PI * radius;
  const strokeDashoffset = circumference * (1 - clamped / 100);

  const strokeColor =
    level === "Low"
      ? "#10b981"
      : level === "Moderate"
      ? "#f59e0b"
      : "#ef4444";

  return (
    <div className="flex flex-col items-center rounded-2xl border border-border bg-card p-5 text-center med-card-shadow">
      <div className="relative h-24 w-44">
        <svg viewBox="0 0 160 92" className="h-full w-full overflow-visible">
          <path
            d="M 16 80 A 64 64 0 0 1 144 80"
            fill="none"
            stroke="currentColor"
            className="text-muted"
            strokeWidth="12"
            strokeLinecap="round"
          />
          <motion.path
            d="M 16 80 A 64 64 0 0 1 144 80"
            fill="none"
            stroke={strokeColor}
            strokeWidth="12"
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset }}
            transition={{ duration: 0.75, ease: "easeOut" }}
          />
        </svg>
        <div className="absolute inset-x-0 bottom-0 flex flex-col items-center">
          <span className="text-2xl font-extrabold tracking-tight">{displayPct}%</span>
        </div>
      </div>

      <h4 className="mt-2 text-base font-bold">{title}</h4>
      <div className="mt-2">
        <RiskBadge level={level} />
      </div>
      {subtitle && (
        <p className="mt-2 text-xs text-muted-foreground">{subtitle}</p>
      )}
    </div>
  );
}
