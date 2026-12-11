"""Preventive recommendation engine stub (expanded with full bilingual Indian diet in Phase 5)."""

from __future__ import annotations

from typing import Any

SPECIALIST_BY_DISEASE: dict[str, str] = {
    "diabetes": "Diabetologist / Endocrinologist",
    "heart": "Cardiologist",
    "kidney": "Nephrologist",
    "liver": "Hepatologist / Gastroenterologist",
}


def generate_preventive_plan(
    predictions: dict[str, Any],
    verified_values: dict[str, Any],
    lifestyle: dict[str, Any] | None = None,
    language: str = "en",
) -> dict[str, Any]:
    """Generate a structured preventive care plan stub from risk predictions and lifestyle."""
    lifestyle = lifestyle or {}
    diet_type = lifestyle.get("diet_type", "veg")
    activity = lifestyle.get("activity", "moderate")
    smoking = lifestyle.get("smoking", "never")
    alcohol = lifestyle.get("alcohol", "none")

    predicted_map = predictions.get("predictions", {})
    elevated_diseases = [
        disease
        for disease, info in predicted_map.items()
        if info.get("level") in {"Moderate", "High"}
    ]
    high_diseases = [
        disease
        for disease, info in predicted_map.items()
        if info.get("level") == "High"
    ]

    if diet_type == "veg":
        diet_tip = (
            "Favor high-fiber Indian meals such as millets (ragi/jowar), dal, sprouts, "
            "steamed idli, leafy greens (palak/keerai), and low-oil sabzi; limit polished white rice and sweets."
        )
    elif diet_type == "eggetarian":
        diet_tip = (
            "Pair boiled eggs or egg whites with whole-grain chapati, dal, millets, "
            "and seasonal vegetables while keeping added oil, salt, and fried snacks low."
        )
    else:
        diet_tip = (
            "Choose grilled fish or skinless chicken in moderation alongside vegetables, "
            "dal, and whole grains; minimize red meat, deep-fried dishes, and sugary drinks."
        )

    diet_advice = [diet_tip]
    if "diabetes" in elevated_diseases:
        diet_advice.append(
            "Swap sugary beverages and refined flour for whole grains, fenugreek (methi), and portion-controlled carbs."
        )
    if "heart" in elevated_diseases:
        diet_advice.append(
            "Limit saturated fats, ghee excess, and pickles/papad salt; include soaked almonds, walnuts, and flaxseed."
        )
    if "kidney" in elevated_diseases:
        diet_advice.append(
            "Keep sodium intake low (< 2g/day) and discuss protein, potassium, and fluid targets with a doctor."
        )
    if "liver" in elevated_diseases:
        diet_advice.append(
            "Avoid alcohol completely, cut back on fried foods and fructose drinks, and prioritize fresh home-cooked meals."
        )

    activity_advice = [
        "Aim for 30–40 minutes of brisk walking, cycling, or yoga at least 5 days a week."
        if activity in {"sedentary", "light"}
        else "Maintain 150+ minutes per week of moderate aerobic exercise plus light strength training."
    ]
    if smoking in {"current", "former"}:
        activity_advice.append(
            "Seek smoking cessation support; avoiding tobacco significantly lowers cardiovascular and kidney stress."
        )
    if alcohol != "none":
        activity_advice.append(
            "Reduce or eliminate alcohol to protect liver enzymes and blood pressure."
        )

    if high_diseases:
        retest_schedule = "Repeat targeted lab tests in 4–8 weeks and review promptly with a physician."
    elif elevated_diseases:
        retest_schedule = "Repeat relevant blood tests in 3 months to monitor progress."
    else:
        retest_schedule = "Maintain routine annual preventive health checkups."

    warning_signs = [
        "Seek immediate medical care for chest pain, shortness of breath, sudden swelling in legs/face, confusion, or jaundice (yellowing of eyes/skin)."
    ]

    specialists = [
        {
            "disease": d,
            "risk_level": predicted_map[d]["level"],
            "specialist": SPECIALIST_BY_DISEASE.get(d, "General Physician"),
        }
        for d in elevated_diseases
    ]
    if not specialists:
        specialists = [
            {
                "disease": "general",
                "risk_level": "Low",
                "specialist": "General Physician (routine annual wellness)",
            }
        ]

    return {
        "language": language,
        "summary": (
            f"Elevated screening signals noticed for: {', '.join(elevated_diseases)}."
            if elevated_diseases
            else "All screened markers currently fall in the Low risk band."
        ),
        "diet_advice": diet_advice,
        "activity_advice": activity_advice,
        "retest_schedule": retest_schedule,
        "warning_signs": warning_signs,
        "recommended_specialists": specialists,
        "disclaimer": "This is a screening aid, not a diagnosis.",
    }
