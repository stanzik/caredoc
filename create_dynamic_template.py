#!/usr/bin/env python3
"""
Create a dynamic template generator that only includes sections with actual data.
This eliminates all unused fields completely.
"""

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_dynamic_template(data):
    """
    Create a Word template dynamically based on available data.
    Only includes sections and fields that actually have content.
    """
    doc = Document()
    
    # Title - always shown
    title = doc.add_heading('PATIENT CARE PLAN', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    subtitle = doc.add_heading('PLAN DE ATENCIÓN AL PACIENTE', level=1)
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()
    
    # Patient Information - always shown
    doc.add_heading('Patient Information / Información del Paciente', level=2)
    doc.add_paragraph('Patient Name / Nombre: {{patient_name}}')
    doc.add_paragraph('Age / Edad: {{age}} years / años')
    doc.add_paragraph('Gender / Género: {{gender}}')
    
    doc.add_paragraph()
    
    # Medical Conditions - only if patient has conditions
    if data.get("conditions_text") and data["conditions_text"].strip():
        doc.add_heading('Medical Conditions / Condiciones Médicas', level=2)
        doc.add_paragraph('{{conditions_text}}')
        doc.add_paragraph()
    
    # Precautions - only if patient has precautions
    precautions_exist = any(key.startswith('precaution_') and data.get(key) for key in data.keys())
    if precautions_exist:
        doc.add_heading('Recommended Precautions / Precauciones Recomendadas', level=2)
        
        # Add precaution 1 if it exists
        if data.get('precaution_1_action'):
            doc.add_paragraph('• {{precaution_1_action}} - {{precaution_1_frequency}}')
            
        # Add precaution 2 if it exists
        if data.get('precaution_2_action'):
            doc.add_paragraph('• {{precaution_2_action}} - {{precaution_2_frequency}}')
        
        doc.add_paragraph()
    
    # Vaccinations - only if patient has vaccinations
    vaccinations_exist = any(key.startswith('vaccination_') and data.get(key) for key in data.keys())
    if vaccinations_exist:
        doc.add_heading('Required Vaccinations / Vacunaciones Requeridas', level=2)
        
        # Add vaccination 1 if it exists
        if data.get('vaccination_1_name'):
            doc.add_paragraph('• {{vaccination_1_name}} - Due: {{vaccination_1_due}}')
            
        # Add vaccination 2 if it exists  
        if data.get('vaccination_2_name'):
            doc.add_paragraph('• {{vaccination_2_name}} - Due: {{vaccination_2_due}}')
        
        doc.add_paragraph()
    
    # Screenings - only if patient has screenings
    screenings_exist = any(key.startswith('screening_') and data.get(key) for key in data.keys())
    if screenings_exist:
        doc.add_heading('Health Screenings / Exámenes de Salud', level=2)
        
        # Add screening 1 if it exists
        if data.get('screening_1_name'):
            doc.add_paragraph('• {{screening_1_name}} - Due: {{screening_1_due}}')
            
        # Add screening 2 if it exists
        if data.get('screening_2_name'):
            doc.add_paragraph('• {{screening_2_name}} - Due: {{screening_2_due}}')
        
        doc.add_paragraph()
    
    # Footer
    doc.add_paragraph()
    footer = doc.add_paragraph()
    footer.add_run('Generated on: October 20, 2025').italic = True
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    
    return doc

def save_dynamic_template(data, filename='dynamic_template.docx'):
    """Save the dynamically created template."""
    doc = create_dynamic_template(data)
    doc.save(filename)
    print(f"✅ Dynamic template created: {filename}")
    
    # Print what sections were included
    sections = []
    if data.get("conditions_text") and data["conditions_text"].strip():
        sections.append("Medical Conditions")
    if any(key.startswith('precaution_') and data.get(key) for key in data.keys()):
        sections.append("Precautions")
    if any(key.startswith('vaccination_') and data.get(key) for key in data.keys()):
        sections.append("Vaccinations")
    if any(key.startswith('screening_') and data.get(key) for key in data.keys()):
        sections.append("Screenings")
    
    print(f"📋 Included sections: {', '.join(sections)}")
    return filename

if __name__ == "__main__":
    # Test with sample data
    sample_data = {
        "patient_name": "José Eduardo181 Gómez206",
        "age": "36",
        "gender": "Hombre",
        "conditions_text": "",  # Empty - won't be included
        "precaution_1_action": "Mantener una dieta sana",
        "precaution_1_frequency": "Diario",
        "vaccination_1_name": "Vacuna antigripal",
        "vaccination_1_due": "Anual",
        "screening_1_name": "Control de la tensión arterial",
        "screening_1_due": "Anual"
    }
    
    save_dynamic_template(sample_data)