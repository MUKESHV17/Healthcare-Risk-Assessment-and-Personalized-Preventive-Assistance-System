import * as React from "react";
import { createContext, useContext, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

import { fetchLabReferenceApi, type LabReferenceItem } from "@/lib/api";

interface LabReferenceContextValue {
  labs: Record<string, LabReferenceItem>;
  getLocalizedLab: (
    key: string,
    fallbackLabel?: string
  ) => { label: string; description: string; normalRange?: string };
}

const LabReferenceContext = createContext<LabReferenceContextValue | undefined>(
  undefined
);

export function LabReferenceProvider({
  children,
}: {
  children: React.ReactNode;
}) {
  const [labs, setLabs] = useState<Record<string, LabReferenceItem>>({});
  const { i18n } = useTranslation();

  useEffect(() => {
    let active = true;
    fetchLabReferenceApi()
      .then((res) => {
        if (active) setLabs(res.labs);
      })
      .catch(() => {
        /* ignore if offline */
      });
    return () => {
      active = false;
    };
  }, []);

  const getLocalizedLab = (key: string, fallbackLabel?: string) => {
    const item = labs[key];
    const isTa = i18n.language === "ta";
    if (!item) {
      return {
        label: fallbackLabel ?? key,
        description: "",
      };
    }
    return {
      label: isTa ? item.display_name_ta : item.display_name,
      description: isTa ? item.description_ta : item.description_en,
      normalRange: item.normal_range_text,
    };
  };

  return (
    <LabReferenceContext.Provider value={{ labs, getLocalizedLab }}>
      {children}
    </LabReferenceContext.Provider>
  );
}

export function useLabReference(): LabReferenceContextValue {
  const ctx = useContext(LabReferenceContext);
  if (!ctx) {
    throw new Error("useLabReference must be used within LabReferenceProvider");
  }
  return ctx;
}
