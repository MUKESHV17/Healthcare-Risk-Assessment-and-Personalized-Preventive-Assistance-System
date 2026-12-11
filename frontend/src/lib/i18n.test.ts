import { describe, expect, it } from "vitest";

import en from "@/locales/en.json";
import ta from "@/locales/ta.json";

function collectKeys(obj: Record<string, unknown>, prefix = ""): string[] {
  const keys: string[] = [];
  for (const [k, v] of Object.entries(obj)) {
    const path = prefix ? `${prefix}.${k}` : k;
    if (v && typeof v === "object" && !Array.isArray(v)) {
      keys.push(...collectKeys(v as Record<string, unknown>, path));
    } else {
      keys.push(path);
    }
  }
  return keys.sort();
}

describe("bilingual locales parity & mandatory disclaimer", () => {
  it("contains matching English and Tamil translation keys", () => {
    expect(collectKeys(en)).toEqual(collectKeys(ta));
  });

  it("includes screening disclaimers and Phase 11 privacy/model navigation labels", () => {
    expect(en.app.disclaimer).toBe("This is a screening aid, not a diagnosis.");
    expect(en.nav.modelMethod).toBeTruthy();
    expect(en.nav.privacy).toBeTruthy();
    expect(en.profile.deleteAccountBtn).toBeTruthy();
    expect(ta.nav.modelMethod).toBeTruthy();
    expect(ta.nav.privacy).toBeTruthy();
    expect(ta.profile.deleteAccountBtn).toBeTruthy();
  });
});
