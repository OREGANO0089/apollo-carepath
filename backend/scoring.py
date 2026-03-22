import random

DIAGNOSIS_SCORES = {
    "Stroke recovery": (85, 95),
    "Oncology post-chemo": (85, 95),
    "Heart failure": (85, 95),
    "Post-op knee replacement": (70, 85),
    "Post-op hip": (70, 85),
    "Diabetic neuropathy": (70, 85),
    "COPD": (60, 75),
    "Hypertension": (60, 75),
    "Asthma": (35, 55),
    "Lumbar back pain": (35, 55),
}

def score_patient(patient):
    # 1. Clinical need score
    low, high = DIAGNOSIS_SCORES.get(patient["diagnosis"], (40, 60))
    clinical = random.randint(low, high)

    # 2. Affordability score
    ins = patient["insurance_type"]
    spend = float(patient["past_apollo_spend"])
    if ins == "Corporate":
        affordability = random.randint(80, 95)
    elif ins == "Government":
        affordability = random.randint(55, 70)
    elif ins == "Self-pay" and spend > 50000:
        affordability = random.randint(70, 85)
    elif ins == "Self-pay":
        affordability = random.randint(35, 55)
    else:
        affordability = random.randint(20, 40)

    # 3. Homecare fit score
    homecare_fit = 80 if patient["apollo_app_user"] else 20

    # 4. AI score — weighted average
    ai_score = round(clinical * 0.50 + affordability * 0.35 + homecare_fit * 0.15)

    # 5. Segment
    if ai_score >= 72:
        segment = "High"
        action = "Direct call — today"
    elif ai_score >= 52:
        segment = "Mid"
        action = "WhatsApp sequence"
    else:
        segment = "Low"
        action = "App nurture flow"

    return {
        "clinical_need_score": clinical,
        "affordability_score": affordability,
        "homecare_fit_score": homecare_fit,
        "ai_score": ai_score,
        "segment": segment,
        "recommended_action": action,
    }