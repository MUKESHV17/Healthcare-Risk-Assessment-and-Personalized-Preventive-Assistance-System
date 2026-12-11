"""Rule-based, bilingual (English + Tamil) preventive recommendation engine.

Reads deterministic clinical/dietary rules from ``backend/app/data/preventive_rules.json``.
No LLM is used; every rule maps to public preventive guidelines documented in
``docs/RECOMMENDATION_SOURCES.md``.
"""

from __future__ import annotations

import copy
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.core.config import BACKEND_DIR
from app.services.ml_service import predict_all

PREVENTIVE_RULES_PATH = BACKEND_DIR / "app" / "data" / "preventive_rules.json"
RISK_DELTA_EPSILON = 0.01  # 1 percentage point threshold


@lru_cache(maxsize=1)
def load_preventive_rules() -> dict[str, Any]:
    """Load and cache preventive_rules.json."""
    return json.loads(PREVENTIVE_RULES_PATH.read_text(encoding="utf-8"))


def _build_plain_why(
    disease: str,
    prediction: dict[str, Any],
    rules: dict[str, Any],
) -> tuple[str, str]:
    """Translate top SHAP factors into plain English and Tamil sentences."""
    factor_templates: dict[str, Any] = rules["factor_explanations"]
    level = prediction.get("level", "Low")
    top_factors = prediction.get("top_factors", [])

    if level == "Low":
        protective = [f for f in top_factors if f.get("direction") == "decreases_risk"][:2]
        chosen = protective or top_factors[:2]
        en_parts: list[str] = []
        ta_parts: list[str] = []
        for factor in chosen:
            fname = factor["feature"]
            tpl = factor_templates.get(fname)
            if tpl:
                en_parts.append(tpl["normal_en"])
                ta_parts.append(tpl["normal_ta"])
            else:
                en_parts.append(f"{factor['display_name']} ({factor['value']} {factor['unit']}) is in a reassuring range")
                ta_parts.append(f"{factor['display_name']} ({factor['value']} {factor['unit']}) நல்ல நிலையில் உள்ளது")

        why_en = (
            "Your screening markers look reassuring mainly because " + "; ".join(en_parts) + "."
            if en_parts
            else "Your entered markers currently suggest low screening risk."
        )
        why_ta = (
            "உங்கள் பரிசோதனை அளவுகள் சீராக உள்ளன; குறிப்பாக " + ", ".join(ta_parts) + "."
            if ta_parts
            else "தற்போதைய அளவுகள் குறைந்த ஆபத்தையே காட்டுகின்றன."
        )
        return why_en, why_ta

    drivers = [f for f in top_factors if f.get("direction") == "increases_risk"][:2]
    chosen = drivers or top_factors[:2]
    en_parts = []
    ta_parts = []
    for factor in chosen:
        fname = factor["feature"]
        tpl = factor_templates.get(fname)
        if tpl:
            en_parts.append(f"{tpl['high_en']} ({factor['value']} {factor['unit']})")
            ta_parts.append(f"{tpl['high_ta']} ({factor['value']} {factor['unit']})")
        else:
            en_parts.append(f"{factor['display_name']} is {factor['value']} {factor['unit']}")
            ta_parts.append(f"{factor['display_name']} அளவு {factor['value']} {factor['unit']} ஆக உள்ளது")

    disease_en = rules["disease_rules"][disease]["display_name_en"].lower()
    disease_ta = rules["disease_rules"][disease]["display_name_ta"]
    why_en = (
        f"Your {disease_en} screening score is {level.lower()} mainly because "
        + " and ".join(en_parts)
        + "."
    )
    why_ta = (
        f"உங்கள் {disease_ta} பரிசோதனை அளவு சற்று உயர்ந்துள்ளதற்கு முக்கிய காரணம்: "
        + "; ".join(ta_parts)
        + "."
    )
    return why_en, why_ta


def _build_diet_plan(
    elevated_diseases: list[str],
    high_diseases: list[str],
    verified_values: dict[str, Any],
    diet_type: str,
    rules: dict[str, Any],
) -> dict[str, Any]:
    """Construct Indian-food-friendly eat_more/limit/avoid lists and 1-day meal plan."""
    diet_rules = rules["diet"]
    eat_more = list(diet_rules["base_eat_more"])
    limit = list(diet_rules["base_limit"])
    avoid = list(diet_rules["base_avoid"])

    overlays = diet_rules["overlays"]
    active_overlays: list[str] = []

    if "diabetes" in elevated_diseases:
        active_overlays.append("diabetes")
    if "heart" in elevated_diseases:
        active_overlays.append("heart")
    if "kidney" in elevated_diseases:
        active_overlays.append("kidney")
    if "liver" in elevated_diseases:
        active_overlays.append("liver")

    potassium = verified_values.get("potassium")
    potassium_caution = bool(
        isinstance(potassium, (int, float))
        and (
            float(potassium) >= 5.0
            or ("kidney" in high_diseases and float(potassium) >= 4.7)
        )
    )
    if potassium_caution:
        active_overlays.append("high_potassium")

    for key in active_overlays:
        ov = overlays[key]
        eat_more.append(ov["eat_more"])
        limit.append(ov["limit"])
        avoid.append(ov["avoid"])

    meal_key = diet_type if diet_type in diet_rules["meal_plans"] else "veg"
    sample_meal_plan = copy.deepcopy(diet_rules["meal_plans"][meal_key])

    # Tailor sample meal plan cleanly for diabetes/kidney/heart risks
    if "diabetes" in elevated_diseases:
        sample_meal_plan["lunch"]["en"] += " (keep rice/roti modest and eat salad first)"
        sample_meal_plan["lunch"]["ta"] += " (முதலில் சாலட் சாப்பிட்டு, சாதம்/சப்பாத்தியை அளவாக எடுக்கவும்)"
    if potassium_caution:
        sample_meal_plan["mid_morning"] = {
            "en": "1 small apple or pear (avoid coconut water and banana while potassium is elevated)",
            "ta": "1 சிறிய ஆப்பிள் அல்லது பேரிக்காய் (பொட்டாசியம் அதிகம் உள்ளதால் இளநீர், வாழைப்பழத்தைத் தவிர்க்கவும்)",
        }

    return {
        "diet_type": meal_key,
        "potassium_caution": potassium_caution,
        "eat_more": eat_more,
        "limit": limit,
        "avoid": avoid,
        "sample_meal_plan": sample_meal_plan,
        "sample_meal_plans_all": {
            "veg": diet_rules["meal_plans"]["veg"],
            "non_veg": diet_rules["meal_plans"]["non_veg"],
        },
    }


def _build_activity_plan(
    *,
    age: float | None,
    bmi: float | None,
    high_diseases: list[str],
    elevated_diseases: list[str],
    activity: str,
    smoking: str,
    alcohol: str,
) -> dict[str, Any]:
    """Generate safe, age/BMI/risk-tailored weekly activity plan."""
    older_adult = age is not None and age >= 60
    high_cardiac_or_any_high = "heart" in elevated_diseases or len(high_diseases) > 0
    overweight = bmi is not None and bmi >= 25.0

    if high_cardiac_or_any_high or older_adult:
        weekly_minutes = 120 if high_cardiac_or_any_high else 150
        strength_days = 2
        intensity = "gentle_to_moderate"
        schedule_en = (
            "Start gently with 15–20 minutes of flat-ground brisk walking after breakfast or dinner "
            "(building up toward 120–150 min/week), plus 2 days of light stretching, chair squats, or yoga."
        )
        schedule_ta = (
            "காலை அல்லது இரவு உணவுக்குப் பின் 15–20 நிமிடம் சமதள நடைப்பயிற்சியுடன் மெதுவாகத் தொடங்கி "
            "(வாரத்திற்கு 120–150 நிமிடங்கள்), வாரம் 2 நாட்கள் இலகுவான யோகா அல்லது தசை பயிற்சி செய்யவும்."
        )
        safety_en = (
            "Stop immediately and seek care if you feel chest discomfort, dizziness, or unusual breathlessness. "
            "Check with your doctor before starting vigorous workouts."
        )
        safety_ta = (
            "நெஞ்சு வலி, தலைசுற்றல் அல்லது மூச்சுத் திணறல் ஏற்பட்டால் உடனடியாக நிறுத்தி மருத்துவரை அணுகவும்."
        )
    else:
        weekly_minutes = 180 if overweight else 150
        strength_days = 2
        intensity = "moderate"
        if activity in {"sedentary", "light"}:
            schedule_en = (
                f"Build up to {weekly_minutes} minutes/week of brisk walking or cycling (30 min × 5 days) "
                "plus 2 days of bodyweight strength exercises and 10-minute post-meal walks."
            )
            schedule_ta = (
                f"வாரத்திற்கு {weekly_minutes} நிமிடங்கள் வேகமான நடைப்பயிற்சி அல்லது சைக்கிள் ஓட்டுதல் (நாளொன்றுக்கு 30 நிமிடம் × 5 நாட்கள்) "
                "மற்றும் வாரம் 2 நாட்கள் தசை வலுவூட்டும் பயிற்சிகள் செய்யவும்."
            )
        else:
            schedule_en = (
                f"Maintain {weekly_minutes} minutes/week of brisk walking, swimming, or cycling "
                "alongside 2 strength-training sessions and minimal prolonged sitting."
            )
            schedule_ta = (
                f"வாரத்திற்கு {weekly_minutes} நிமிடங்கள் நடைப்பயிற்சி/சைக்கிள் மற்றும் வாரம் 2 நாட்கள் "
                "தசை பயிற்சியைத் தொடர்ந்து செய்யவும்."
            )
        safety_en = "Warm up for 5 minutes and stay hydrated with plain water."
        safety_ta = "பயிற்சிக்கு முன் 5 நிமிடம் வார்ம்-அப் செய்து போதுமான தண்ணீர் குடிக்கவும்."

    extra_notes_en: list[str] = []
    extra_notes_ta: list[str] = []
    if smoking in {"current", "former"}:
        extra_notes_en.append("Avoid tobacco completely; quitting rapidly improves blood vessel and kidney health.")
        extra_notes_ta.append("புகைப்பிடிப்பதை முற்றிலும் நிறுத்துவது இதயம் மற்றும் சிறுநீரக ஆரோக்கியத்தை விரைவில் மேம்படுத்தும்.")
    if alcohol != "none":
        extra_notes_en.append("Avoid alcohol, especially if liver or blood pressure markers are elevated.")
        extra_notes_ta.append("கல்லீரல் மற்றும் இரத்த அழுத்தப் பாதுகாப்பிற்காக மதுவைத் தவிர்க்கவும்.")

    return {
        "weekly_minutes": weekly_minutes,
        "strength_days_per_week": strength_days,
        "intensity": intensity,
        "schedule_en": schedule_en,
        "schedule_ta": schedule_ta,
        "safety_note_en": safety_en,
        "safety_note_ta": safety_ta,
        "habit_notes_en": extra_notes_en,
        "habit_notes_ta": extra_notes_ta,
    }


def generate_preventive_plan(
    predictions: dict[str, Any],
    verified_values: dict[str, Any],
    lifestyle: dict[str, Any] | None = None,
    language: str = "en",
    user_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate a transparent, rule-based, bilingual (EN + TA) preventive plan."""
    rules = load_preventive_rules()
    lifestyle = lifestyle or {}
    user_profile = user_profile or {}

    diet_type = str(lifestyle.get("diet_type", "veg")).lower()
    activity = str(lifestyle.get("activity", "moderate")).lower()
    smoking = str(lifestyle.get("smoking", "never")).lower()
    alcohol = str(lifestyle.get("alcohol", "none")).lower()

    age = verified_values.get("age", user_profile.get("age"))
    bmi = verified_values.get("bmi")
    height_cm = user_profile.get("height_cm")
    weight_kg = user_profile.get("weight_kg")

    predicted_map: dict[str, dict[str, Any]] = predictions.get("predictions", {})
    elevated_diseases = [
        d for d, info in predicted_map.items() if info.get("level") in {"Moderate", "High"}
    ]
    high_diseases = [
        d for d, info in predicted_map.items() if info.get("level") == "High"
    ]

    # 1. Two-line plain-language summary (EN + TA)
    if high_diseases:
        names_en = ", ".join(rules["disease_rules"][d]["display_name_en"] for d in high_diseases)
        names_ta = ", ".join(rules["disease_rules"][d]["display_name_ta"] for d in high_diseases)
        summary_en = (
            f"Your screening shows higher risk signals for {names_en}. "
            "Consult a doctor promptly with this report and start the gentle food and walking steps below."
        )
        summary_ta = (
            f"உங்கள் பரிசோதனையில் {names_ta} ஆகியவற்றிற்கு அதிக ஆபத்து அறிகுறிகள் உள்ளன. "
            "உடனடியாக மருத்துவரை அணுகி, கீழே உள்ள உணவு மற்றும் நடைப்பயிற்சி மாற்றங்களைத் தொடங்கவும்."
        )
    elif elevated_diseases:
        names_en = ", ".join(rules["disease_rules"][d]["display_name_en"] for d in elevated_diseases)
        names_ta = ", ".join(rules["disease_rules"][d]["display_name_ta"] for d in elevated_diseases)
        summary_en = (
            f"Your screening shows moderate risk signals for {names_en}. "
            "Small daily changes in Indian home meals, salt, and walking can noticeably improve your next report."
        )
        summary_ta = (
            f"உங்கள் பரிசோதனையில் {names_ta} ஆகியவற்றிற்கு மிதமான ஆபத்து தெரிகிறது. "
            "தினசரி உணவு, உப்பு மற்றும் நடைப்பயிற்சியில் சிறிய மாற்றங்கள் அடுத்த அறிக்கையை மேம்படுத்தும்."
        )
    else:
        summary_en = (
            "Good news: all screened markers currently fall in the Low risk band. "
            "Keep up balanced home-cooked meals, daily movement, and routine yearly checkups."
        )
        summary_ta = (
            "நல்ல செய்தி: பரிசோதிக்கப்பட்ட அனைத்து அளவுகளும் தற்போது குறைந்த ஆபத்து நிலையிலேயே உள்ளன. "
            "ஆரோக்கியமான வீட்டு உணவு, நடைப்பயிற்சி மற்றும் வருடாந்திர பரிசோதனையைத் தொடரவும்."
        )

    # 2. Per-disease why & what to do
    per_disease: dict[str, dict[str, Any]] = {}
    retest_schedule: list[dict[str, Any]] = []
    warning_signs: list[dict[str, Any]] = []
    specialist_recommendations: list[dict[str, Any]] = []

    urgency_map = {"Low": "routine", "Moderate": "soon", "High": "urgent"}

    for disease, pred in predicted_map.items():
        d_rule = rules["disease_rules"][disease]
        level = pred["level"]
        why_en, why_ta = _build_plain_why(disease, pred, rules)
        action = d_rule["what_to_do"][level]
        retest = d_rule["retest"][level]

        per_disease[disease] = {
            "disease": disease,
            "display_name_en": d_rule["display_name_en"],
            "display_name_ta": d_rule["display_name_ta"],
            "risk_level": level,
            "probability": pred["probability"],
            "percentage": pred["percentage"],
            "why_en": why_en,
            "why_ta": why_ta,
            "what_to_do_en": action["en"],
            "what_to_do_ta": action["ta"],
        }

        retest_schedule.append(
            {
                "disease": disease,
                "risk_level": level,
                "test_en": retest["test_en"],
                "test_ta": retest["test_ta"],
                "when_en": retest["when_en"],
                "when_ta": retest["when_ta"],
                "months": retest["months"],
            }
        )

        if level in {"Moderate", "High"}:
            warning_signs.append(
                {
                    "disease": disease,
                    "en": d_rule["warning_signs"]["en"],
                    "ta": d_rule["warning_signs"]["ta"],
                }
            )
            specialist_recommendations.append(
                {
                    "disease": disease,
                    "risk_level": level,
                    "specialist_en": d_rule["specialist_en"],
                    "specialist_ta": d_rule["specialist_ta"],
                    "specialist": d_rule["specialist_en"],
                    "urgency": urgency_map[level],
                }
            )

    retest_schedule.sort(key=lambda item: item["months"])

    if not warning_signs:
        warning_signs.append(
            {
                "disease": "general",
                "en": "Seek urgent care for chest pain, sudden shortness of breath, fainting, leg swelling, or yellowing of eyes.",
                "ta": "நெஞ்சு வலி, திடீர் மூச்சுத் திணறல், மயக்கம், கால் வீக்கம் அல்லது கண்கள் மஞ்சள் நிறமாதல் ஏற்பட்டால் உடனடியாக மருத்துவரை அணுகவும்.",
            }
        )

    if not specialist_recommendations:
        specialist_recommendations.append(
            {
                "disease": "general",
                "risk_level": "Low",
                "specialist_en": "General Physician (routine annual checkup)",
                "specialist_ta": "பொது மருத்துவர் (வருடாந்திர வழக்கமான பரிசோதனை)",
                "specialist": "General Physician (routine annual checkup)",
                "urgency": "routine",
            }
        )
    else:
        urgency_rank = {"urgent": 0, "soon": 1, "routine": 2}
        specialist_recommendations.sort(key=lambda s: urgency_rank[s["urgency"]])

    # 3. Diet Plan
    diet_plan = _build_diet_plan(
        elevated_diseases,
        high_diseases,
        verified_values,
        diet_type,
        rules,
    )

    # 4. Activity Plan
    activity_plan = _build_activity_plan(
        age=float(age) if isinstance(age, (int, float)) else None,
        bmi=float(bmi) if isinstance(bmi, (int, float)) else None,
        high_diseases=high_diseases,
        elevated_diseases=elevated_diseases,
        activity=activity,
        smoking=smoking,
        alcohol=alcohol,
    )

    # 5. Lifestyle Targets
    target_weight_range = None
    if isinstance(height_cm, (int, float)) and float(height_cm) > 50:
        h_m = float(height_cm) / 100.0
        min_w = round(18.5 * h_m * h_m, 1)
        max_w = round(23.5 * h_m * h_m, 1)
        target_weight_range = f"{min_w} - {max_w} kg"

    bp_or_kidney_risk = (
        "kidney" in elevated_diseases
        or "heart" in elevated_diseases
        or (isinstance(verified_values.get("resting_bp"), (int, float)) and float(verified_values["resting_bp"]) >= 130)
    )
    salt_target = "< 4 g/day (< 1 tsp)" if bp_or_kidney_risk else "< 5 g/day (1 tsp max)"
    steps_target = "6,000 - 8,000 steps/day (gradual ramp-up)" if (high_diseases or (isinstance(age, (int, float)) and age >= 60)) else "8,000 - 10,000 steps/day"

    lifestyle_targets = {
        "target_bmi_range": "18.5 - 23.5 kg/m² (Asian-Indian adult reference)",
        "current_bmi": round(float(bmi), 1) if isinstance(bmi, (int, float)) else None,
        "current_weight_kg": float(weight_kg) if isinstance(weight_kg, (int, float)) else None,
        "target_weight_range_kg": target_weight_range,
        "salt_limit": salt_target,
        "daily_steps_target": steps_target,
        "sleep_hours": "7 - 8 hours/night",
        "smoking_target_en": "Zero tobacco / seek cessation support" if smoking != "never" else "Stay tobacco-free",
        "alcohol_target_en": "Avoid alcohol completely" if "liver" in elevated_diseases else "Avoid or strictly minimize alcohol",
    }

    # 6. Safety & Mandatory Disclaimer
    has_high = len(high_diseases) > 0
    safety = {
        "consult_doctor_prominent": has_high,
        "primary_call_to_action_en": (
            rules["safety"]["high_risk_banner_en"]
            if has_high
            else "Share this screening summary at your next doctor visit."
        ),
        "primary_call_to_action_ta": (
            rules["safety"]["high_risk_banner_ta"]
            if has_high
            else "உங்கள் அடுத்த மருத்துவ ஆலோசனையின்போது இந்தப் பரிசோதனை சுருக்கத்தைக் காட்டவும்."
        ),
        "no_prescription_note_en": rules["safety"]["no_prescription_note_en"],
        "no_prescription_note_ta": rules["safety"]["no_prescription_note_ta"],
        "disclaimer_en": rules["disclaimer"]["en"],
        "disclaimer_ta": rules["disclaimer"]["ta"],
    }

    # Compatibility summary lists
    diet_advice = [item["en"] for item in diet_plan["eat_more"][:3]] + [
        f"Limit: {item['en']}" for item in diet_plan["limit"][:2]
    ]

    return {
        "language": language,
        "summary": {
            "en": summary_en,
            "ta": summary_ta,
        },
        "per_disease": per_disease,
        "diet_plan": diet_plan,
        "activity_plan": activity_plan,
        "retest_schedule": retest_schedule,
        "warning_signs": warning_signs,
        "specialist_recommendations": specialist_recommendations,
        "lifestyle_targets": lifestyle_targets,
        "safety": safety,
        # Backward-compatible convenience fields
        "diet_advice": diet_advice,
        "recommended_specialists": specialist_recommendations,
        "disclaimer": rules["disclaimer"]["en"],
    }


def _classify_delta(before_prob: float, after_prob: float) -> str:
    diff = after_prob - before_prob
    if diff < -RISK_DELTA_EPSILON:
        return "improved"
    if diff > RISK_DELTA_EPSILON:
        return "worsened"
    return "same"


def run_what_if(
    base_values: dict[str, Any],
    modified_inputs: dict[str, Any],
    *,
    base_predictions: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute before vs. after disease risks when modifying one or more inputs."""
    merged_values = dict(base_values)
    for key, val in modified_inputs.items():
        if val is not None:
            merged_values[key] = val

    baseline = base_predictions if base_predictions is not None else predict_all(base_values)
    simulated = predict_all(merged_values)

    base_map = baseline.get("predictions", {})
    sim_map = simulated.get("predictions", {})

    diseases: dict[str, dict[str, Any]] = {}
    for disease, new_pred in sim_map.items():
        base_pred = base_map.get(disease)
        if base_pred is not None:
            base_prob = float(base_pred["probability"])
            new_prob = float(new_pred["probability"])
            diseases[disease] = {
                "disease": disease,
                "display_name": new_pred["display_name"],
                "baseline_probability": base_prob,
                "baseline_percentage": float(base_pred["percentage"]),
                "baseline_level": base_pred["level"],
                "new_probability": new_prob,
                "new_percentage": float(new_pred["percentage"]),
                "new_level": new_pred["level"],
                "delta_probability": round(new_prob - base_prob, 4),
                "delta_percentage": round((new_prob - base_prob) * 100.0, 1),
                "status": _classify_delta(base_prob, new_prob),
                "top_factors": new_pred["top_factors"],
            }
        else:
            diseases[disease] = {
                "disease": disease,
                "display_name": new_pred["display_name"],
                "baseline_probability": None,
                "baseline_percentage": None,
                "baseline_level": None,
                "new_probability": float(new_pred["probability"]),
                "new_percentage": float(new_pred["percentage"]),
                "new_level": new_pred["level"],
                "delta_probability": None,
                "delta_percentage": None,
                "status": "new",
                "top_factors": new_pred["top_factors"],
            }

    return {
        "simulated_values": merged_values,
        "diseases": diseases,
        "not_predicted": simulated.get("not_predicted", {}),
        "disclaimer": "This is a screening aid, not a diagnosis.",
    }
