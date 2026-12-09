"""Medicine, treatment and health."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="medicine",
    label="Medicine and health",
    description="Medication, procedures, necessity and animal-derived medical ingredients.",
    keywords=("medicine", "medication", "medical", "doctor", "hospital", "treatment", "vaccine", "vaccination", "surgery", "prescription", "pharmacy", "pill", "drug", "antibiotic", "blood transfusion", "organ donation", "organ transplant", "dental", "dentist", "mental health", "therapy", "cosmetic surgery", "clinical trial", "health", "patient", "nurse", "medical research", "contraception", "fertility", "ivf", "anaesthesia", "anesthesia", "abortion", "termination of pregnancy"),
    topics=(
        TopicSeed("medication", "Medication", ("medicine", "medication", "prescription", "pharmacy", "pill", "tablet", "capsule", "syrup")),
        TopicSeed("vaccines", "Vaccination", ("vaccine", "vaccination", "immunisation", "immunization", "booster")),
        TopicSeed("surgery", "Surgery and procedures", ("surgery", "operation", "transplant", "procedure", "anaesthesia", "anesthesia")),
        TopicSeed("animal_ingredients", "Animal-derived ingredients in medicine", ("gelatin capsule", "porcine", "animal-derived", "bovine", "collagen", "heparin")),
        TopicSeed("emergency", "Medical emergency", ("emergency", "life-threatening", "critical condition", "accident", "overdose")),
        TopicSeed("blood_organ", "Blood and organ donation", ("blood transfusion", "blood donation", "organ donation", "organ transplant", "bone marrow")),
        TopicSeed("reproductive", "Reproductive medicine", ("ivf", "fertility", "contraception", "pregnancy", "surrogacy", "abortion", "termination of pregnancy")),
        TopicSeed("mental_health", "Mental health", ("mental health", "depression", "anxiety", "therapy", "counselling", "counseling", "psychiatrist")),
        TopicSeed("cosmetic", "Cosmetic procedures", ("cosmetic surgery", "botox", "filler", "liposuction", "hair transplant")),
        TopicSeed("research", "Medical research", ("clinical trial", "medical research", "placebo", "drug trial")),
    ),
    ambiguity=("medical_necessity",),
    rules="medicine.yaml",
)
