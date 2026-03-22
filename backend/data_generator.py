import pandas as pd
import random
from faker import Faker

fake = Faker("en_IN")
random.seed(42)

DIAGNOSES = [
    "Post-op knee replacement",
    "Stroke recovery",
    "Diabetic neuropathy",
    "COPD",
    "Oncology post-chemo",
    "Hypertension",
    "Post-op hip",
    "Asthma",
    "Lumbar back pain",
    "Heart failure",
]

INSURANCE_TYPES = ["Corporate", "Government", "Self-pay", "None"]
INSURANCE_WEIGHTS = [0.35, 0.25, 0.25, 0.15]

AREAS = [
    "Anna Nagar", "Adyar", "T Nagar", "Velachery",
    "Nungambakkam", "Mylapore", "Porur", "Sholinganallur",
]

AREA_PINCODES = {
    "Anna Nagar": ["600040", "600101", "600102"],
    "Adyar": ["600020", "600113"],
    "T Nagar": ["600017", "600018"],
    "Velachery": ["600042", "600042"],
    "Nungambakkam": ["600034", "600006"],
    "Mylapore": ["600004", "600085"],
    "Porur": ["600116", "600125"],
    "Sholinganallur": ["600119", "600115"],
}

records = []
for i in range(1, 2001):
    area = random.choice(AREAS)
    pincode = random.choice(AREA_PINCODES[area])
    insurance = random.choices(INSURANCE_TYPES, weights=INSURANCE_WEIGHTS)[0]
    consent = random.random() < 0.90

    records.append({
        "patient_id": f"PH-{i:03d}",
        "name": fake.name(),
        "age": random.randint(30, 85),
        "gender": random.choice(["Male", "Female"]),
        "diagnosis": random.choice(DIAGNOSES),
        "insurance_type": insurance,
        "pincode": pincode,
        "area": area,
        "apollo_app_user": random.random() < 0.55,
        "past_apollo_spend": round(random.uniform(0, 150000), 2),
        "consent_given": consent,
    })

df = pd.DataFrame(records)
df.to_csv("patients.csv", index=False)
print(f"Generated {len(df)} patient records -> patients.csv")
print(df.head())