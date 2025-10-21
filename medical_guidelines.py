# Medical Guidelines Configuration
# This file contains age-appropriate medical guidelines for pediatric and adult patients

PEDIATRIC_GUIDELINES = {
    "0-1": {
        "precautions": [{"action": "Monitor feeding and sleep patterns", "frequency": "Daily"}],
        "vaccinations": [{"name": "Hep B", "due": "Birth"}],
        "screenings": [{"name": "Newborn hearing screen", "due": "Birth"}],
        "development": [{"milestone": "Smiles responsively", "age": "2 months"}],
        "activities": [{"activity": "Tummy time", "frequency": "Daily"}]
    },
    "1-5": {
        "precautions": [{"action": "Childproof home", "frequency": "Ongoing"}],
        "vaccinations": [{"name": "DTaP", "due": "2,4,6 months"}],
        "screenings": [{"name": "Lead screening", "due": "12 months"}],
        "development": [{"milestone": "Walks alone", "age": "12 months"}],
        "activities": [{"activity": "Reading books", "frequency": "Daily"}]
    },
    "6-12": {
        "precautions": [{"action": "Ensure safe play areas", "frequency": "Ongoing"}],
        "vaccinations": [{"name": "MMR", "due": "12-15 months"}],
        "screenings": [{"name": "Vision screening", "due": "Annual"}],
        "development": [{"milestone": "Speaks in sentences", "age": "3 years"}],
        "activities": [{"activity": "Active play", "frequency": "Daily"}]
    },
    "13-17": {
        "precautions": [{"action": "Monitor mental health", "frequency": "Ongoing"}],
        "vaccinations": [{"name": "HPV vaccine", "due": "11-12 years"}],
        "screenings": [{"name": "Scoliosis check", "due": "Annual"}],
        "development": [{"milestone": "Develops independence", "age": "13-17 years"}],
        "activities": [{"activity": "Extracurricular activities", "frequency": "Weekly"}]
    }
}

ADULT_GUIDELINES = {
    "18-39": {
        "precautions": [{"action": "Maintain healthy diet", "frequency": "Daily"}],
        "vaccinations": [{"name": "Flu shot", "due": "Annual"}],
        "screenings": [{"name": "Blood pressure check", "due": "Annual"}],
        "lifestyle": [{"tip": "Exercise 150 minutes/week", "frequency": "Weekly"}]
    },
    "40-64": {
        "precautions": [{"action": "Monitor cholesterol", "frequency": "Annual"}],
        "vaccinations": [{"name": "Flu shot", "due": "Annual"}, {"name": "Tdap", "due": "Every 10 years"}],
        "screenings": [{"name": "Colorectal screening", "due": "Every 10 years"}, {"name": "Mammography (women)", "due": "Every 2 years"}],
        "lifestyle": [{"tip": "Quit smoking if applicable", "frequency": "Ongoing"}]
    },
    "65+": {
        "precautions": [{"action": "Fall prevention", "frequency": "Ongoing"}],
        "vaccinations": [{"name": "Pneumococcal vaccine", "due": "Once"}],
        "screenings": [{"name": "Bone density scan", "due": "Every 2 years"}],
        "lifestyle": [{"tip": "Stay socially active", "frequency": "Daily"}]
    }
}

GENERAL_GUIDELINES = {
    "precautions": [{"action": "Balanced diet and exercise", "frequency": "Daily"}],
    "vaccinations": [{"name": "Flu shot", "due": "Annual"}],
    "screenings": [{"name": "Annual physical", "due": "Yearly"}]
}