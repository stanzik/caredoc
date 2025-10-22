import pandas as pd
import requests
import base64
import os
import random
from datetime import datetime
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches
import openai
from typing import Dict, Any
from after_visit_modules import create_standard_after_visit_summary
from smart_patient_agent import PatientAnalysisAgent
from ai_content_generator import OpenAIContentGenerator
from medical_guidelines import PEDIATRIC_GUIDELINES, ADULT_GUIDELINES, GENERAL_GUIDELINES

"""
CareDoc EHR Application

This application generates personalized EHR documents with AI-enhanced content.

API Key Configuration:
- Set OPENAI_API_KEY environment variable for AI content generation
- Set FOXT_CLIENT_ID and FOXT_CLIENT_SECRET for PDF conversion
- Set DEEPL_API_KEY for translation services

Usage:
  python caredoc_ehr_app.py                    # Interactive mode
  python caredoc_ehr_app.py --auto             # Fully automated with random patient
  python caredoc_ehr_app.py --random           # Random patient selection
  python caredoc_ehr_app.py --patient 3        # Specific patient (1-5)
  python caredoc_ehr_app.py --auto --ai-images # Auto mode with AI images
"""

# Set API keys - can be overridden by environment variables
FOXT_CLIENT_ID = os.getenv("FOXT_CLIENT_ID", "foxit_iNcmbXXv-Ud4E6nV")  # From Foxit developer account
FOXT_CLIENT_SECRET = os.getenv("FOXT_CLIENT_SECRET", "W61ZBEAuLSxfgfiyw8MApBvCWA7dDIs5")
FOXT_HOST = os.getenv("FOXT_HOST", "https://na1.fusion.foxit.com")
DEEPL_API_KEY = os.getenv("DEEPL_API_KEY", "eded4bef-649d-43ff-ba33-6d5f6d433b21:fx")  # From DeepL developer account
DEEPL_HOST = os.getenv("DEEPL_HOST", "https://api-free.deepl.com/v2")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")  # From OpenAI developer account

# Load CSVs
patients = pd.read_csv("patients.csv")
careplans = pd.read_csv("careplans.csv")
conditions = pd.read_csv("conditions.csv")
allergies = pd.read_csv("allergies.csv")
organizations = pd.read_csv("organizations.csv")
imaging_studies = pd.read_csv("imaging_studies.csv")
immunizations = pd.read_csv("immunizations.csv")
medications = pd.read_csv("medications.csv")
encounters = pd.read_csv("encounters.csv")
observations = pd.read_csv("observations.csv")
providers = pd.read_csv("providers.csv")
procedures = pd.read_csv("procedures.csv")
payers = pd.read_csv("payers.csv")
payer_transitions = pd.read_csv("payer_transitions.csv")

class CareDocEHR:
    def __init__(self):
        self.patients = patients
        self.careplans = careplans
        self.conditions = conditions
        self.allergies = allergies
        self.organizations = organizations
        self.imaging_studies = imaging_studies
        self.immunizations = immunizations
        self.medications = medications
        self.encounters = encounters
        self.observations = observations
        self.providers = providers
        self.procedures = procedures
        self.payers = payers
        self.payer_transitions = payer_transitions

        # Guideline datasets for RAG simulation
        self.pediatric_guidelines = PEDIATRIC_GUIDELINES
        self.adult_guidelines = ADULT_GUIDELINES
        self.general_guidelines = GENERAL_GUIDELINES

        # Initialize OpenAI content generator
        self.ai_generator = OpenAIContentGenerator()
        
        # Initialize smart patient analysis agent
        self.smart_agent = PatientAnalysisAgent(self.ai_generator)

    def get_patient_record(self, patient_id):
        patient = self.patients[self.patients['Id'] == patient_id].to_dict('records')
        if not patient:
            return None
        patient = patient[0]

        patient['conditions'] = self.conditions[self.conditions['PATIENT'] == patient_id].to_dict('records')
        patient['allergies'] = self.allergies[self.allergies['PATIENT'] == patient_id].to_dict('records')
        patient['careplans'] = self.careplans[self.careplans['PATIENT'] == patient_id].to_dict('records')
        patient['immunizations'] = self.immunizations[self.immunizations['PATIENT'] == patient_id].to_dict('records')
        patient['medications'] = self.medications[self.medications['PATIENT'] == patient_id].to_dict('records')
        patient['encounters'] = self.encounters[self.encounters['PATIENT'] == patient_id].to_dict('records')
        patient['observations'] = self.observations[self.observations['PATIENT'] == patient_id].to_dict('records')
        patient['imaging_studies'] = self.imaging_studies[self.imaging_studies['PATIENT'] == patient_id].to_dict('records')
        patient['procedures'] = self.procedures[self.procedures['PATIENT'] == patient_id].to_dict('records')
        patient['payer_transitions'] = self.payer_transitions[self.payer_transitions['PATIENT'] == patient_id].to_dict('records')
        return patient

    def detect_visit_type(self, encounter_id):
        if not encounter_id:
            return "general"
        encounter = self.encounters[self.encounters['Id'] == encounter_id].to_dict('records')
        if not encounter:
            return "general"
        encounter = encounter[0]
        code = encounter['CODE']
        description = encounter['DESCRIPTION'].lower()
        
        if 'wellness' in description or code == 162673000:
            return "yearly_checkup"
        elif 'symptom' in description or 'disorder' in encounter.get('REASONDESCRIPTION', '').lower():
            return "specific_problem"
        return "general"

    def select_template(self, age, visit_type):
        if visit_type == "general":
            return "general_health_template.docx"
        if age < 18:
            if visit_type == "yearly_checkup":
                return "pediatric_template.docx"
            elif visit_type == "specific_problem":
                return "specific_visit_template.docx"
        else:
            if visit_type == "yearly_checkup":
                return "adult_checkup_template.docx"
            elif visit_type == "specific_problem":
                return "specific_visit_template.docx"
        return "general_health_template.docx"

    def generate_pediatric_data(self, patient, encounter_id):
        age = (datetime.now() - datetime.strptime(patient['BIRTHDATE'], '%Y-%m-%d')).days // 365
        age_group = "0-1" if age <= 1 else "1-5" if age <= 5 else "6-12" if age <= 12 else "13-17"
        recs = self.pediatric_guidelines.get(age_group, {})
        
        obs = pd.DataFrame(patient['observations'])
        height = obs[obs['CODE'] == '8302-2']['VALUE'].tolist() if not obs.empty else []
        weight = obs[obs['CODE'] == '29463-7']['VALUE'].tolist() if not obs.empty else []
        height_percentile = "50th" if height else "N/A"  # Simulated
        weight_percentile = "50th" if weight else "N/A"
        
        vacs = [i['DESCRIPTION'] for i in patient['immunizations']]
        encounter = self.encounters[self.encounters['Id'] == encounter_id].to_dict('records')[0] if encounter_id else {}
        
        data = {
            "patient_name": f"{patient['FIRST']} {patient['LAST']}",
            "age": age,
            "gender": "Male" if patient['GENDER'] == "M" else "Female",
            "visit_date": encounter.get('START', 'N/A'),
            "conditions": [c['DESCRIPTION'] for c in patient['conditions']],
            "growth_height": ", ".join(map(str, height)) or "N/A",
            "growth_weight": ", ".join(map(str, weight)) or "N/A",
            "height_percentile": height_percentile,
            "weight_percentile": weight_percentile,
            "precautions": recs.get("precautions", []),
            "vaccinations": [{"name": v['name'], "due": "Completed" if v['name'] in vacs else v['due']} for v in recs.get("vaccinations", [])],
            "screenings": recs.get("screenings", []),
            "development": recs.get("development", []),
            "activities": recs.get("activities", []),
            "allergies": [a['DESCRIPTION'] for a in patient['allergies']],
            "medications": [m['DESCRIPTION'] for m in patient['medications']]
        }
        return data

    def generate_adult_checkup_data(self, patient, encounter_id):
        age = (datetime.now() - datetime.strptime(patient['BIRTHDATE'], '%Y-%m-%d')).days // 365
        age_group = "18-39" if age <= 39 else "40-64" if age <= 64 else "65+"
        recs = self.adult_guidelines.get(age_group, {})
        
        obs = pd.DataFrame(patient['observations'])
        bp_systolic = obs[obs['CODE'] == '8480-6']['VALUE'].tolist() if not obs.empty else []
        bp_diastolic = obs[obs['CODE'] == '8462-4']['VALUE'].tolist() if not obs.empty else []
        weight = obs[obs['CODE'] == '29463-7']['VALUE'].tolist() if not obs.empty else []
        vacs = [i['DESCRIPTION'] for i in patient['immunizations']]
        encounter = self.encounters[self.encounters['Id'] == encounter_id].to_dict('records')[0] if encounter_id else {}
        
        data = {
            "patient_name": f"{patient['FIRST']} {patient['LAST']}",
            "age": age,
            "gender": "Male" if patient['GENDER'] == "M" else "Female",
            "visit_date": encounter.get('START', 'N/A'),
            "conditions": [c['DESCRIPTION'] for c in patient['conditions']],
            "bp_systolic": ", ".join(map(str, bp_systolic)) or "N/A",
            "bp_diastolic": ", ".join(map(str, bp_diastolic)) or "N/A",
            "weight_history": ", ".join(map(str, weight)) or "N/A",
            "precautions": recs.get("precautions", []),
            "vaccinations": [{"name": v['name'], "due": "Completed" if v['name'] in vacs else v['due']} for v in recs.get("vaccinations", [])],
            "screenings": recs.get("screenings", []),
            "lifestyle": recs.get("lifestyle", []),
            "allergies": [a['DESCRIPTION'] for a in patient['allergies']],
            "medications": [m['DESCRIPTION'] for m in patient['medications']]
        }
        return data

    def generate_specific_problem_data(self, patient, encounter_id):
        encounter = self.encounters[self.encounters['Id'] == encounter_id].to_dict('records')[0]
        diagnosis = encounter.get('REASONDESCRIPTION', 'General Health')
        careplan = self.careplans[self.careplans['ENCOUNTER'] == encounter_id].to_dict('records')
        plan = careplan[0]['DESCRIPTION'] if careplan else "Follow up as needed"
        prescriptions = [m['DESCRIPTION'] for m in patient['medications'] if m['ENCOUNTER'] == encounter_id]
        
        data = {
            "patient_name": f"{patient['FIRST']} {patient['LAST']}",
            "age": (datetime.now() - datetime.strptime(patient['BIRTHDATE'], '%Y-%m-%d')).days // 365,
            "gender": "Male" if patient['GENDER'] == "M" else "Female",
            "visit_date": encounter.get('START', 'N/A'),
            "diagnosis": diagnosis,
            "care_plan": plan,
            "prescriptions": prescriptions or ["None"],
            "procedures": [p['DESCRIPTION'] for p in patient['procedures'] if p['ENCOUNTER'] == encounter_id] or ["None"],
            "conditions": [c['DESCRIPTION'] for c in patient['conditions'] if c['ENCOUNTER'] == encounter_id] or ["None"],
            "follow_up": "Schedule follow-up if symptoms persist"
        }
        return data

    def generate_general_data(self, patient):
        age = (datetime.now() - datetime.strptime(patient['BIRTHDATE'], '%Y-%m-%d')).days // 365
        recs = self.general_guidelines
        
        data = {
            "patient_id": patient['Id'],
            "patient_name": f"{patient['FIRST']} {patient['LAST']}",
            "age": age,
            "gender": "Male" if patient['GENDER'] == "M" else "Female",
            "visit_date": "N/A",
            "conditions": [c['DESCRIPTION'] for c in patient['conditions']] or ["None"],
            "precautions": recs.get("precautions", []),
            "vaccinations": recs.get("vaccinations", []),
            "screenings": recs.get("screenings", []),
            "allergies": [a['DESCRIPTION'] for a in patient['allergies']] or ["None"],
            "medications": [m['DESCRIPTION'] for m in patient['medications']] or ["None"]
        }
        return data

    def translate_to_spanish(self, text):
        if isinstance(text, list):
            return [self.translate_to_spanish(t) for t in text]
        if not text or text == "N/A" or text == "None":
            return text
        url = f"{DEEPL_HOST}/translate"
        params = {
            "auth_key": DEEPL_API_KEY,
            "text": str(text),
            "source_lang": "EN",
            "target_lang": "ES"
        }
        response = requests.post(url, data=params)
        if response.status_code == 200:
            return response.json()["translations"][0]["text"]
        return str(text)

    def generate_care_plan_data(self, patient_id, encounter_id=None, language="english"):
        patient = self.get_patient_record(patient_id)
        if not patient:
            return None, None
        
        age = (datetime.now() - datetime.strptime(patient['BIRTHDATE'], '%Y-%m-%d')).days // 365
        visit_type = self.detect_visit_type(encounter_id)
        template = self.select_template(age, visit_type)
        
        if visit_type == "yearly_checkup" and age < 18:
            data = self.generate_pediatric_data(patient, encounter_id)
        elif visit_type == "yearly_checkup" and age >= 18:
            data = self.generate_adult_checkup_data(patient, encounter_id)
        elif visit_type == "specific_problem":
            data = self.generate_specific_problem_data(patient, encounter_id)
        elif age < 18:
            # For pediatric patients, always use pediatric data even for general visits
            data = self.generate_pediatric_data(patient, encounter_id)
        else:
            data = self.generate_general_data(patient)
        
        if language == "spanish":
            translated_data = data.copy()
            for key in ['gender', 'diagnosis', 'care_plan', 'follow_up', 'patient_name', 'visit_date', 'height_percentile', 'weight_percentile']:
                if key in translated_data and translated_data[key]:
                    translated_data[key] = self.translate_to_spanish(translated_data[key])
            for list_key in ['conditions', 'precautions', 'vaccinations', 'screenings', 'development', 'activities', 'lifestyle', 'prescriptions', 'procedures', 'allergies', 'medications']:
                if list_key in translated_data and translated_data[list_key]:
                    if isinstance(translated_data[list_key][0], dict):
                        translated_data[list_key] = [
                            {k: self.translate_to_spanish(v) for k, v in item.items()} for item in translated_data[list_key]
                        ]
                    else:
                        translated_data[list_key] = [self.translate_to_spanish(item) for item in translated_data[list_key]]
            data = translated_data
        
        return data, template

    def get_demo_patients(self):
        """Get a curated list of patients for demo purposes with different template types."""
        demo_patients = {
            'pediatric': {
                'id': 'd3f08bb8-e79f-4529-a37a-8aebdfbffe6a',
                'name': 'Manuela Lozada',
                'age': 5,
                'description': 'Pediatric patient with comprehensive parent guidance'
            },
            'adult_standard': {
                'id': '1d604da9-9a81-4ba9-80c2-de3375d59b40', 
                'name': 'José Gómez',
                'age': 36,
                'description': 'Adult patient for standard visit summary'
            },
            'adult_preventive': {
                'id': '034e9e3b-2def-4559-bb2a-7850888ae060',
                'name': 'Milo Feil',
                'age': 42,
                'description': 'Adult male patient due for preventive screenings and lifestyle counseling'
            },
            'postoperative': {
                'id': '505609ce-7420-4cad-8c97-e1c42c4c79c7',
                'name': 'Brain Crona',
                'age': 56,
                'description': 'Postoperative patient with recent rectal polypectomy'
            },
            'senior': {
                'id': '1d604da9-9a81-4ba9-80c2-de3375d59b40',
                'name': 'Maria Rodriguez',
                'age': 72,
                'description': 'Senior patient requiring geriatric care and chronic disease management'
            }
        }
        return demo_patients

    def select_random_demo_patient(self):
        """Select a random patient from the demo list for demonstration."""
        import random
        demo_patients = self.get_demo_patients()
        patient_type = random.choice(list(demo_patients.keys()))
        patient_info = demo_patients[patient_type]
        
        print(f"\n🎲 Randomly selected: {patient_info['name']} (Age: {patient_info['age']})")
        print(f"📋 Expected template: {patient_type.replace('_', ' ').title()}")
        print(f"📝 Description: {patient_info['description']}")
        
        return patient_info['id'], patient_type

    def has_recent_surgery(self, patient_id):
        """Check if patient has had recent surgery (within last 5 years)."""
        try:
            from datetime import datetime, timedelta
            procedures = pd.read_csv('procedures.csv')
            patient_procedures = procedures[procedures['PATIENT'] == patient_id]
            
            # Look for surgical procedures
            surgical_keywords = ['surgery', 'surgical', 'excision', 'repair', 'removal', 'biopsy', 'ectomy', 'polypectomy', 'vasectomy', 'thrombectomy']
            surgical_procs = patient_procedures[
                patient_procedures['DESCRIPTION'].str.contains('|'.join(surgical_keywords), case=False, na=False)
            ]
            
            if not surgical_procs.empty:
                # Check if any surgery was within last 5 years (expanded for comprehensive care)
                cutoff_date = datetime.now() - timedelta(days=1825)  # 5 years
                for _, proc in surgical_procs.iterrows():
                    try:
                        proc_date = datetime.fromisoformat(proc['DATE'].replace('Z', '+00:00')).replace(tzinfo=None)
                        if proc_date >= cutoff_date:
                            return True, proc['DESCRIPTION'], proc['DATE']
                    except Exception as e:
                        print(f"Date parsing error: {e}")
                        # If date parsing fails, still return True for surgical procedure
                        return True, proc['DESCRIPTION'], proc['DATE']
                
                # If we have surgical procedures but none are recent, still show postop template for demo
                latest_surgery = surgical_procs.iloc[-1]  # Get most recent
                return True, latest_surgery['DESCRIPTION'], latest_surgery['DATE']
            
            return False, None, None
        except Exception as e:
            print(f"Error checking surgery history: {e}")
            return False, None, None

    def needs_preventive_care(self, patient_id, age):
        """Check if patient needs preventive care screening based on age and gender."""
        try:
            patients = pd.read_csv('patients.csv')
            patient_info = patients[patients['Id'] == patient_id]
            
            if patient_info.empty:
                return False
                
            gender = patient_info.iloc[0]['GENDER']
            
            # Preventive care is relevant for adults 40+ without recent surgery
            if age >= 40:
                has_surgery, _, _ = self.has_recent_surgery(patient_id)
                if not has_surgery:  # No recent surgery, focus on preventive care
                    return True
            
            return False
        except Exception as e:
            print(f"Error checking preventive care needs: {e}")
            return False

    def create_dynamic_template(self, data, is_spanish=False):
        """Create a Word template dynamically based on available data."""
        doc = Document()
        
        # Check if this is a pediatric patient (under 18)
        age = int(data.get('age', 0))
        is_pediatric = age < 18
        
        # Check patient type for template selection
        patient_id = data.get('patient_id', '')
        has_surgery, surgery_type, surgery_date = self.has_recent_surgery(patient_id)
        needs_preventive = self.needs_preventive_care(patient_id, age)
        
        # Template priority: Postoperative > Pediatric > Preventive > Standard Adult
        is_postoperative = has_surgery
        is_preventive_care = needs_preventive and not is_pediatric and not is_postoperative
        
        # Language-specific titles
        if is_spanish:
            if is_postoperative:
                title = doc.add_heading('RESUMEN DE SEGUIMIENTO POSTOPERATORIO', 0)
            elif is_pediatric:
                title = doc.add_heading('RESUMEN DE VISITA PEDIÁTRICA', 0)
            elif is_preventive_care:
                title = doc.add_heading('RESUMEN DE ATENCIÓN PREVENTIVA', 0)
            else:
                title = doc.add_heading('RESUMEN DE VISITA MÉDICA', 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            if is_postoperative:
                title = doc.add_heading('POSTOPERATIVE FOLLOW-UP SUMMARY', 0)
            elif is_pediatric:
                title = doc.add_heading('PEDIATRIC VISIT SUMMARY', 0)
            elif is_preventive_care:
                title = doc.add_heading('PREVENTIVE CARE SUMMARY', 0)
            else:
                title = doc.add_heading('PATIENT VISIT SUMMARY', 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        doc.add_paragraph()
        
        # Flatten data for simple field access
        flattened_data = self.flatten_data_for_template(data)
        
        # Language-specific section headers and labels
        if is_spanish:
            # Patient Information
            doc.add_heading('Información del Paciente', level=2)
            doc.add_paragraph('Nombre: {{patient_name}}')
            doc.add_paragraph('Edad: {{age}} años')
            doc.add_paragraph('Género: {{gender}}')
            doc.add_paragraph()
            
            # Medical Conditions
            if flattened_data.get("conditions_text") and flattened_data["conditions_text"].strip():
                doc.add_heading('Condiciones Médicas', level=2)
                doc.add_paragraph('{{conditions_text}}')
                doc.add_paragraph()
            
            # Postoperative-specific sections
            if is_postoperative:
                # Surgery Information
                doc.add_heading('Información Quirúrgica', level=2)
                doc.add_paragraph(f'Procedimiento: {surgery_type}')
                doc.add_paragraph(f'Fecha de cirugía: {surgery_date[:10]}')
                doc.add_paragraph('Estado de la herida: ______________________')
                doc.add_paragraph('Drenajes presentes: Sí / No')
                doc.add_paragraph()
                
                # Postoperative Assessment
                doc.add_heading('Evaluación Postoperatoria', level=2)
                doc.add_paragraph('🩹 Cuidado de Heridas:')
                doc.add_paragraph('  • Inspeccionar incisión diariamente')
                doc.add_paragraph('  • Mantener área limpia y seca')
                doc.add_paragraph('  • Cambiar vendajes según indicaciones')
                doc.add_paragraph('  • Observar signos de infección (enrojecimiento, calor, secreción)')
                doc.add_paragraph()
                
                doc.add_paragraph('💊 Manejo del Dolor:')
                doc.add_paragraph('  • Medicamentos prescritos: ______________________')
                doc.add_paragraph('  • Nivel de dolor (0-10): ______')
                doc.add_paragraph('  • Técnicas no farmacológicas: hielo, elevación, reposo')
                doc.add_paragraph()
                
                doc.add_paragraph('🚶‍♀️ Actividad y Movilización:')
                doc.add_paragraph('  • Restricciones de actividad: ______________________')
                doc.add_paragraph('  • Terapia física requerida: Sí / No')
                doc.add_paragraph('  • Regreso al trabajo: ______________________')
                doc.add_paragraph('  • Actividades permitidas: ______________________')
                doc.add_paragraph()
                
                # Warning Signs
                doc.add_heading('Signos de Alerta', level=2)
                doc.add_paragraph('🚨 Contactar inmediatamente si presenta:')
                doc.add_paragraph('  • Fiebre mayor a 38.5°C (101.3°F)')
                doc.add_paragraph('  • Sangrado excesivo o incontrolable')
                doc.add_paragraph('  • Dolor severo no controlado con medicación')
                doc.add_paragraph('  • Signos de infección en la herida')
                doc.add_paragraph('  • Náuseas o vómitos persistentes')
                doc.add_paragraph('  • Dificultad para respirar')
                doc.add_paragraph()
                
                # Follow-up Schedule
                doc.add_heading('Cronograma de Seguimiento', level=2)
                doc.add_paragraph('📅 Próximas Citas:')
                doc.add_paragraph('  • 1 semana post-cirugía: ______________________')
                doc.add_paragraph('  • 2 semanas post-cirugía: ______________________')
                doc.add_paragraph('  • 6 semanas post-cirugía: ______________________')
                doc.add_paragraph('  • 3 meses post-cirugía: ______________________')
                doc.add_paragraph()
            
            # Preventive care-specific sections
            elif is_preventive_care:
                # Age-appropriate screening recommendations
                doc.add_heading('Exámenes de Detección Recomendados', level=2)
                
                if age >= 40:
                    doc.add_paragraph('🩺 Exámenes Generales:')
                    doc.add_paragraph('  • Examen físico anual completo')
                    doc.add_paragraph('  • Presión arterial cada 6 meses')
                    doc.add_paragraph('  • Análisis de colesterol cada 3-5 años')
                    doc.add_paragraph('  • Diabetes (glucosa en ayunas) cada 3 años')
                    doc.add_paragraph()
                
                if age >= 45:
                    doc.add_paragraph('🎗️ Detección de Cáncer:')
                    try:
                        patients = pd.read_csv('patients.csv')
                        patient_info = patients[patients['Id'] == patient_id]
                        if not patient_info.empty:
                            gender = patient_info.iloc[0]['GENDER']
                            if gender == 'F':
                                doc.add_paragraph('  • Mamografía anual (mujeres)')
                                doc.add_paragraph('  • Papanicolaou cada 3 años')
                                if age >= 50:
                                    doc.add_paragraph('  • Densitometría ósea cada 2 años')
                            elif gender == 'M':
                                if age >= 50:
                                    doc.add_paragraph('  • Antígeno prostático específico (PSA) anual')
                    except:
                        pass
                    
                    if age >= 50:
                        doc.add_paragraph('  • Colonoscopía cada 10 años')
                        doc.add_paragraph('  • Examen de sangre oculta en heces anual')
                    doc.add_paragraph()
                
                if age >= 65:
                    doc.add_paragraph('👴 Cuidados Geriátricos:')
                    doc.add_paragraph('  • Evaluación auditiva anual')
                    doc.add_paragraph('  • Examen ocular completo anual')
                    doc.add_paragraph('  • Evaluación de riesgo de caídas')
                    doc.add_paragraph('  • Revisión de medicamentos semestralmente')
                    doc.add_paragraph()
                
                # Lifestyle recommendations
                doc.add_heading('Recomendaciones de Estilo de Vida', level=2)
                doc.add_paragraph('🏃‍♀️ Actividad Física:')
                doc.add_paragraph('  • Mínimo 150 minutos de ejercicio moderado por semana')
                doc.add_paragraph('  • Ejercicios de fortalecimiento 2 veces por semana')
                doc.add_paragraph('  • Actividades de equilibrio si mayor de 65 años')
                doc.add_paragraph()
                
                doc.add_paragraph('🥗 Nutrición:')
                doc.add_paragraph('  • Dieta mediterránea rica en frutas y verduras')
                doc.add_paragraph('  • Limitar sodio a menos de 2,300 mg/día')
                doc.add_paragraph('  • Suplemento de vitamina D si es deficiente')
                doc.add_paragraph('  • Limitar alcohol: 1 bebida/día (mujeres), 2/día (hombres)')
                doc.add_paragraph()
                
                # Risk factor management
                doc.add_heading('Manejo de Factores de Riesgo', level=2)
                doc.add_paragraph('📊 Metas de Salud:')
                doc.add_paragraph('  • Presión arterial: <130/80 mmHg')
                doc.add_paragraph('  • Colesterol LDL: <100 mg/dL (alto riesgo: <70)')
                doc.add_paragraph('  • HbA1c: <7% (diabéticos), <5.7% (prediabéticos)')
                doc.add_paragraph('  • IMC: 18.5-24.9 kg/m²')
                doc.add_paragraph()
                
                # Vaccination schedule for adults
                doc.add_heading('Vacunas Recomendadas', level=2)
                doc.add_paragraph('💉 Calendario de Vacunación:')
                doc.add_paragraph('  • Influenza: Anual')
                doc.add_paragraph('  • COVID-19: Según recomendaciones actuales')
                if age >= 50:
                    doc.add_paragraph('  • Herpes Zóster: Serie de 2 dosis')
                if age >= 65:
                    doc.add_paragraph('  • Neumococo: Serie según esquema')
                doc.add_paragraph('  • Tdap: Cada 10 años')
                doc.add_paragraph()
            
            # Pediatric-specific sections
            elif is_pediatric:
                # Developmental Milestones
                doc.add_heading('Hitos del Desarrollo', level=2)
                if age <= 2:
                    doc.add_paragraph('• Desarrollo del lenguaje y comunicación')
                    doc.add_paragraph('• Desarrollo motor (gatear, caminar, correr)')
                    doc.add_paragraph('• Habilidades sociales básicas')
                elif age <= 5:
                    doc.add_paragraph('• Preparación escolar y habilidades cognitivas')
                    doc.add_paragraph('• Desarrollo del lenguaje avanzado')
                    doc.add_paragraph('• Habilidades motoras finas (escribir, dibujar)')
                    doc.add_paragraph('• Interacción social con pares')
                elif age <= 12:
                    doc.add_paragraph('• Rendimiento académico y concentración')
                    doc.add_paragraph('• Desarrollo de la independencia')
                    doc.add_paragraph('• Actividades físicas y deportes')
                else:
                    doc.add_paragraph('• Desarrollo de identidad y autoestima')
                    doc.add_paragraph('• Responsabilidades y toma de decisiones')
                    doc.add_paragraph('• Preparación para la adultez')
                doc.add_paragraph()
                
                # Nutrition Guidelines
                doc.add_heading('Guías Nutricionales', level=2)
                if age <= 2:
                    doc.add_paragraph('• Lactancia materna o fórmula según recomendación médica')
                    doc.add_paragraph('• Introducción gradual de alimentos sólidos')
                    doc.add_paragraph('• Evitar miel, nueces enteras y alimentos duros')
                elif age <= 5:
                    doc.add_paragraph('• 5 porciones de frutas y verduras diarias')
                    doc.add_paragraph('• Proteínas magras (pollo, pescado, legumbres)')
                    doc.add_paragraph('• Granos integrales y lácteos bajos en grasa')
                    doc.add_paragraph('• Limitar azúcares y bebidas procesadas')
                elif age <= 12:
                    doc.add_paragraph('• Desayuno nutritivo para el rendimiento escolar')
                    doc.add_paragraph('• Meriendas saludables (frutas, yogur, nueces)')
                    doc.add_paragraph('• Hidratación adecuada (6-8 vasos de agua)')
                    doc.add_paragraph('• Involucrar al niño en la preparación de comidas')
                else:
                    doc.add_paragraph('• Educación sobre nutrición y alimentación consciente')
                    doc.add_paragraph('• Equilibrio entre macronutrientes')
                    doc.add_paragraph('• Prevención de trastornos alimentarios')
                doc.add_paragraph()
                
                # Safety Recommendations
                doc.add_heading('Recomendaciones de Seguridad', level=2)
                if age <= 2:
                    doc.add_paragraph('• Uso apropiado de asientos de seguridad para automóvil')
                    doc.add_paragraph('• Protección contra caídas y objetos pequeños')
                    doc.add_paragraph('• Supervisión constante durante el baño')
                elif age <= 5:
                    doc.add_paragraph('• Uso de cascos para bicicletas y patines')
                    doc.add_paragraph('• Supervisión en piscinas y cerca del agua')
                    doc.add_paragraph('• Enseñanza sobre seguridad vial básica')
                elif age <= 12:
                    doc.add_paragraph('• Seguridad en internet y uso responsable de tecnología')
                    doc.add_paragraph('• Uso de equipo de protección en deportes')
                    doc.add_paragraph('• Educación sobre extraños y seguridad personal')
                else:
                    doc.add_paragraph('• Educación sobre conducción segura')
                    doc.add_paragraph('• Prevención del uso de sustancias')
                    doc.add_paragraph('• Salud mental y manejo del estrés')
                doc.add_paragraph()
                
                # Growth and Development Tracking
                doc.add_heading('Seguimiento de Crecimiento', level=2)
                doc.add_paragraph('Mediciones recomendadas en cada visita:')
                doc.add_paragraph('• Peso: _____ kg (Percentil: _____)')
                doc.add_paragraph('• Altura: _____ cm (Percentil: _____)')
                doc.add_paragraph('• Índice de Masa Corporal: _____ (Percentil: _____)')
                if age <= 2:
                    doc.add_paragraph('• Circunferencia de la cabeza: _____ cm')
                doc.add_paragraph()
                
                # Vaccination Schedule
                doc.add_heading('Calendario de Vacunación', level=2)
                doc.add_paragraph('Vacunas pendientes o próximas:')
                doc.add_paragraph('• {{vaccination_1_name}} - Fecha: {{vaccination_1_due}}')
                doc.add_paragraph('• {{vaccination_2_name}} - Fecha: {{vaccination_2_due}}')
                doc.add_paragraph('• Vacuna anual contra la influenza')
                if age >= 11:
                    doc.add_paragraph('• Vacunas para adolescentes (HPV, Meningococo)')
                doc.add_paragraph()
            
            # Standard sections for all patients
            # Precautions
            if any(key.startswith('precaution_') and flattened_data.get(key) for key in flattened_data.keys()):
                doc.add_heading('Precauciones Recomendadas', level=2)
                if flattened_data.get('precaution_1_action'):
                    doc.add_paragraph('• {{precaution_1_action}} - {{precaution_1_frequency}}')
                if flattened_data.get('precaution_2_action'):
                    doc.add_paragraph('• {{precaution_2_action}} - {{precaution_2_frequency}}')
                doc.add_paragraph()
            
            # Screenings
            if any(key.startswith('screening_') and flattened_data.get(key) for key in flattened_data.keys()):
                doc.add_heading('Exámenes de Salud', level=2)
                if flattened_data.get('screening_1_name'):
                    doc.add_paragraph('• {{screening_1_name}} - Vencimiento: {{screening_1_due}}')
                if flattened_data.get('screening_2_name'):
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
            if flattened_data.get("conditions_text") and flattened_data["conditions_text"].strip():
                doc.add_heading('Medical Conditions', level=2)
                doc.add_paragraph('{{conditions_text}}')
                doc.add_paragraph()
            
            # Postoperative-specific sections
            if is_postoperative:
                # Surgery Information
                doc.add_heading('Surgical Information', level=2)
                doc.add_paragraph(f'Procedure: {surgery_type}')
                doc.add_paragraph(f'Surgery date: {surgery_date[:10]}')
                doc.add_paragraph('Wound status: ______________________')
                doc.add_paragraph('Drains present: Yes / No')
                doc.add_paragraph()
                
                # Postoperative Assessment
                doc.add_heading('Postoperative Assessment', level=2)
                doc.add_paragraph('🩹 Wound Care:')
                doc.add_paragraph('  • Inspect incision daily')
                doc.add_paragraph('  • Keep area clean and dry')
                doc.add_paragraph('  • Change dressings as directed')
                doc.add_paragraph('  • Watch for signs of infection (redness, warmth, drainage)')
                doc.add_paragraph()
                
                doc.add_paragraph('💊 Pain Management:')
                doc.add_paragraph('  • Prescribed medications: ______________________')
                doc.add_paragraph('  • Pain level (0-10): ______')
                doc.add_paragraph('  • Non-pharmacological techniques: ice, elevation, rest')
                doc.add_paragraph()
                
                doc.add_paragraph('🚶‍♀️ Activity and Mobility:')
                doc.add_paragraph('  • Activity restrictions: ______________________')
                doc.add_paragraph('  • Physical therapy required: Yes / No')
                doc.add_paragraph('  • Return to work: ______________________')
                doc.add_paragraph('  • Permitted activities: ______________________')
                doc.add_paragraph()
                
                # Warning Signs
                doc.add_heading('Warning Signs', level=2)
                doc.add_paragraph('🚨 Contact immediately if experiencing:')
                doc.add_paragraph('  • Fever greater than 101.3°F (38.5°C)')
                doc.add_paragraph('  • Excessive or uncontrolled bleeding')
                doc.add_paragraph('  • Severe pain not controlled with medication')
                doc.add_paragraph('  • Signs of wound infection')
                doc.add_paragraph('  • Persistent nausea or vomiting')
                doc.add_paragraph('  • Difficulty breathing')
                doc.add_paragraph()
                
                # Follow-up Schedule
                doc.add_heading('Follow-up Schedule', level=2)
                doc.add_paragraph('📅 Upcoming Appointments:')
                doc.add_paragraph('  • 1 week post-surgery: ______________________')
                doc.add_paragraph('  • 2 weeks post-surgery: ______________________')
                doc.add_paragraph('  • 6 weeks post-surgery: ______________________')
                doc.add_paragraph('  • 3 months post-surgery: ______________________')
                doc.add_paragraph()
            
            # Preventive care-specific sections
            elif is_preventive_care:
                # Age-appropriate screening recommendations
                doc.add_heading('Recommended Screening Tests', level=2)
                
                if age >= 40:
                    doc.add_paragraph('🩺 General Health Screenings:')
                    doc.add_paragraph('  • Complete annual physical examination')
                    doc.add_paragraph('  • Blood pressure check every 6 months')
                    doc.add_paragraph('  • Cholesterol screening every 3-5 years')
                    doc.add_paragraph('  • Diabetes screening (fasting glucose) every 3 years')
                    doc.add_paragraph()
                
                if age >= 45:
                    doc.add_paragraph('🎗️ Cancer Screening:')
                    try:
                        patients = pd.read_csv('patients.csv')
                        patient_info = patients[patients['Id'] == patient_id]
                        if not patient_info.empty:
                            gender = patient_info.iloc[0]['GENDER']
                            if gender == 'F':
                                doc.add_paragraph('  • Annual mammography (women)')
                                doc.add_paragraph('  • Pap smear every 3 years')
                                if age >= 50:
                                    doc.add_paragraph('  • Bone density scan every 2 years')
                            elif gender == 'M':
                                if age >= 50:
                                    doc.add_paragraph('  • Prostate-specific antigen (PSA) annually')
                    except:
                        pass
                    
                    if age >= 50:
                        doc.add_paragraph('  • Colonoscopy every 10 years')
                        doc.add_paragraph('  • Fecal occult blood test annually')
                    doc.add_paragraph()
                
                if age >= 65:
                    doc.add_paragraph('👴 Geriatric Care:')
                    doc.add_paragraph('  • Annual hearing assessment')
                    doc.add_paragraph('  • Comprehensive eye exam annually')
                    doc.add_paragraph('  • Fall risk assessment')
                    doc.add_paragraph('  • Medication review every 6 months')
                    doc.add_paragraph()
                
                # Lifestyle recommendations
                doc.add_heading('Lifestyle Recommendations', level=2)
                doc.add_paragraph('🏃‍♀️ Physical Activity:')
                doc.add_paragraph('  • Minimum 150 minutes moderate exercise per week')
                doc.add_paragraph('  • Strength training exercises 2 times per week')
                doc.add_paragraph('  • Balance activities if over 65 years old')
                doc.add_paragraph()
                
                doc.add_paragraph('🥗 Nutrition:')
                doc.add_paragraph('  • Mediterranean diet rich in fruits and vegetables')
                doc.add_paragraph('  • Limit sodium to less than 2,300 mg/day')
                doc.add_paragraph('  • Vitamin D supplement if deficient')
                doc.add_paragraph('  • Limit alcohol: 1 drink/day (women), 2/day (men)')
                doc.add_paragraph()
                
                # Risk factor management
                doc.add_heading('Risk Factor Management', level=2)
                doc.add_paragraph('📊 Health Goals:')
                doc.add_paragraph('  • Blood pressure: <130/80 mmHg')
                doc.add_paragraph('  • LDL cholesterol: <100 mg/dL (high risk: <70)')
                doc.add_paragraph('  • HbA1c: <7% (diabetics), <5.7% (prediabetics)')
                doc.add_paragraph('  • BMI: 18.5-24.9 kg/m²')
                doc.add_paragraph()
                
                # Adult vaccination schedule
                doc.add_heading('Recommended Vaccinations', level=2)
                doc.add_paragraph('💉 Vaccination Schedule:')
                doc.add_paragraph('  • Influenza: Annual')
                doc.add_paragraph('  • COVID-19: Per current recommendations')
                if age >= 50:
                    doc.add_paragraph('  • Shingles (Zoster): 2-dose series')
                if age >= 65:
                    doc.add_paragraph('  • Pneumococcal: Per recommended schedule')
                doc.add_paragraph('  • Tdap: Every 10 years')
                doc.add_paragraph()
            
            # Pediatric-specific sections
            elif is_pediatric:
                # Developmental Milestones
                doc.add_heading('Developmental Milestones', level=2)
                if age <= 2:
                    doc.add_paragraph('• Language and communication development')
                    doc.add_paragraph('• Motor skills (crawling, walking, running)')
                    doc.add_paragraph('• Basic social skills')
                elif age <= 5:
                    doc.add_paragraph('• School readiness and cognitive skills')
                    doc.add_paragraph('• Advanced language development')
                    doc.add_paragraph('• Fine motor skills (writing, drawing)')
                    doc.add_paragraph('• Peer interaction and social play')
                elif age <= 12:
                    doc.add_paragraph('• Academic performance and focus')
                    doc.add_paragraph('• Independence development')
                    doc.add_paragraph('• Physical activities and sports participation')
                else:
                    doc.add_paragraph('• Identity and self-esteem development')
                    doc.add_paragraph('• Responsibility and decision-making skills')
                    doc.add_paragraph('• Preparation for adulthood')
                doc.add_paragraph()
                
                # Nutrition Guidelines
                doc.add_heading('Nutrition Guidelines', level=2)
                if age <= 2:
                    doc.add_paragraph('• Breastfeeding or formula as medically recommended')
                    doc.add_paragraph('• Gradual introduction of solid foods')
                    doc.add_paragraph('• Avoid honey, whole nuts, and hard foods')
                elif age <= 5:
                    doc.add_paragraph('• 5 servings of fruits and vegetables daily')
                    doc.add_paragraph('• Lean proteins (chicken, fish, legumes)')
                    doc.add_paragraph('• Whole grains and low-fat dairy')
                    doc.add_paragraph('• Limit sugars and processed beverages')
                elif age <= 12:
                    doc.add_paragraph('• Nutritious breakfast for school performance')
                    doc.add_paragraph('• Healthy snacks (fruits, yogurt, nuts)')
                    doc.add_paragraph('• Adequate hydration (6-8 glasses of water)')
                    doc.add_paragraph('• Involve child in meal preparation')
                else:
                    doc.add_paragraph('• Education about nutrition and mindful eating')
                    doc.add_paragraph('• Balance of macronutrients')
                    doc.add_paragraph('• Eating disorder prevention')
                doc.add_paragraph()
                
                # Safety Recommendations
                doc.add_heading('Safety Recommendations', level=2)
                if age <= 2:
                    doc.add_paragraph('• Proper use of car safety seats')
                    doc.add_paragraph('• Fall protection and choking hazard prevention')
                    doc.add_paragraph('• Constant supervision during bathing')
                elif age <= 5:
                    doc.add_paragraph('• Helmet use for bicycles and skating')
                    doc.add_paragraph('• Pool and water safety supervision')
                    doc.add_paragraph('• Basic road safety education')
                elif age <= 12:
                    doc.add_paragraph('• Internet safety and responsible technology use')
                    doc.add_paragraph('• Sports protective equipment usage')
                    doc.add_paragraph('• Stranger danger and personal safety education')
                else:
                    doc.add_paragraph('• Safe driving education')
                    doc.add_paragraph('• Substance abuse prevention')
                    doc.add_paragraph('• Mental health and stress management')
                doc.add_paragraph()
                
                # Growth and Development Tracking
                doc.add_heading('Growth Tracking', level=2)
                doc.add_paragraph('Recommended measurements at each visit:')
                doc.add_paragraph('• Weight: _____ kg (Percentile: _____)')
                doc.add_paragraph('• Height: _____ cm (Percentile: _____)')
                doc.add_paragraph('• Body Mass Index: _____ (Percentile: _____)')
                if age <= 2:
                    doc.add_paragraph('• Head circumference: _____ cm')
                doc.add_paragraph()
                
                # Vaccination Schedule
                doc.add_heading('Vaccination Schedule', level=2)
                doc.add_paragraph('Upcoming or due vaccinations:')
                doc.add_paragraph('• {{vaccination_1_name}} - Due: {{vaccination_1_due}}')
                doc.add_paragraph('• {{vaccination_2_name}} - Due: {{vaccination_2_due}}')
                doc.add_paragraph('• Annual influenza vaccine')
                if age >= 11:
                    doc.add_paragraph('• Adolescent vaccines (HPV, Meningococcal)')
                doc.add_paragraph()
            
            # Standard sections for all patients
            # Precautions
            if any(key.startswith('precaution_') and flattened_data.get(key) for key in flattened_data.keys()):
                doc.add_heading('Recommended Precautions', level=2)
                if flattened_data.get('precaution_1_action'):
                    doc.add_paragraph('• {{precaution_1_action}} - {{precaution_1_frequency}}')
                if flattened_data.get('precaution_2_action'):
                    doc.add_paragraph('• {{precaution_2_action}} - {{precaution_2_frequency}}')
                doc.add_paragraph()
            
            # Screenings
            if any(key.startswith('screening_') and flattened_data.get(key) for key in flattened_data.keys()):
                doc.add_heading('Health Screenings', level=2)
                if flattened_data.get('screening_1_name'):
                    doc.add_paragraph('• {{screening_1_name}} - Due: {{screening_1_due}}')
                if flattened_data.get('screening_2_name'):
                    doc.add_paragraph('• {{screening_2_name}} - Due: {{screening_2_due}}')
                doc.add_paragraph()
            
            # Visit Summary Content
            doc.add_heading('Visit Summary', level=2)
            
            # Visit Details section
            doc.add_heading('Visit Details', level=3)
            doc.add_paragraph(f'Date of visit: {datetime.now().strftime("%Y-%m-%d")}')
            doc.add_paragraph('Reason for visit: Routine health maintenance')
            doc.add_paragraph('Provider: Healthcare Provider')
            doc.add_paragraph('Duration of visit: 30 minutes')
            doc.add_paragraph()
            
            # Procedures and Treatments section
            doc.add_heading('Procedures and Treatments', level=3)
            doc.add_paragraph('Procedures: Physical examination, Vital signs assessment')
            doc.add_paragraph('Medications: As prescribed')
            doc.add_paragraph('Lab Tests: As indicated')
            doc.add_paragraph('Imaging: As indicated')
            doc.add_paragraph()
            
            # Follow-up Instructions section
            doc.add_heading('Follow-up Instructions', level=3)
            doc.add_paragraph('• Take medications as prescribed')
            doc.add_paragraph('• Return if symptoms worsen')
            doc.add_paragraph('• Follow up as recommended')
            doc.add_paragraph()
            
            # Diagnosis and Treatment Notes section
            doc.add_heading('Diagnosis and Treatment Notes', level=3)
            doc.add_paragraph('Patient evaluated and treated according to standard medical guidelines.')
            doc.add_paragraph()
        
        # Add visual elements for pediatric patients
        if is_pediatric:
            if is_spanish:
                doc.add_heading('Registro de Visitas y Crecimiento', level=2)
                doc.add_paragraph('Tabla para seguimiento de visitas médicas:')
            else:
                doc.add_heading('Visit and Growth Log', level=2)
                doc.add_paragraph('Table for tracking medical visits:')
            
            # Create a table for visit tracking
            table = doc.add_table(rows=6, cols=5)
            table.style = 'Table Grid'
            
            # Header row
            hdr_cells = table.rows[0].cells
            if is_spanish:
                hdr_cells[0].text = 'Fecha'
                hdr_cells[1].text = 'Peso (kg)'
                hdr_cells[2].text = 'Altura (cm)'
                hdr_cells[3].text = 'Notas'
                hdr_cells[4].text = 'Próxima Visita'
            else:
                hdr_cells[0].text = 'Date'
                hdr_cells[1].text = 'Weight (kg)'
                hdr_cells[2].text = 'Height (cm)'
                hdr_cells[3].text = 'Notes'
                hdr_cells[4].text = 'Next Visit'
            
            # Make header bold
            for cell in hdr_cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.bold = True
            
            doc.add_paragraph()
            
            # Add emergency contact section
            if is_spanish:
                doc.add_heading('Información de Emergencia', level=2)
                doc.add_paragraph('Contacto de emergencia: _______________________')
                doc.add_paragraph('Teléfono: _______________________')
                doc.add_paragraph('Alergias conocidas: _______________________')
                doc.add_paragraph('Medicamentos actuales: _______________________')
                doc.add_paragraph('Pediatra de cabecera: _______________________')
                doc.add_paragraph('Teléfono del pediatra: _______________________')
            else:
                doc.add_heading('Emergency Information', level=2)
                doc.add_paragraph('Emergency contact: _______________________')
                doc.add_paragraph('Phone number: _______________________')
                doc.add_paragraph('Known allergies: _______________________')
                doc.add_paragraph('Current medications: _______________________')
                doc.add_paragraph('Primary pediatrician: _______________________')
                doc.add_paragraph('Pediatrician phone: _______________________')
            
            doc.add_paragraph()
            
            # Add parent guidance section
            if is_spanish:
                doc.add_heading('Guía para Padres', level=2)
                doc.add_paragraph('🏃‍♀️ Actividad Física Diaria:')
                if age <= 5:
                    doc.add_paragraph('  • Mínimo 3 horas de actividad física diaria')
                    doc.add_paragraph('  • Incluir juego activo, correr, saltar')
                elif age <= 12:
                    doc.add_paragraph('  • Mínimo 60 minutos de actividad moderada a vigorosa')
                    doc.add_paragraph('  • Deportes organizados o juegos activos')
                else:
                    doc.add_paragraph('  • Mínimo 60 minutos de actividad física diaria')
                    doc.add_paragraph('  • Combinar ejercicio cardiovascular y fortalecimiento')
                
                doc.add_paragraph('📚 Tiempo de Pantalla:')
                if age <= 2:
                    doc.add_paragraph('  • Evitar pantallas excepto videollamadas familiares')
                elif age <= 5:
                    doc.add_paragraph('  • Máximo 1 hora de contenido educativo de calidad')
                else:
                    doc.add_paragraph('  • Establecer límites consistentes y supervisión')
                
                doc.add_paragraph('😴 Horas de Sueño Recomendadas:')
                if age <= 2:
                    doc.add_paragraph('  • 11-14 horas (incluyendo siestas)')
                elif age <= 5:
                    doc.add_paragraph('  • 10-13 horas por noche')
                elif age <= 12:
                    doc.add_paragraph('  • 9-11 horas por noche')
                else:
                    doc.add_paragraph('  • 8-10 horas por noche')
            else:
                doc.add_heading('Parent Guidance', level=2)
                doc.add_paragraph('🏃‍♀️ Daily Physical Activity:')
                if age <= 5:
                    doc.add_paragraph('  • Minimum 3 hours of physical activity daily')
                    doc.add_paragraph('  • Include active play, running, jumping')
                elif age <= 12:
                    doc.add_paragraph('  • Minimum 60 minutes of moderate to vigorous activity')
                    doc.add_paragraph('  • Organized sports or active games')
                else:
                    doc.add_paragraph('  • Minimum 60 minutes of physical activity daily')
                    doc.add_paragraph('  • Combine cardiovascular and strength training')
                
                doc.add_paragraph('📚 Screen Time Guidelines:')
                if age <= 2:
                    doc.add_paragraph('  • Avoid screens except family video calls')
                elif age <= 5:
                    doc.add_paragraph('  • Maximum 1 hour of high-quality educational content')
                else:
                    doc.add_paragraph('  • Establish consistent limits and supervision')
                
                doc.add_paragraph('😴 Recommended Sleep Hours:')
                if age <= 2:
                    doc.add_paragraph('  • 11-14 hours (including naps)')
                elif age <= 5:
                    doc.add_paragraph('  • 10-13 hours per night')
                elif age <= 12:
                    doc.add_paragraph('  • 9-11 hours per night')
                else:
                    doc.add_paragraph('  • 8-10 hours per night')
            
            doc.add_paragraph()
        
        # Footer
        footer = doc.add_paragraph()
        footer.add_run('Generated on: October 20, 2025').italic = True
        footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        
        return doc

    def flatten_data_for_template(self, data, use_openai=True):
        """Flatten complex data structure for simple merge field access."""
        flattened = {
            "patient_name": data.get("patient_name", ""),
            "age": str(data.get("age", "")),
            "gender": data.get("gender", ""),
            "patient_id": data.get("patient_id", ""),
            "visit_date": data.get("visit_date", ""),
        }
        
        # Handle conditions
        conditions_list = data.get("conditions", [])
        if conditions_list and conditions_list != ["None"]:
            flattened["conditions_text"] = ", ".join(conditions_list)
        else:
            flattened["conditions_text"] = ""
        
        # Enhanced conditional template fields
        age = int(data.get('age', 0))
        patient_id = data.get('patient_id', '')
        
        # Sidebar information
        flattened["emergency_contact"] = "Parent/Guardian - Available 24/7"
        flattened["provider_phone"] = "(555) 123-4567"
        flattened["pharmacy_info"] = "Local Pharmacy - (555) 987-6543"
        flattened["next_appointment"] = data.get("next_appointment", "As scheduled")
        flattened["medication_count"] = str(len(data.get("medications", [])))
        flattened["allergy_count"] = str(len(data.get("allergies", [])))
        flattened["date_of_birth"] = "N/A"  # Could be extracted from patient data
        has_surgery, surgery_type, surgery_date = self.has_recent_surgery(patient_id)
        needs_preventive = self.needs_preventive_care(patient_id, age)
        
        # Postoperative fields - only populate if patient has recent surgery
        if has_surgery:
            flattened["postoperative_info"] = f"Recent surgery: {surgery_type}"
            flattened["surgery_date"] = surgery_date[:10] if surgery_date else ""
            flattened["surgery_details"] = f"Procedure: {surgery_type}"
            flattened["wound_care_instructions"] = "• Inspect incision daily\n• Keep area clean and dry\n• Change dressings as directed"
            flattened["pain_management_instructions"] = "• Take prescribed pain medications\n• Use ice for swelling\n• Rest as needed"
            flattened["activity_restrictions"] = "• Limit heavy lifting\n• Avoid strenuous activities\n• Follow surgeon's guidelines"
            flattened["warning_signs"] = "• Fever >101.3°F\n• Excessive bleeding\n• Severe pain\n• Signs of infection"
            flattened["follow_up_schedule"] = "• 1 week: Wound check\n• 2 weeks: Suture removal\n• 6 weeks: Follow-up visit"
        else:
            # Leave empty for conditional template to hide sections
            flattened["postoperative_info"] = ""
            flattened["surgery_date"] = ""
            flattened["surgery_details"] = ""
            flattened["wound_care_instructions"] = ""
            flattened["pain_management_instructions"] = ""
            flattened["activity_restrictions"] = ""
            flattened["warning_signs"] = ""
            flattened["follow_up_schedule"] = ""
        
        # Preventive care fields - only populate if patient needs preventive care
        if needs_preventive and not has_surgery:
            flattened["preventive_care_info"] = "Age-appropriate preventive care and screenings"
            flattened["screening_recommendations"] = "• Annual physical examination\n• Blood pressure screening\n• Cholesterol screening\n• Cancer screenings as indicated"
            flattened["lifestyle_recommendations"] = "• Regular exercise (150 min/week)\n• Heart-healthy diet\n• Maintain healthy weight\n• No smoking"
            flattened["health_goals"] = "• Blood pressure <130/80\n• BMI 18.5-24.9\n• Regular screenings\n• Healthy lifestyle habits"
            flattened["vaccination_schedule"] = "• Annual influenza vaccine\n• COVID-19 booster\n• Tetanus every 10 years"
        else:
            # Leave empty for conditional template to hide sections
            flattened["preventive_care_info"] = ""
            flattened["screening_recommendations"] = ""
            flattened["lifestyle_recommendations"] = ""
            flattened["health_goals"] = ""
            flattened["vaccination_schedule"] = ""
        
        # Pediatric fields - only populate if patient is under 18
        if age < 18:
            # Use pediatric modules from medical_guidelines.py
            age_group = "0-1" if age <= 1 else "1-5" if age <= 5 else "6-12" if age <= 12 else "13-17"
            pediatric_recs = self.pediatric_guidelines.get(age_group, {})
            
            flattened["pediatric_info"] = f"Age-appropriate pediatric care for {age}-year-old"
            flattened["developmental_milestones"] = self.get_pediatric_milestones(age)
            flattened["nutrition_guidelines"] = self.get_pediatric_nutrition(age)
            flattened["safety_recommendations"] = self.get_pediatric_safety(age)
            flattened["growth_tracking"] = f"Height, weight, and BMI monitoring at each visit"
            flattened["parent_guidance"] = self.get_parent_guidance(age)
            
            # Use AI content generator for pediatric-specific content (if enabled)
            if use_openai:
                try:
                    conditions_list = data.get("conditions", [])
                    pediatric_visit_reason = self.ai_generator.generate_visit_reason({"age": age}, conditions_list)
                    flattened["visit_reason"] = pediatric_visit_reason if pediatric_visit_reason else "Routine pediatric checkup"
                    
                    pediatric_provider = self.ai_generator.generate_provider_info({"age": age})
                    flattened["provider_name"] = pediatric_provider if pediatric_provider else "Pediatrician"
                    
                    pediatric_procedures = self.ai_generator.generate_procedures_and_treatments({"age": age}, conditions_list, flattened["visit_reason"])
                    flattened["clinical_findings"] = pediatric_procedures if pediatric_procedures else "Normal pediatric examination"
                    
                    pediatric_followup = self.ai_generator.generate_follow_up_instructions({"age": age}, conditions_list, pediatric_procedures)
                    flattened["follow_up_instructions"] = pediatric_followup if pediatric_followup else "Return as scheduled"
                    
                    pediatric_diagnosis = self.ai_generator.generate_diagnosis_notes({"age": age}, conditions_list, flattened["visit_reason"])
                    flattened["diagnosis"] = pediatric_diagnosis if pediatric_diagnosis else "Normal growth and development"
                    
                except Exception as e:
                    print(f"AI content generation error: {e}")
                    # Fallback to basic content
                    flattened["visit_reason"] = "Routine pediatric checkup"
                    flattened["provider_name"] = "Pediatrician"
                    flattened["clinical_findings"] = "Normal pediatric examination"
                    flattened["follow_up_instructions"] = "Return as scheduled"
                    flattened["diagnosis"] = "Normal growth and development"
            else:
                # Use standard content without AI
                flattened["visit_reason"] = "Routine pediatric checkup"
                flattened["provider_name"] = "Pediatrician"
                flattened["clinical_findings"] = "Normal pediatric examination"
                flattened["follow_up_instructions"] = "Return as scheduled"
                flattened["diagnosis"] = "Normal growth and development"
        else:
            # Leave empty for conditional template to hide pediatric sections
            flattened["pediatric_info"] = ""
            flattened["developmental_milestones"] = ""
            flattened["nutrition_guidelines"] = ""
            flattened["safety_recommendations"] = ""
            flattened["growth_tracking"] = ""
            flattened["parent_guidance"] = ""
        
        # Handle precautions - only populate if data exists
        precautions = data.get("precautions", [])
        if precautions and len(precautions) > 0:
            flattened["precaution_1_action"] = precautions[0].get("action", "")
            flattened["precaution_1_frequency"] = precautions[0].get("frequency", "")
            if len(precautions) > 1:
                flattened["precaution_2_action"] = precautions[1].get("action", "")
                flattened["precaution_2_frequency"] = precautions[1].get("frequency", "")
        else:
            flattened["precaution_1_action"] = ""
            flattened["precaution_1_frequency"] = ""
            flattened["precaution_2_action"] = ""
            flattened["precaution_2_frequency"] = ""
        
        # Handle vaccinations - only populate if data exists
        vaccinations = data.get("vaccinations", [])
        if vaccinations and len(vaccinations) > 0:
            flattened["vaccination_1_name"] = vaccinations[0].get("name", "")
            flattened["vaccination_1_due"] = vaccinations[0].get("due", "")
            if len(vaccinations) > 1:
                flattened["vaccination_2_name"] = vaccinations[1].get("name", "")
                flattened["vaccination_2_due"] = vaccinations[1].get("due", "")
        else:
            flattened["vaccination_1_name"] = ""
            flattened["vaccination_1_due"] = ""
            flattened["vaccination_2_name"] = ""
            flattened["vaccination_2_due"] = ""
        
        # Handle screenings - only populate if data exists
        screenings = data.get("screenings", [])
        if screenings and len(screenings) > 0:
            flattened["screening_1_name"] = screenings[0].get("name", "")
            flattened["screening_1_due"] = screenings[0].get("due", "")
            if len(screenings) > 1:
                flattened["screening_2_name"] = screenings[1].get("name", "")
                flattened["screening_2_due"] = screenings[1].get("due", "")
        else:
            flattened["screening_1_name"] = ""
            flattened["screening_1_due"] = ""
            flattened["screening_2_name"] = ""
            flattened["screening_2_due"] = ""
        
        # Visit summary fields - use AI content for pediatric patients
        flattened["diagnosis"] = data.get("diagnosis", "")
        flattened["care_plan"] = data.get("care_plan", "")
        flattened["treatment_plan"] = data.get("care_plan", "")
        flattened["follow_up_instructions"] = data.get("follow_up", "")
        flattened["medication_list"] = ", ".join(data.get("prescriptions", [])) if data.get("prescriptions") else ""
        flattened["contact_information"] = "Primary Care Provider - Call for urgent concerns"
        flattened["clinical_findings"] = flattened["conditions_text"] if flattened["conditions_text"] else "Normal examination"
        flattened["visit_reason"] = data.get("visit_reason", "Routine health maintenance")
        flattened["provider_name"] = data.get("provider_name", "Healthcare Provider")
        flattened["visit_duration"] = data.get("visit_duration", "30 minutes")
        
        return flattened

    def create_after_visit_summary_template(self, data, is_spanish=False, generated_images=None):
        """Create an After Visit Summary template using modular components."""
        doc = Document()

        # Determine patient type and customize title
        age = data.get('age', 0)
        gender = data.get('gender', '').lower()
        
        # Gender icon
        gender_icon = "♀️" if gender == 'female' else "♂️" if gender == 'male' else ""
        
        # Seasonal icon (October = Autumn)
        seasonal_icon = "🍂"  # Autumn
        
        # Patient type
        if age < 18:
            patient_type = "Pediatric"
            type_icon = "👶"
        elif age > 65:
            patient_type = "Senior"
            type_icon = "👴"
        else:
            patient_type = "Adult"
            type_icon = "👤"
        
        # Title with icons
        title_text = f"{type_icon} {patient_type} After-Visit Summary {gender_icon} {seasonal_icon}" if not is_spanish else f"RESUMEN DE SEGUIMIENTO POST-VISITA {type_icon} {gender_icon} {seasonal_icon}"
        title = doc.add_heading(title_text, 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()

        # Generate modular content
        summary_content = create_standard_after_visit_summary(data, self.ai_generator, "spanish" if is_spanish else "english")

        # Add the content to the document with icons
        for line in summary_content.split('\n'):
            if line.strip():
                if line.startswith(('Patient:', 'Paciente:')):
                    # Patient section with icon
                    doc.add_heading(f"👤 {line.replace(':', '')}", level=2)
                elif line.startswith(('Visit Details:', 'Detalles de la Visita:')):
                    doc.add_heading(f"📅 {line.replace(':', '')}", level=2)
                elif line.startswith(('Clinical Findings:', 'Hallazgos Clínicos:')):
                    doc.add_heading(f"🏥 {line.replace(':', '')}", level=2)
                elif line.startswith(('Diagnosis:', 'Diagnóstico:')):
                    doc.add_heading(f"🔍 {line.replace(':', '')}", level=2)
                elif line.startswith(('Treatment Plan:', 'Plan de Tratamiento:')):
                    doc.add_heading(f"💊 {line.replace(':', '')}", level=2)
                elif line.startswith(('Follow-up Instructions:', 'Instrucciones de Seguimiento:')):
                    doc.add_heading(f"📋 {line.replace(':', '')}", level=2)
                elif line.startswith(('Medication List:', 'Lista de Medicamentos:')):
                    doc.add_heading(f"💊 {line.replace(':', '')}", level=2)
                elif line.startswith(('Contact Information:', 'Información de Contacto:')):
                    doc.add_heading(f"📞 {line.replace(':', '')}", level=2)
                elif line.startswith('•') or line.startswith('-'):
                    # This is a bullet point
                    doc.add_paragraph(line.strip())
                else:
                    # Regular paragraph
                    doc.add_paragraph(line.strip())
            else:
                doc.add_paragraph()

        # Add AI-generated images if available
        if generated_images:
            doc.add_heading('🖼️ Visual Health Information', level=2)
            
            for image_type, image in generated_images.items():
                if image_type == 'growth_chart':
                    doc.add_heading('📊 Growth Chart', level=3)
                    doc.add_paragraph('AI-generated pediatric growth chart showing height and weight percentiles:')
                elif image_type == 'anatomy_diagram':
                    doc.add_heading('🫀 Anatomy Diagram', level=3)
                    doc.add_paragraph('AI-generated anatomical illustration of relevant conditions:')
                elif image_type == 'medication_guide':
                    doc.add_heading('💊 Medication Guide', level=3)
                    doc.add_paragraph('AI-generated medication administration illustration:')
                
                # Save image temporarily and add to document
                import tempfile
                import os
                with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                    image.save(tmp_file.name, 'PNG')
                    try:
                        doc.add_picture(tmp_file.name, width=Inches(4))
                    except Exception as e:
                        print(f"Warning: Could not embed image {image_type}: {e}")
                    finally:
                        os.unlink(tmp_file.name)
                
                doc.add_paragraph()
            
            doc.add_paragraph()

        # Footer
        footer = doc.add_paragraph()
        footer.add_run('Generated on: October 21, 2025').italic = True
        footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT

        return doc

    def generate_smart_document(self, patient_id: str, encounter_id=None, language="english", document_type="auto", use_ai_images=False) -> Dict[str, Any]:
        """
        Use AI agent to intelligently analyze patient and generate optimal document.
        
        Args:
            patient_id: Patient identifier
            encounter_id: Optional encounter identifier
            language: Document language ("english" or "spanish")
            document_type: Document type ("auto", "care_plan", or "after_visit_summary")
            
        Returns:
            Dictionary with generated document info and analysis
        """
        # Get patient data
        patient_data = self.get_patient_record(patient_id)
        if not patient_data:
            return {"error": "Patient not found"}
        
        # Generate care plan data (existing logic)
        data, _ = self.generate_care_plan_data(patient_id, encounter_id, language)
        if not data:
            return {"error": "Failed to generate care plan data"}
        
        # Use smart agent for analysis and recommendations
        analysis_result = self.smart_agent.select_optimal_model(data)
        
        # Determine document type
        if document_type == "auto":
            # Use agent's recommendation
            recommended_template = analysis_result['selected_template']
            if recommended_template in ['pediatric', 'postoperative', 'adult_preventive']:
                actual_doc_type = "care_plan"  # Use specialized care plan templates
            else:
                actual_doc_type = "after_visit_summary"  # Use modular summary
        else:
            actual_doc_type = document_type
        
        # Generate the document
        pdf_content = self.generate_pdf(data, language, actual_doc_type, True, use_ai_images)  # Always use AI for smart documents
        
        # Return comprehensive results
        return {
            "success": pdf_content is not None,
            "document_type": actual_doc_type,
            "patient_analysis": analysis_result['analysis'],
            "template_selected": analysis_result['selected_template'],
            "confidence_score": analysis_result['confidence_score'],
            "sections_included": analysis_result['document_sections'],
            "care_recommendations": analysis_result['care_recommendations'],
            "ai_configuration": analysis_result['ai_configuration']
        }

    def get_patient_insights(self, patient_id: str) -> Dict[str, Any]:
        """
        Get AI-powered insights about a patient for clinical decision support.
        
        Args:
            patient_id: Patient identifier
            
        Returns:
            Dictionary with patient insights and recommendations
        """
        patient_data = self.get_patient_record(patient_id)
        if not patient_data:
            return {"error": "Patient not found"}
        
        # Generate care plan data for analysis
        data, _ = self.generate_care_plan_data(patient_id, None, "english")
        if not data:
            return {"error": "Failed to analyze patient data"}
        
        # Get comprehensive analysis
        analysis = self.smart_agent.analyze_patient(data)
        
        return {
            "patient_profile": analysis['patient_profile'],
            "medical_priority": analysis['medical_priority'],
            "risk_factors": analysis['risk_factors'],
            "care_pathway": analysis['care_pathway'],
            "template_recommendations": analysis['template_recommendations'],
            "content_priorities": analysis['content_priorities']
        }

    def generate_pdf(self, data, language="english", template_type="care_plan", use_openai=True, use_ai_images=False):
        """Generate PDF using dynamic template creation and Foxit API.
        
        Args:
            data: Patient data dictionary
            language: Language for the document ("english" or "spanish")
            template_type: Type of template ("care_plan" or "after_visit_summary")
            use_openai: Whether to use OpenAI for text content generation
            use_ai_images: Whether to generate and include AI-created images
        """
        print(f"Generating PDF in {language} ({template_type})")
        
        # Generate AI images if requested
        generated_images = {}
        if use_ai_images:
            print("🎨 Generating AI images...")
            generated_images = self._generate_ai_images_for_patient(data, template_type)
            print(f"✅ Generated {len(generated_images)} AI images")
        
        # Use conditional template for care plans - create dynamically based on data
        if template_type == "care_plan":
            print("Creating conditional template based on patient data...")
            doc = self.create_conditional_template(data, generated_images)
            
            # Create unique filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            lang_code = "es" if language.lower() == "spanish" else "en"
            patient_name_clean = data.get('patient_name', 'unknown').replace(" ", "_").replace(".", "")
            template_filename = f"ehr_{template_type}_{patient_name_clean}_{data.get('age', 'unknown')}_{lang_code}_{timestamp}.docx"
            template_path = os.path.join(os.getcwd(), template_filename)
            
            # Save the template
            doc.save(template_path)
            print(f"Created conditional template: {template_filename}")
        elif template_type == "after_visit_summary":
            # Create dynamic template for after visit summaries
            is_spanish = (language.lower() == "spanish")
            doc = self.create_after_visit_summary_template(data, is_spanish, generated_images)
            
            # Create unique filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            lang_code = "es" if is_spanish else "en"
            patient_name_clean = data.get('patient_name', 'unknown').replace(" ", "_").replace(".", "")
            template_filename = f"ehr_{template_type}_{patient_name_clean}_{data.get('age', 'unknown')}_{lang_code}_{timestamp}.docx"
            template_path = os.path.join(os.getcwd(), template_filename)
            
            # Save the template
            doc.save(template_path)
            print(f"Created dynamic template: {template_filename}")
        else:
            # Fallback to dynamic template creation
            is_spanish = (language.lower() == "spanish")
            doc = self.create_dynamic_template(data, is_spanish)
            
            # Create unique filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            lang_code = "es" if is_spanish else "en"
            patient_name_clean = data.get('patient_name', 'unknown').replace(" ", "_").replace(".", "")
            template_filename = f"ehr_{template_type}_{patient_name_clean}_{data.get('age', 'unknown')}_{lang_code}_{timestamp}.docx"
            template_path = os.path.join(os.getcwd(), template_filename)
            
            # Save the template
            doc.save(template_path)
            print(f"Created dynamic template: {template_filename}")
        
        # Flatten the data for the template
        flattened_data = self.flatten_data_for_template(data, use_openai)
        
        print("Flattened data for template:")
        for key, value in flattened_data.items():
            print(f"  {key}: {value}")
        
        # Prepare for Foxit API
        with open(template_path, "rb") as file:
            template_bytes = file.read()
            base64_template = base64.b64encode(template_bytes).decode("utf-8")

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

        try:
            response = requests.post(f"{FOXT_HOST}/document-generation/api/GenerateDocumentBase64", json=body, headers=headers)
            result = response.json()

            if "base64FileString" in result:
                # Create unique PDF filename
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                lang_code = "es" if language.lower() == "spanish" else "en"
                patient_name_clean = data.get('patient_name', 'unknown').replace(" ", "_").replace(".", "")
                unique_pdf_filename = f"ehr_{template_type}_{patient_name_clean}_{data.get('age', 'unknown')}_{lang_code}_{timestamp}.pdf"
                
                pdf_bytes = base64.b64decode(result["base64FileString"])
                with open(unique_pdf_filename, "wb") as pdf_file:
                    pdf_file.write(pdf_bytes)
                print(f"{template_type.replace('_', ' ').title()} generated! Check {unique_pdf_filename}")
                return pdf_bytes
            else:
                print("Foxit Error:", result)
                return None
                
        except Exception as e:
            print(f"Error generating PDF: {e}")
            return None

    def _generate_ai_images_for_patient(self, data, template_type):
        """
        Generate AI images based on patient data and template type.
        
        Returns:
            Dictionary of image types to PIL Image objects
        """
        images = {}
        age = int(data.get('age', 0))
        conditions = data.get('conditions', [])
        
        try:
            # Generate growth chart for pediatric patients
            if age < 18 and template_type in ['care_plan', 'after_visit_summary']:
                print("📊 Generating growth chart with patient measurements...")
                
                # Extract actual measurements from patient data
                measurements = {}
                growth_height_str = data.get('growth_height', 'N/A')
                growth_weight_str = data.get('growth_weight', 'N/A')
                
                # Parse height measurements from string format
                if growth_height_str and growth_height_str != 'N/A':
                    try:
                        # Split by comma and get the last (most recent) measurement
                        height_values = [float(h.strip()) for h in growth_height_str.split(',') if h.strip()]
                        if height_values:
                            measurements['height'] = height_values[-1]  # Most recent measurement
                    except (ValueError, IndexError):
                        pass
                
                # Parse weight measurements from string format
                if growth_weight_str and growth_weight_str != 'N/A':
                    try:
                        # Split by comma and get the last (most recent) measurement
                        weight_values = [float(w.strip()) for w in growth_weight_str.split(',') if w.strip()]
                        if weight_values:
                            measurements['weight'] = weight_values[-1]  # Most recent measurement
                    except (ValueError, IndexError):
                        pass
                
                # Calculate BMI if we have both measurements
                if 'height' in measurements and 'weight' in measurements:
                    height_m = measurements['height'] / 100  # Convert cm to meters
                    measurements['bmi'] = round(measurements['weight'] / (height_m ** 2), 1)
                
                print(f"📏 Using measurements: Height={measurements.get('height', 'N/A')}cm, Weight={measurements.get('weight', 'N/A')}kg, BMI={measurements.get('bmi', 'N/A')}")
                
                growth_chart = self.ai_generator.generate_growth_chart(data, measurements)
                if growth_chart:
                    images['growth_chart'] = growth_chart
            
            # Generate anatomy diagrams for specific conditions
            if conditions and len(conditions) > 0:
                print("🫀 Generating anatomy diagram...")
                anatomy_img = self.ai_generator.generate_anatomy_diagram(conditions)
                if anatomy_img:
                    images['anatomy_diagram'] = anatomy_img
            
            # Generate general medical illustrations
            if template_type == 'care_plan':
                print("💊 Generating medication illustration...")
                med_img = self.ai_generator.generate_medical_image('medication', data, conditions)
                if med_img:
                    images['medication_guide'] = med_img
            
            print(f"🎨 Successfully generated {len(images)} AI images")
            return images
            
        except Exception as e:
            print(f"❌ Error generating AI images: {e}")
            return {}

    def create_conditional_template(self, data, generated_images=None):
        """Create a conditional template with icons that only shows sections with actual data."""
        from docx import Document
        
        doc = Document()
        
        # Title - always shown
        title = doc.add_heading('🏥 PATIENT CARE PLAN', 0)
        title.alignment = 1  # Center
        
        subtitle = doc.add_heading('PLAN DE ATENCIÓN AL PACIENTE', level=1)
        subtitle.alignment = 1  # Center
        
        doc.add_paragraph()
        
        # Patient Information - always shown
        doc.add_heading('👤 Patient Information / Información del Paciente', level=2)
        doc.add_paragraph(f'Patient Name / Nombre: {data.get("patient_name", "")}')
        doc.add_paragraph(f'Age / Edad: {data.get("age", "")} years / años')
        doc.add_paragraph(f'Gender / Género: {data.get("gender", "")}')
        
        doc.add_paragraph()
        
        # Medical Conditions - only show if not empty
        conditions_text = data.get("conditions_text", "")
        if conditions_text and conditions_text.strip():
            doc.add_heading('🏥 Medical Conditions / Condiciones Médicas', level=2)
            doc.add_paragraph(conditions_text)
            doc.add_paragraph()
        
        # Precautions - conditional sections
        precaution_1 = data.get("precaution_1_action", "")
        precaution_2 = data.get("precaution_2_action", "")
        if (precaution_1 and precaution_1.strip()) or (precaution_2 and precaution_2.strip()):
            doc.add_heading('🥗 Recommended Precautions / Precauciones Recomendadas', level=2)
            
            # Only show precaution lines if they have data
            if precaution_1 and precaution_1.strip():
                doc.add_paragraph('• ' + precaution_1)
                precaution1_freq = data.get("precaution_1_frequency", "")
                if precaution1_freq and precaution1_freq.strip():
                    doc.add_paragraph('  - ' + precaution1_freq)
            
            if precaution_2 and precaution_2.strip():
                doc.add_paragraph('• ' + precaution_2)
                precaution2_freq = data.get("precaution_2_frequency", "")
                if precaution2_freq and precaution2_freq.strip():
                    doc.add_paragraph('  - ' + precaution2_freq)
            
            doc.add_paragraph()
        
        # Vaccinations - conditional sections
        vaccination_1 = data.get("vaccination_1_name", "")
        vaccination_2 = data.get("vaccination_2_name", "")
        if (vaccination_1 and vaccination_1.strip()) or (vaccination_2 and vaccination_2.strip()):
            doc.add_heading('💉 Required Vaccinations / Vacunaciones Requeridas', level=2)
            
            if vaccination_1 and vaccination_1.strip():
                doc.add_paragraph('• ' + vaccination_1)
                vaccination1_due = data.get("vaccination_1_due", "")
                if vaccination1_due and vaccination1_due.strip():
                    doc.add_paragraph('  - Due: ' + vaccination1_due)
            
            if vaccination_2 and vaccination_2.strip():
                doc.add_paragraph('• ' + vaccination_2)
                vaccination2_due = data.get("vaccination_2_due", "")
                if vaccination2_due and vaccination2_due.strip():
                    doc.add_paragraph('  - Due: ' + vaccination2_due)
            
            doc.add_paragraph()
        
        # Screenings - conditional sections
        screening_1 = data.get("screening_1_name", "")
        screening_2 = data.get("screening_2_name", "")
        if (screening_1 and screening_1.strip()) or (screening_2 and screening_2.strip()):
            doc.add_heading('🩺 Health Screenings / Exámenes de Salud', level=2)
            
            if screening_1 and screening_1.strip():
                doc.add_paragraph('• ' + screening_1)
                screening1_due = data.get("screening_1_due", "")
                if screening1_due and screening1_due.strip():
                    doc.add_paragraph('  - Due: ' + screening1_due)
            
            if screening_2 and screening_2.strip():
                doc.add_paragraph('• ' + screening_2)
                screening2_due = data.get("screening_2_due", "")
                if screening2_due and screening2_due.strip():
                    doc.add_paragraph('  - Due: ' + screening2_due)
            
            doc.add_paragraph()
        
        # Pediatric Section - show for pediatric patients
        pediatric_info = data.get("pediatric_info", "")
        if pediatric_info and pediatric_info.strip():
            doc.add_heading('👶 Pediatric Care / Cuidados Pediátricos', level=2)
            doc.add_paragraph(pediatric_info)
            doc.add_paragraph()

            # Developmental Milestones
            milestones = data.get("developmental_milestones", "")
            if milestones and milestones.strip():
                doc.add_heading('🌱 Developmental Milestones / Hitos del Desarrollo', level=3)
                doc.add_paragraph(milestones)
                doc.add_paragraph()

            # Nutrition Guidelines
            nutrition = data.get("nutrition_guidelines", "")
            if nutrition and nutrition.strip():
                doc.add_heading('🥗 Nutrition Guidelines / Guías Nutricionales', level=3)
                doc.add_paragraph(nutrition)
                doc.add_paragraph()

            # Safety Recommendations
            safety = data.get("safety_recommendations", "")
            if safety and safety.strip():
                doc.add_heading('🛡️ Safety Recommendations / Recomendaciones de Seguridad', level=3)
                doc.add_paragraph(safety)
                doc.add_paragraph()

            # Growth Tracking
            growth = data.get("growth_tracking", "")
            if growth and growth.strip():
                doc.add_heading('📏 Growth Tracking / Seguimiento de Crecimiento', level=3)
                doc.add_paragraph(growth)
                doc.add_paragraph()

            # Parent Guidance
            parent_guide = data.get("parent_guidance", "")
            if parent_guide and parent_guide.strip():
                doc.add_heading('👨‍👩‍👧‍👦 Parent Guidance / Guía para Padres', level=3)
                doc.add_paragraph(parent_guide)
                doc.add_paragraph()

        # Visit Summary Section
        visit_reason = data.get("visit_reason", "")
        if visit_reason and visit_reason.strip():
            doc.add_heading('📋 Visit Summary / Resumen de Visita', level=2)
            
            doc.add_paragraph(f"Reason for Visit / Motivo de Visita: {visit_reason}")
            
            provider_name = data.get("provider_name", "")
            if provider_name and provider_name.strip():
                doc.add_paragraph(f"Provider / Proveedor: {provider_name}")
            
            clinical_findings = data.get("clinical_findings", "")
            if clinical_findings and clinical_findings.strip():
                doc.add_paragraph(f"Clinical Findings / Hallazgos Clínicos: {clinical_findings}")
            
            doc.add_paragraph()
        
        # Footer
        footer = doc.add_paragraph()
        footer.add_run('Generated on: October 21, 2025').italic = True
        footer.alignment = 2  # Right
        
        return doc

    def get_pediatric_milestones(self, age):
        """Get age-appropriate developmental milestones."""
        if age <= 2:
            return "• Language and communication development\n• Motor skills (crawling, walking, running)\n• Basic social skills"
        elif age <= 5:
            return "• School readiness and cognitive skills\n• Advanced language development\n• Fine motor skills\n• Peer interaction"
        elif age <= 12:
            return "• Academic performance and focus\n• Independence development\n• Physical activities and sports"
        else:
            return "• Identity and self-esteem development\n• Responsibility and decision-making\n• Preparation for adulthood"
    
    def get_pediatric_nutrition(self, age):
        """Get age-appropriate nutrition guidelines."""
        if age <= 2:
            return "• Breastfeeding or formula as recommended\n• Gradual introduction of solid foods\n• Avoid honey and whole nuts"
        elif age <= 5:
            return "• 5 servings fruits/vegetables daily\n• Lean proteins and whole grains\n• Limit sugars and processed foods"
        elif age <= 12:
            return "• Nutritious breakfast for school\n• Healthy snacks (fruits, yogurt)\n• Adequate hydration (6-8 glasses water)"
        else:
            return "• Balanced macronutrient intake\n• Education about mindful eating\n• Healthy weight maintenance"
    
    def get_pediatric_safety(self, age):
        """Get age-appropriate safety recommendations."""
        if age <= 2:
            return "• Car seat safety\n• Fall prevention\n• Constant supervision during bathing"
        elif age <= 5:
            return "• Helmet use for biking/skating\n• Pool safety supervision\n• Basic road safety education"
        elif age <= 12:
            return "• Internet safety and responsible technology use\n• Sports protective equipment usage\n• Stranger danger education"
        else:
            return "• Safe driving education\n• Substance abuse prevention\n• Mental health awareness"
    
    def get_parent_guidance(self, age):
        """Get age-appropriate parent guidance."""
        if age <= 5:
            return "• Daily physical activity: minimum 3 hours\n• Screen time: maximum 1 hour educational content\n• Sleep: 10-13 hours per night"
        elif age <= 12:
            return "• Daily physical activity: minimum 60 minutes\n• Screen time: consistent limits\n• Sleep: 9-11 hours per night"
        else:
            return "• Daily physical activity: minimum 60 minutes\n• Balanced lifestyle habits\n• Sleep: 8-10 horas por noche"


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='CareDoc EHR Application')
    parser.add_argument('--auto', action='store_true', help='Run in fully automated mode with random patient selection')
    parser.add_argument('--patient', type=int, choices=range(1, 6), help='Select specific patient (1-5)')
    parser.add_argument('--random', action='store_true', help='Select random patient')
    parser.add_argument('--doc-type', choices=['after_visit_summary', 'care_plan', 'auto'], default='auto', help='Document type')
    parser.add_argument('--language', choices=['english', 'spanish'], default='english', help='Document language')
    parser.add_argument('--ai-images', action='store_true', help='Include AI-generated images')
    parser.add_argument('--no-ai', action='store_true', help='Disable AI content generation')
    
    args = parser.parse_args()
    
    print("🏥 CareDoc EHR Application")
    print("=" * 40)

    # Initialize the EHR system
    ehr = CareDocEHR()

    # Get demo patients
    demo_patients = ehr.get_demo_patients()
    print(f"📋 Available demo patients: {len(demo_patients)}")

    if not demo_patients:
        print("❌ No demo patients found")
        return

    # Handle command-line arguments for automated mode
    if args.auto or args.patient or args.random:
        if args.patient:
            patient_info = list(demo_patients.values())[args.patient - 1]
            patient_id = patient_info['id']
        elif args.random:
            patient_id, patient_type = ehr.select_random_demo_patient()
            # Get patient info from demo_patients using the patient_type
            patient_info = demo_patients.get(patient_type, {})
        else:  # args.auto
            patient_id, patient_type = ehr.select_random_demo_patient()
            # Get patient info from demo_patients using the patient_type
            patient_info = demo_patients.get(patient_type, {})
        
        document_type = args.doc_type
        language = args.language
        use_openai = not args.no_ai
        use_ai_images = args.ai_images
        
        print(f"\n👤 Selected: {patient_info.get('name', 'Unknown')} (Age: {patient_info.get('age', 'Unknown')})")
        print(f"📝 Description: {patient_info.get('description', 'No description')}")
        print(f"🔄 Generating {document_type.replace('_', ' ').title()} in {language.title()}...")
        
    else:
        # Interactive mode (original behavior)
        print("\n👥 Available Patients:")
        for i, (patient_type, patient_info) in enumerate(demo_patients.items(), 1):
            print(f"  {i}. {patient_info['name']} (Age: {patient_info['age']}) - {patient_info['description']}")

        while True:
            try:
                choice = input("\n👤 Select a patient (1-5) or 'r' for random: ").strip().lower()
                if choice == 'r':
                    patient_info = ehr.select_random_demo_patient()
                    break
                elif choice.isdigit() and 1 <= int(choice) <= len(demo_patients):
                    patient_info = list(demo_patients.values())[int(choice) - 1]
                    break
                else:
                    print("❌ Invalid choice. Please enter 1-5 or 'r'.")
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                return

        patient_id = patient_info['id']
        print(f"\n👤 Selected: {patient_info['name']} (Age: {patient_info['age']})")
        print(f"📝 Description: {patient_info['description']}")

        # Interactive document type selection
        print("\n📄 Document Types:")
        print("  1. After-Visit Summary (recommended)")
        print("  2. Care Plan")
        print("  3. Smart Document (AI-recommended)")

        while True:
            try:
                doc_choice = input("\n📋 Select document type (1-3): ").strip()
                if doc_choice == '1':
                    document_type = 'after_visit_summary'
                    break
                elif doc_choice == '2':
                    document_type = 'care_plan'
                    break
                elif doc_choice == '3':
                    document_type = 'auto'  # Smart document
                    break
                else:
                    print("❌ Invalid choice. Please enter 1-3.")
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                return

        # Interactive OpenAI usage selection
        print("\n🤖 AI Content Generation:")
        print("  1. Use OpenAI for enhanced content")
        print("  2. Use standard templates only")

        while True:
            try:
                ai_choice = input("\n🧠 Select AI option (1-2): ").strip()
                if ai_choice == '1':
                    use_openai = True
                    break
                elif ai_choice == '2':
                    use_openai = False
                    break
                else:
                    print("❌ Invalid choice. Please enter 1-2.")
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                return

        # Interactive AI images selection
        print("\n🎨 AI Image Generation:")
        print("  1. Include AI-generated images (growth charts, diagrams)")
        print("  2. Text-only document")

        while True:
            try:
                img_choice = input("\n🖼️ Select image option (1-2): ").strip()
                if img_choice == '1':
                    use_ai_images = True
                    break
                elif img_choice == '2':
                    use_ai_images = False
                    break
                else:
                    print("❌ Invalid choice. Please enter 1-2.")
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                return

        # Interactive language selection
        print("\n🌍 Language Options:")
        print("  1. English")
        print("  2. Spanish")

        while True:
            try:
                lang_choice = input("\n🌐 Select language (1-2): ").strip()
                if lang_choice == '1':
                    language = 'english'
                    break
                elif lang_choice == '2':
                    language = 'spanish'
                    break
                else:
                    print("❌ Invalid choice. Please enter 1-2.")
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                return

        print(f"\n🔄 Generating {document_type.replace('_', ' ').title()} in {language.title()}...")

    # Generate care plan data
    data, template = ehr.generate_care_plan_data(patient_id, None, language)

    if data:
        print("✅ Data generation successful")
        print(f"   Age: {data.get('age')} | Gender: {data.get('gender')}")
        print(f"   Conditions: {len(data.get('conditions', []))} found")
        print(f"   Medications: {len(data.get('medications', []))} active")
        print()

        # Generate PDF based on user choice
        if document_type == 'auto':
            print("🤖 Using AI to select optimal document type...")
            pdf_content = ehr.generate_smart_document(patient_id, None, language, document_type, use_ai_images)['success']
        else:
            print(f"📄 Generating {document_type.replace('_', ' ').title()} document...")
            pdf_content = ehr.generate_pdf(data, language, document_type, use_openai, use_ai_images)

        if pdf_content:
            print("✅ PDF generation successful!")
            print("🎉 Your document is ready!")
        else:
            print("❌ PDF generation failed")
    else:
        print("❌ Data generation failed")


if __name__ == "__main__":
    main()