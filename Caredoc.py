try:
    import pandas as pd
    _HAS_PANDAS = True
except ImportError:
    pd = None
    _HAS_PANDAS = False
import requests
import base64
import json
from datetime import datetime
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Set credentials
FOXT_CLIENT_ID = "foxit_iNcmbXXv-Ud4E6nV"
FOXT_CLIENT_SECRET = "W61ZBEAuLSxfgfiyw8MApBvCWA7dDIs5"
FOXT_HOST = "https://na1.fusion.foxit.com"
DEEPL_API_KEY = "eded4bef-649d-43ff-ba33-6d5f6d433b21:fx"
DEEPL_HOST = "https://api-free.deepl.com/v2"

# Step 1: Read patient data from CSV  
if _HAS_PANDAS:
    patients = pd.read_csv("patients.csv")
    # Try diabetes/prediabetes patient for comparison
    patient = patients[patients["Id"] == "bfb6537b-535a-4f31-9a56-073220f96a17"].iloc[0]  # Karyn217, 34F
else:
    # Fallback to built-in csv if pandas is not installed
    import csv
    patient = None
    with open("patients.csv", newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if row.get("Id") == "bfb6537b-535a-4f31-9a56-073220f96a17":
                patient = row
                break
    if patient is None:
        raise FileNotFoundError("Patient with specified Id not found in patients.csv")

# Calculate age
birthdate = datetime.strptime(patient["BIRTHDATE"], "%Y-%m-%d")
age = (datetime(2025, 10, 20) - birthdate).days // 365

# Step 2: Simulate RAG for recommendations
guidelines = {
    "male": {
        "18-39": {
            "precautions": [{"action": "Maintain healthy diet", "frequency": "Daily"}],
            "vaccinations": [{"name": "Flu shot", "due": "Annual"}],
            "screenings": [{"name": "Blood pressure check", "due": "Annual"}]
        },
        "40-64": {
            "precautions": [{"action": "Monitor cholesterol", "frequency": "Annual"}],
            "vaccinations": [{"name": "Flu shot", "due": "Annual"}, {"name": "Tdap", "due": "Every 10 years"}],
            "screenings": [{"name": "Colorectal screening", "due": "Every 10 years"}]
        }
    },
    "female": {
        "18-39": {
            "precautions": [{"action": "Maintain healthy diet", "frequency": "Daily"}],
            "vaccinations": [{"name": "Flu shot", "due": "Annual"}, {"name": "HPV vaccine", "due": "Before age 26"}],
            "screenings": [{"name": "Cervical screening", "due": "Every 3 years"}]
        }
    }
}

# Select recommendations based on age and gender
gender_raw = patient["GENDER"].lower()
# Map M/F to male/female for guidelines lookup
gender = "male" if gender_raw == "m" else "female" if gender_raw == "f" else gender_raw
age_group = "18-39" if 18 <= age <= 39 else "40-64"
recommendations = guidelines.get(gender, {}).get(age_group, {})

# Infer conditions from patient data and healthcare expenses  
conditions = ["None"]
# Simulate conditions for this patient based on real data
if patient["Id"] == "10339b10-3cd1-4ac3-ac13-ec26728cb592":  # Jayson808 - Bronchitis patient
    conditions = ["Bronquitis aguda", "Sinusitis viral"]
    recommendations.setdefault("precautions", []).extend([
        {"action": "Stay hydrated", "frequency": "Daily"},
        {"action": "Rest and avoid strenuous activity", "frequency": "Until recovered"}
    ])
    # No additional screenings needed for acute conditions
elif patient["Id"] == "bfb6537b-535a-4f31-9a56-073220f96a17":
    conditions = ["Prediabetes", "Anemia", "Sinusitis crónica"]
    recommendations.setdefault("precautions", []).extend([
        {"action": "Monitor blood sugar", "frequency": "Daily"},
        {"action": "Maintain iron-rich diet", "frequency": "Daily"}, 
        {"action": "Stay hydrated", "frequency": "Daily"}
    ])
    recommendations.setdefault("screenings", []).extend([
        {"name": "HbA1c test", "due": "Every 6 months"},
        {"name": "Complete blood count", "due": "Annual"}
    ])
elif patient["HEALTHCARE_EXPENSES"] > 500000:
    conditions = ["Diabetes", "Hypertension"] 
    recommendations.setdefault("precautions", []).extend([
        {"action": "Monitor blood sugar", "frequency": "Daily"},
        {"action": "Limit sodium intake", "frequency": "Ongoing"}
    ])

# Ask user for language preference
print("🌍 Language Selection:")
print("1. English")
print("2. Spanish (Español)")
language_choice = input("Please select language (1 or 2): ").strip()

use_spanish = language_choice == "2"
language_name = "Spanish" if use_spanish else "English"
print(f"✅ Selected: {language_name}")

# Build English JSON
ehr_data = {
    "patient_name": f"{patient['FIRST']} {patient['LAST']}",
    "age": age,
    "gender": "Male" if gender_raw == "m" else "Female",
    "conditions": conditions,
    "precautions": recommendations.get("precautions", []),
    "vaccinations": recommendations.get("vaccinations", []),
    "screenings": recommendations.get("screenings", [])
}

# Step 3: Translate to Spanish using DeepL
def translate_to_spanish(text):
    url = f"{DEEPL_HOST}/translate"
    params = {
        "auth_key": DEEPL_API_KEY,
        "text": text,
        "source_lang": "EN",
        "target_lang": "ES"
    }
    response = requests.post(url, data=params)
    if response.status_code == 200:
        return response.json()["translations"][0]["text"]
    else:
        print("DeepL Error:", response.json())
        return text

# Apply translation if Spanish is selected
if use_spanish:
    translated_data = ehr_data.copy()
    translated_data["gender"] = translate_to_spanish(ehr_data["gender"])
    translated_data["conditions"] = [translate_to_spanish(c) for c in ehr_data["conditions"]]
    translated_data["precautions"] = [
        {"action": translate_to_spanish(p["action"]), "frequency": translate_to_spanish(p["frequency"])}
        for p in ehr_data["precautions"]
    ]
    translated_data["vaccinations"] = [
        {"name": translate_to_spanish(v["name"]), "due": translate_to_spanish(v["due"])}
        for v in ehr_data["vaccinations"]
    ]
    translated_data["screenings"] = [
        {"name": translate_to_spanish(s["name"]), "due": translate_to_spanish(s["due"])}
        for s in ehr_data["screenings"]
    ]
else:
    # Use English data as-is
    translated_data = ehr_data.copy()

# Function to create dynamic template based on available data
def create_dynamic_template(data, is_spanish=False):
    """Create a Word template dynamically based on available data."""
    doc = Document()
    
    # Language-specific titles
    if is_spanish:
        title = doc.add_heading('PLAN DE ATENCIÓN AL PACIENTE', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        title = doc.add_heading('PATIENT CARE PLAN', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()
    
    # Language-specific section headers and labels
    if is_spanish:
        # Patient Information
        doc.add_heading('Información del Paciente', level=2)
        doc.add_paragraph('Nombre: {{patient_name}}')
        doc.add_paragraph('Edad: {{age}} años')
        doc.add_paragraph('Género: {{gender}}')
        doc.add_paragraph()
        
        # Medical Conditions
        if data.get("conditions_text") and data["conditions_text"].strip():
            doc.add_heading('Condiciones Médicas', level=2)
            doc.add_paragraph('{{conditions_text}}')
            doc.add_paragraph()
        
        # Precautions
        if any(key.startswith('precaution_') and data.get(key) for key in data.keys()):
            doc.add_heading('Precauciones Recomendadas', level=2)
            if data.get('precaution_1_action'):
                doc.add_paragraph('• {{precaution_1_action}} - {{precaution_1_frequency}}')
            if data.get('precaution_2_action'):
                doc.add_paragraph('• {{precaution_2_action}} - {{precaution_2_frequency}}')
            doc.add_paragraph()
        
        # Vaccinations
        if any(key.startswith('vaccination_') and data.get(key) for key in data.keys()):
            doc.add_heading('Vacunaciones Requeridas', level=2)
            if data.get('vaccination_1_name'):
                doc.add_paragraph('• {{vaccination_1_name}} - Vencimiento: {{vaccination_1_due}}')
            if data.get('vaccination_2_name'):
                doc.add_paragraph('• {{vaccination_2_name}} - Vencimiento: {{vaccination_2_due}}')
            doc.add_paragraph()
        
        # Screenings
        if any(key.startswith('screening_') and data.get(key) for key in data.keys()):
            doc.add_heading('Exámenes de Salud', level=2)
            if data.get('screening_1_name'):
                doc.add_paragraph('• {{screening_1_name}} - Vencimiento: {{screening_1_due}}')
            if data.get('screening_2_name'):
                doc.add_paragraph('• {{screening_2_name}} - Vencimiento: {{screening_2_due}}')
            doc.add_paragraph()
    else:
        # English version
        doc.add_heading('Patient Information', level=2)
        doc.add_paragraph('Patient Name: {{patient_name}}')
        doc.add_paragraph('Age: {{age}} years')
        doc.add_paragraph('Gender: {{gender}}')
        doc.add_paragraph()
        
        # Medical Conditions
        if data.get("conditions_text") and data["conditions_text"].strip():
            doc.add_heading('Medical Conditions', level=2)
            doc.add_paragraph('{{conditions_text}}')
            doc.add_paragraph()
        
        # Precautions
        if any(key.startswith('precaution_') and data.get(key) for key in data.keys()):
            doc.add_heading('Recommended Precautions', level=2)
            if data.get('precaution_1_action'):
                doc.add_paragraph('• {{precaution_1_action}} - {{precaution_1_frequency}}')
            if data.get('precaution_2_action'):
                doc.add_paragraph('• {{precaution_2_action}} - {{precaution_2_frequency}}')
            doc.add_paragraph()
        
        # Vaccinations
        if any(key.startswith('vaccination_') and data.get(key) for key in data.keys()):
            doc.add_heading('Required Vaccinations', level=2)
            if data.get('vaccination_1_name'):
                doc.add_paragraph('• {{vaccination_1_name}} - Due: {{vaccination_1_due}}')
            if data.get('vaccination_2_name'):
                doc.add_paragraph('• {{vaccination_2_name}} - Due: {{vaccination_2_due}}')
            doc.add_paragraph()
        
        # Screenings
        if any(key.startswith('screening_') and data.get(key) for key in data.keys()):
            doc.add_heading('Health Screenings', level=2)
            if data.get('screening_1_name'):
                doc.add_paragraph('• {{screening_1_name}} - Due: {{screening_1_due}}')
            if data.get('screening_2_name'):
                doc.add_paragraph('• {{screening_2_name}} - Due: {{screening_2_due}}')
            doc.add_paragraph()
    
    # Footer
    footer = doc.add_paragraph()
    footer.add_run('Generated on: October 20, 2025').italic = True
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    
    return doc

# Step 4: Handle template file and PDF generation
try:
    # First, create the flattened data to determine what template to generate
    # (We need to move the flattened_data creation up here)
    
    # Clean and flatten data structure - only include fields with actual data
    def clean_field_value(value, fallback=""):
        """Return empty string for N/A values to hide them in template"""
        if value == "N/A" or value == "None" or not value:
            return fallback
        return value
    
    # Create base data (always present)
    flattened_data = {
        "patient_name": translated_data["patient_name"],
        "age": str(translated_data["age"]),
        "gender": translated_data["gender"],
    }
    
    # Conditionally add conditions
    conditions_list = [c for c in translated_data["conditions"] if c not in ["None", "Ninguno", "N/A"]]
    if conditions_list:
        flattened_data["conditions_text"] = ", ".join(conditions_list)
    else:
        flattened_data["conditions_text"] = ""
    
    # Conditionally add precautions (only if they exist)
    precautions = translated_data.get("precautions", [])
    if precautions and len(precautions) > 0:
        flattened_data["precaution_1_action"] = precautions[0]["action"]
        flattened_data["precaution_1_frequency"] = precautions[0]["frequency"]
        if len(precautions) > 1:
            flattened_data["precaution_2_action"] = precautions[1]["action"]
            flattened_data["precaution_2_frequency"] = precautions[1]["frequency"]
    
    # Conditionally add vaccinations (only if they exist)
    vaccinations = translated_data.get("vaccinations", [])
    if vaccinations and len(vaccinations) > 0:
        flattened_data["vaccination_1_name"] = vaccinations[0]["name"]
        flattened_data["vaccination_1_due"] = vaccinations[0]["due"]
        if len(vaccinations) > 1:
            flattened_data["vaccination_2_name"] = vaccinations[1]["name"]
            flattened_data["vaccination_2_due"] = vaccinations[1]["due"]
    
    # Conditionally add screenings (only if they exist)
    screenings = translated_data.get("screenings", [])
    if screenings and len(screenings) > 0:
        flattened_data["screening_1_name"] = screenings[0]["name"]
        flattened_data["screening_1_due"] = screenings[0]["due"]
        if len(screenings) > 1:
            flattened_data["screening_2_name"] = screenings[1]["name"]
            flattened_data["screening_2_due"] = screenings[1]["due"]
    
    # Create dynamic template based on available data
    dynamic_doc = create_dynamic_template(flattened_data, use_spanish)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    patient_name_clean = flattened_data["patient_name"].replace(" ", "_").replace(".", "")
    language_code = "es" if use_spanish else "en"
    template_filename = f"template_{patient_name_clean}_{flattened_data['age']}_{language_code}_{timestamp}.docx"
    dynamic_doc.save(template_filename)
    
    # Read the dynamically created template
    with open(template_filename, "rb") as file:
        template_bytes = file.read()
        base64_template = base64.b64encode(template_bytes).decode("utf-8")
    
    print(f"📄 Using dynamically generated template: {template_filename}")
    
    # Check if Foxit credentials are configured
    if FOXT_CLIENT_ID == "your_foxit_client_id_here":
        print("Foxit API credentials not configured. Generating JSON output instead.")
        raise FileNotFoundError("Template processing skipped - no API credentials")
    
    # Step 5: Foxit API request
    headers = {
        "client_id": FOXT_CLIENT_ID,
        "client_secret": FOXT_CLIENT_SECRET,
        "Content-Type": "application/json"
    }

    body = {
        "outputFormat": "pdf",
        "documentValues": flattened_data,
        "base64FileString": base64_template
    }
    
    print("📊 Sending flattened data to Foxit:")
    import json
    print(json.dumps(flattened_data, indent=2, ensure_ascii=False))
    
    # Debug: Check if data has actual values
    print("\n🔍 Data validation:")
    for key, value in flattened_data.items():
        if value and value != "":
            print(f"  ✅ {key}: {str(value)[:50]}")
        else:
            print(f"  ❌ {key}: EMPTY")

    response = requests.post(f"{FOXT_HOST}/document-generation/api/GenerateDocumentBase64", json=body, headers=headers)
    
    print(f"🌐 API Response Status: {response.status_code}")
    if response.status_code != 200:
        print(f"❌ API Error: {response.text}")
    
    result = response.json()
    print(f"📨 API Response Keys: {list(result.keys())}")
    
    # Print any error messages from Foxit
    if "error" in result:
        print(f"❌ Foxit Error: {result['error']}")
    if "message" in result and "error" not in result:
        print(f"ℹ️ Foxit Message: {result['message']}")

    # Step 6: Save the output care plan with unique filename
    if "base64FileString" in result:
        # Create unique filename with timestamp, patient info, and language
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        patient_name_clean = flattened_data["patient_name"].replace(" ", "_").replace(".", "")
        language_code = "es" if use_spanish else "en"
        unique_pdf_filename = f"care_plan_{patient_name_clean}_{flattened_data['age']}_{language_code}_{timestamp}.pdf"
        
        pdf_bytes = base64.b64decode(result["base64FileString"])
        with open(unique_pdf_filename, "wb") as pdf_file:
            pdf_file.write(pdf_bytes)
        print(f"{language_name} care plan generated! Check {unique_pdf_filename}")
    else:
        print("Foxit Error:", result)

except FileNotFoundError as e:
    # Silently fall back to JSON output when template/API not available
    # Create unique filename with timestamp and patient info
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    patient_name_clean = translated_data["patient_name"].replace(" ", "_").replace(".", "")
    unique_filename = f"care_plan_{patient_name_clean}_{translated_data['age']}_{timestamp}"
    
    # Save the translated data as JSON for review
    with open(f"{unique_filename}.json", "w", encoding="utf-8") as json_file:
        json.dump(translated_data, json_file, indent=2, ensure_ascii=False)
    
    print(f"Spanish care plan generated! Check {unique_filename}.json")
    print("\nGenerated care plan data:")
    print(json.dumps(translated_data, indent=2, ensure_ascii=False))