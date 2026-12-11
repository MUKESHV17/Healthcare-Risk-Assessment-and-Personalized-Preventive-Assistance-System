# MedRisk AI — Preventive Recommendation Clinical Sources

> **Mandatory Disclaimer:** *This is a screening aid, not a diagnosis.*

MedRisk AI uses a **transparent, deterministic rule-based engine** (`/backend/app/services/recommendation.py` + `/backend/app/data/preventive_rules.json`) with **no LLM black-box generation** for clinical guidance. Every recommendation rule maps directly to public, peer-reviewed preventive health guidelines listed below.

---

## Rule Categories & Public Guideline Sources

| Rule Category | Guideline Source | Specific Recommendations Adopted |
| --- | --- | --- |
| **Indian Dietary Patterns & Portions** | **ICMR–National Institute of Nutrition (NIN)** — *Dietary Guidelines for Indians (2024)* | Replacing refined white rice portions with millets (`ragi`, `jowar`, `kambu`), balancing plate halves with vegetables/greens, limiting visible cooking oil (`3–4 tsp/day`), avoiding ultra-processed foods, and limiting salt `< 5 g/day`. |
| **Sodium & Salt Targets** | **World Health Organization (WHO)** — *Sodium Intake for Adults and Children* | Daily salt intake `< 5 g/day` (`< 2 g/day` sodium), cutting hidden salt from pickles, papad, salted snacks, and processed mixes. |
| **Physical Activity & Sedentary Rules** | **WHO** — *Guidelines on Physical Activity and Sedentary Behaviour (2020)* | `150–300 min/week` of moderate aerobic activity (e.g., brisk walking, cycling) plus `2+ days/week` of muscle-strengthening exercises; gradual, safe ramp-up (`15–20 min/day`) for older adults (`60+`) or High cardiovascular risk. |
| **Diabetes Risk & Glycemic Lifestyle** | **American Diabetes Association (ADA)** — *Standards of Care in Diabetes* | Low-glycemic whole grains, pairing carbohydrates with fiber/protein (`dal`, vegetables), post-meal 15-minute walks, avoiding sugar-sweetened beverages, and `3-month` HbA1c retest cadence when risk is elevated. |
| **Cardiovascular & Lipid Guidance** | **American Heart Association (AHA) / ACC** — *Guideline on the Primary Prevention of Cardiovascular Disease* | Limiting saturated/trans fats (`ghee` excess, deep-fried snacks, vanaspati), increasing nuts/flaxseed, regular home BP monitoring, strict tobacco cessation, and prompt physician/ECG evaluation for High risk. |
| **Kidney Protection & Potassium Caution** | **KDIGO** — *Clinical Practice Guideline for the Evaluation and Management of Chronic Kidney Disease* | Avoiding unprescribed NSAID painkillers/herbal powders, strict sodium reduction, early `creatinine`/`eGFR`/urine albumin follow-up (`2–4 weeks` / `3 months`), and potassium-conscious vegetable preparation when potassium is borderline/high (`>= 5.0 mEq/L`). |
| **Liver & Fatty-Liver Prevention** | **AASLD / INASL** — *Practice Guidance on Metabolic Dysfunction–Associated Steatotic Liver Disease (MASLD/NAFLD)* | Complete alcohol avoidance when liver risk/enzymes are elevated, cutting added fructose/sugary drinks, gradual sustainable weight reduction, and prompt ultrasound + LFT review for High risk. |

---

## Safety Guardrails Enforced by Code
1. **No Prescribing:** The engine never suggests drug names, supplements, or medication doses.
2. **Mandatory Escalation:** Any `High` risk prediction triggers a prominent `"Consult a doctor promptly"` directive and `urgent` specialist priority.
3. **Always Screener-Only:** Every response includes `"This is a screening aid, not a diagnosis."` in English and Tamil.
