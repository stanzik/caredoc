"""
Modular After Visit Summary Components

This module provides reusable components for generating After Visit Summary documents.
Each component represents a distinct section that can be combined to create
comprehensive visit summaries.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any
import random


class PatientHeader:
    """Patient demographics and basic information header."""

    def __init__(self, patient_data: Dict[str, Any]):
        self.patient_data = patient_data

    def generate(self, language: str = "english") -> str:
        """Generate patient header section."""
        name = self.patient_data.get('patient_name', 'Unknown Patient')
        mrn = self.patient_data.get('patient_id', 'Unknown')
        age = self.patient_data.get('age', 'Unknown')
        gender = self.patient_data.get('gender', 'Unknown')
        
        # Add gender icon
        gender_icon = "♀️" if gender.lower() == 'female' else "♂️" if gender.lower() == 'male' else ""
        gender_display = f"{gender_icon} {gender}" if gender_icon else gender

        if language == "spanish":
            return f"""Paciente: {name}
MRN: {mrn}
Edad: {age} años
Género: {gender_display}
📅 Fecha: {datetime.now().strftime('%Y-%m-%d')}"""
        else:
            return f"""Patient: {name}
MRN: {mrn}
Age: {age} years
Gender: {gender_display}
📅 Date: {datetime.now().strftime('%Y-%m-%d')}"""


class VisitDetails:
    """Visit reason, provider information, and basic visit details."""

    def __init__(self, patient_data: Dict[str, Any], ai_generator=None):
        self.patient_data = patient_data
        self.ai_generator = ai_generator

    def generate(self, language: str = "english") -> str:
        """Generate visit details section."""
        visit_reason = "General checkup"
        provider_info = "Primary Care Provider"

        if self.ai_generator:
            visit_reason = self.ai_generator.generate_visit_reason(self.patient_data, [])
            provider_info = self.ai_generator.generate_provider_info(self.patient_data)

        duration = "30 minutes"
        visit_date = datetime.now().strftime('%Y-%m-%d')

        if language == "spanish":
            return f"""Detalles de la Visita:
📅 Fecha: {visit_date}
Motivo: {visit_reason}
Proveedor: {provider_info}
Duración: {duration}"""
        else:
            return f"""Visit Details:
📅 Date: {visit_date}
Reason: {visit_reason}
Provider: {provider_info}
Duration: {duration}"""


class ClinicalFindings:
    """Physical exam findings, vital signs, and test results."""

    def __init__(self, patient_data: Dict[str, Any]):
        self.patient_data = patient_data

    def generate(self, language: str = "english") -> str:
        """Generate clinical findings section."""
        # Mock vital signs - in real implementation, this would come from patient data
        vitals = {
            'blood_pressure': '120/80',
            'weight': '150 lbs',
            'height': '5\'8"',
            'temperature': '98.6°F',
            'pulse': '72',
            'respiration': '16',
            'oxygen_saturation': '98%'
        }

        findings = "Normal physical examination findings."

        if language == "spanish":
            return f"""Hallazgos Clínicos:
❤️ Presión arterial: {vitals['blood_pressure']}
⚖️ Peso: {vitals['weight']}
📏 Altura: {vitals['height']}
🌡️ Temperatura: {vitals['temperature']}
💓 Pulso: {vitals['pulse']}
🫁 Respiración: {vitals['respiration']}
🩸 Saturación de oxígeno: {vitals['oxygen_saturation']}

Observaciones: {findings}"""
        else:
            return f"""Clinical Findings:
❤️ Blood Pressure: {vitals['blood_pressure']}
⚖️ Weight: {vitals['weight']}
📏 Height: {vitals['height']}
🌡️ Temperature: {vitals['temperature']}
💓 Pulse: {vitals['pulse']}
🫁 Respiration: {vitals['respiration']}
🩸 Oxygen Saturation: {vitals['oxygen_saturation']}

Observations: {findings}"""


class Diagnosis:
    """Diagnosis and clinical impression."""

    def __init__(self, patient_data: Dict[str, Any], ai_generator=None):
        self.patient_data = patient_data
        self.ai_generator = ai_generator

    def generate(self, language: str = "english") -> str:
        """Generate diagnosis section."""
        conditions = self.patient_data.get('conditions', [])

        if self.ai_generator:
            diagnosis_notes = self.ai_generator.generate_diagnosis_notes(
                self.patient_data, conditions, "General checkup"
            )
            primary_diagnosis = conditions[0] if conditions else "No acute conditions"
        else:
            primary_diagnosis = conditions[0] if conditions else "General health maintenance"
            diagnosis_notes = "Patient assessment completed. Continue current treatment plan."

        if language == "spanish":
            return f"""Diagnóstico:
Diagnóstico principal: {primary_diagnosis}
Notas clínicas: {diagnosis_notes}"""
        else:
            return f"""Diagnosis:
Primary Diagnosis: {primary_diagnosis}
Clinical Notes: {diagnosis_notes}"""


class TreatmentPlan:
    """Treatment plan including medications, procedures, and lifestyle recommendations."""

    def __init__(self, patient_data: Dict[str, Any], ai_generator=None):
        self.patient_data = patient_data
        self.ai_generator = ai_generator

    def generate(self, language: str = "english") -> str:
        """Generate treatment plan section."""
        conditions = self.patient_data.get('conditions', [])
        visit_reason = "General checkup"

        if self.ai_generator:
            procedures_treatments = self.ai_generator.generate_procedures_and_treatments(
                self.patient_data, conditions, visit_reason
            )
        else:
            procedures_treatments = "Procedures: Physical examination\nMedications: None\nLab Tests: None\nImaging: None"

        lifestyle = "Maintain healthy diet and regular exercise."

        if language == "spanish":
            return f"""Plan de Tratamiento:
{procedures_treatments}

Recomendaciones de estilo de vida: {lifestyle}"""
        else:
            return f"""Treatment Plan:
{procedures_treatments}

Lifestyle Recommendations: {lifestyle}"""


class FollowUpInstructions:
    """Follow-up care instructions and next steps."""

    def __init__(self, patient_data: Dict[str, Any], ai_generator=None):
        self.patient_data = patient_data
        self.ai_generator = ai_generator

    def generate(self, language: str = "english") -> str:
        """Generate follow-up instructions section."""
        conditions = self.patient_data.get('conditions', [])
        visit_reason = "General checkup"

        if self.ai_generator:
            follow_up = self.ai_generator.generate_follow_up_instructions(
                self.patient_data, conditions, "Standard treatment plan"
            )
        else:
            follow_up = "• Return to clinic if symptoms worsen\n• Continue current medications\n• Schedule next routine checkup"

        next_appointment = "Follow up in 3 months or as needed"

        if language == "spanish":
            return f"""Instrucciones de Seguimiento:
{follow_up}

Próxima cita: {next_appointment}"""
        else:
            return f"""Follow-up Instructions:
{follow_up}

Next Appointment: {next_appointment}"""


class MedicationList:
    """Current medications and allergies."""

    def __init__(self, patient_data: Dict[str, Any]):
        self.patient_data = patient_data

    def generate(self, language: str = "english") -> str:
        """Generate medication list section."""
        medications = self.patient_data.get('medications', [])
        allergies = self.patient_data.get('allergies', [])

        if not medications:
            medications = ["No current medications"]

        if not allergies:
            allergies = ["No known allergies"]

        med_list = "\n".join([f"• {med}" for med in medications])
        allergy_list = "\n".join([f"• {allergy}" for allergy in allergies])

        if language == "spanish":
            return f"""Lista de Medicamentos:
{med_list}

🚫 Alergias:
{allergy_list}"""
        else:
            return f"""💊 Medication List:
{med_list}

🚫 Allergies:
{allergy_list}"""


class ContactInformation:
    """Provider contact information and resources."""

    def __init__(self, patient_data: Dict[str, Any]):
        self.patient_data = patient_data

    def generate(self, language: str = "english") -> str:
        """Generate contact information section."""
        provider_name = "Primary Care Provider"
        clinic_phone = "(555) 123-4567"
        clinic_name = "HealthSense Clinic"

        if language == "spanish":
            return f"""📞 Información de Contacto:
Proveedor: {provider_name}
Clínica: {clinic_name}
Teléfono: {clinic_phone}

Para preguntas sobre su cuidado, llame a su proveedor.
Línea de enfermería: 1-800-HELP-NOW"""
        else:
            return f"""📞 Contact Information:
Provider: {provider_name}
Clinic: {clinic_name}
Phone: {clinic_phone}

For questions about your care, please call your provider.
Nurse line: 1-800-HELP-NOW"""


class AfterVisitSummaryBuilder:
    """Builder class to assemble After Visit Summary from modular components."""

    def __init__(self, patient_data: Dict[str, Any], ai_generator=None):
        self.patient_data = patient_data
        self.ai_generator = ai_generator
        self.components = {}

    def add_component(self, name: str, component_class):
        """Add a component to the summary."""
        # Only pass ai_generator to components that need it
        ai_components = [VisitDetails, Diagnosis, TreatmentPlan, FollowUpInstructions]
        if component_class in ai_components:
            self.components[name] = component_class(self.patient_data, self.ai_generator)
        else:
            self.components[name] = component_class(self.patient_data)

    def build_summary(self, language: str = "english") -> str:
        """Build the complete After Visit Summary."""
        sections = []

        # Add components in logical order
        component_order = [
            'header', 'visit_details', 'clinical_findings',
            'diagnosis', 'treatment_plan', 'follow_up',
            'medications', 'contact_info'
        ]

        for component_name in component_order:
            if component_name in self.components:
                sections.append(self.components[component_name].generate(language))

        return "\n\n".join(sections)


# Convenience function to create a standard After Visit Summary
def create_standard_after_visit_summary(patient_data: Dict[str, Any], ai_generator=None, language: str = "english") -> str:
    """Create a standard After Visit Summary using all available components."""

    builder = AfterVisitSummaryBuilder(patient_data, ai_generator)

    # Add all standard components
    builder.add_component('header', PatientHeader)
    builder.add_component('visit_details', VisitDetails)
    builder.add_component('clinical_findings', ClinicalFindings)
    builder.add_component('diagnosis', Diagnosis)
    builder.add_component('treatment_plan', TreatmentPlan)
    builder.add_component('follow_up', FollowUpInstructions)
    builder.add_component('medications', MedicationList)
    builder.add_component('contact_info', ContactInformation)

    return builder.build_summary(language)