import { describe, expect, it } from "vitest";

import { BIOMARKER_SPEC_MAP, computeBmi } from "./biomarkers";

describe("biomarkers metadata", () => {
  it("computes BMI accurately for realistic anthropometric inputs", () => {
    expect(computeBmi(170, 70)).toBe(24.2);
    expect(computeBmi(0, 70)).toBeNull();
  });

  it("includes clinical bounds for core screening markers", () => {
    expect(BIOMARKER_SPEC_MAP.glucose.normalRange).toContain("mg/dL");
    expect(BIOMARKER_SPEC_MAP.serum_creatinine.min).toBe(0.1);
  });
});
