from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import random
import os
from scoring import score_patient
from groq import Groq
from pydantic import BaseModel

app = FastAPI(title="Apollo CarePath AI")

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
groq_client = Groq(api_key=GROQ_API_KEY)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def load_patients():
    df = pd.read_csv("patients.csv")
    df = df[df["consent_given"] == True]
    df = df.fillna("")
    patients = df.to_dict(orient="records")
    for p in patients:
        p["apollo_app_user"] = str(p["apollo_app_user"]).lower() == "true"
        p["past_apollo_spend"] = float(p["past_apollo_spend"]) if p["past_apollo_spend"] != "" else 0.0
        scores = score_patient(p)
        p.update(scores)
    return patients

@app.get("/api/overview")
def get_overview():
    patients = load_patients()
    total = len(patients)
    high = [p for p in patients if p["segment"] == "High"]
    mid  = [p for p in patients if p["segment"] == "Mid"]
    low  = [p for p in patients if p["segment"] == "Low"]
    pipeline = round(len(high) * 0.35 * 18000 + len(mid) * 0.15 * 18000)
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    trend = []
    for day in days:
        trend.append({
            "day": day,
            "high": random.randint(25, 45),
            "mid":  random.randint(35, 55),
            "low":  random.randint(40, 70),
        })
    return {
        "total_patients": total,
        "high_count": len(high),
        "mid_count": len(mid),
        "low_count": len(low),
        "pipeline_value": pipeline,
        "conversion_rate": 31,
        "trend": trend,
    }

@app.get("/api/patients")
def get_patients(segment: str = "all"):
    patients = load_patients()
    if segment != "all":
        patients = [p for p in patients if p["segment"] == segment]
    return patients[:100]

@app.get("/api/territory")
def get_territory():
    patients = load_patients()
    areas = {}
    for p in patients:
        a = p["area"]
        if a not in areas:
            areas[a] = {"area": a, "total": 0, "high": 0, "mid": 0, "low": 0}
        areas[a]["total"] += 1
        areas[a][p["segment"].lower()] += 1
    result = []
    for a, d in areas.items():
        hp = d["high"]
        priority = "High" if hp >= 25 else "Medium" if hp >= 15 else "Low"
        nurses = 3 if hp >= 25 else 2 if hp >= 15 else 1
        result.append({**d, "deployment_priority": priority, "nurses_to_deploy": nurses})
    result.sort(key=lambda x: x["high"], reverse=True)
    return result

@app.get("/api/roi")
def get_roi(
    patients: int = 847,
    high_conv: float = 35,
    mid_conv: float = 15,
    pkg_value: float = 18000
):
    high_rev = round(patients * 0.25 * (high_conv/100) * pkg_value)
    mid_rev  = round(patients * 0.34 * (mid_conv/100)  * pkg_value)
    low_rev  = round(patients * 0.41 * 0.03             * pkg_value)
    total    = high_rev + mid_rev + low_rev
    return {
        "monthly":   total,
        "quarterly": total * 3,
        "annual":    total * 12,
        "from_high": high_rev,
        "from_mid":  mid_rev,
        "from_low":  low_rev,
    }

class ScriptRequest(BaseModel):
    patient_id: str
    name: str
    age: int
    gender: str
    diagnosis: str
    insurance_type: str
    area: str
    segment: str
    clinical_need_score: int
    affordability_score: int
    ai_score: int
    past_apollo_spend: float
    apollo_app_user: bool
    recommended_action: str

@app.post("/api/generate-script")
def generate_script(patient: ScriptRequest):
    pkg_suggestion = (
        "premium homecare package (₹25,000–₹35,000/month)"
        if patient.affordability_score >= 75
        else "standard homecare package (₹12,000–₹20,000/month)"
        if patient.affordability_score >= 50
        else "starter homecare package (₹6,000–₹10,000/month)"
    )
    insurance_note = (
        "Their corporate insurance likely covers a significant portion of the cost."
        if patient.insurance_type == "Corporate"
        else "They are on government insurance — highlight cost-effective options."
        if patient.insurance_type == "Government"
        else "They are self-pay — lead with value and outcomes, not price."
    )
    prompt = f"""You are an expert sales coach for Apollo Homecare, a premium home healthcare service in Chennai, India.

Generate a warm, empathetic, professional sales call script for the following patient lead:

Patient details:
- Name: {patient.name}, Age: {patient.age}, Gender: {patient.gender}
- Diagnosis: {patient.diagnosis}
- Area: {patient.area}, Chennai
- Insurance: {patient.insurance_type}
- AI Priority Score: {patient.ai_score}/100 ({patient.segment} priority)
- Package to suggest: {pkg_suggestion}
- Insurance note for rep: {insurance_note}

Write a 3-part call script:

PART 1 — OPENING (2-3 sentences)
A warm, empathetic opening that acknowledges their recent treatment at Apollo Hospitals. Do NOT be pushy. Sound like a caring follow-up call, not a sales call.

PART 2 — VALUE PROPOSITION (3-4 sentences)
Explain specifically how Apollo Homecare can help with their exact diagnosis ({patient.diagnosis}). Be specific about what services apply. Mention they stay in the comfort of their home.

PART 3 — CLOSING ASK (2-3 sentences)
Gently suggest the {pkg_suggestion}. Offer a free assessment visit first. End with a clear next step.

Keep the tone warm, human, and confident. Write in English. Address the patient by first name only."""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=600,
    )
    script = response.choices[0].message.content
    return {"script": script, "patient_id": patient.patient_id}