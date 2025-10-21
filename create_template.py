#!/usr/bin/env python3
"""
Script to create a Word template for patient care plans with merge fields.
This creates precaution_template.docx that can be used with Foxit API.
"""

from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE

def create_care_plan_template():
    # Create a new Document
    doc = Document()
    
    # Add title
    title = doc.add_heading('PATIENT CARE PLAN', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add subtitle in Spanish
    subtitle = doc.add_heading('PLAN DE ATENCIÓN AL PACIENTE', level=1)
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add spacing
    doc.add_paragraph()
    
    # Patient Information Section
    doc.add_heading('Patient Information / Información del Paciente', level=2)
    
    patient_info = doc.add_paragraph()
    patient_info.add_run('Patient Name / Nombre: ').bold = True
    patient_info.add_run('{{patient_name}}')
    
    age_info = doc.add_paragraph()
    age_info.add_run('Age / Edad: ').bold = True
    age_info.add_run('{{age}} years / años')
    
    gender_info = doc.add_paragraph()
    gender_info.add_run('Gender / Género: ').bold = True
    gender_info.add_run('{{gender}}')
    
    # Add spacing
    doc.add_paragraph()
    
    # Medical Conditions Section
    doc.add_heading('Medical Conditions / Condiciones Médicas', level=2)
    conditions_para = doc.add_paragraph()
    conditions_para.add_run('{{#conditions}}• {{.}}\n{{/conditions}}')
    
    # Add spacing
    doc.add_paragraph()
    
    # Precautions Section
    doc.add_heading('Recommended Precautions / Precauciones Recomendadas', level=2)
    precautions_para = doc.add_paragraph()
    precautions_para.add_run('{{#precautions}}• {{action}} - {{frequency}}\n{{/precautions}}')
    
    # Add spacing
    doc.add_paragraph()
    
    # Vaccinations Section
    doc.add_heading('Required Vaccinations / Vacunaciones Requeridas', level=2)
    vaccinations_para = doc.add_paragraph()
    vaccinations_para.add_run('{{#vaccinations}}• {{name}} - Due: {{due}}\n{{/vaccinations}}')
    
    # Add spacing
    doc.add_paragraph()
    
    # Screenings Section
    doc.add_heading('Health Screenings / Exámenes de Salud', level=2)
    screenings_para = doc.add_paragraph()
    screenings_para.add_run('{{#screenings}}• {{name}} - Due: {{due}}\n{{/screenings}}')
    
    # Add spacing
    doc.add_paragraph()
    doc.add_paragraph()
    
    # Footer
    footer = doc.add_paragraph()
    footer.add_run('Generated on: October 20, 2025').italic = True
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    
    # Save the document
    doc.save('precaution_template.docx')
    print("✅ Template created successfully: precaution_template.docx")
    
    # Print template structure for reference
    print("\n📋 Template Structure:")
    print("- Patient Information (name, age, gender)")
    print("- Medical Conditions (array)")
    print("- Precautions (array with action & frequency)")
    print("- Vaccinations (array with name & due date)")
    print("- Screenings (array with name & due date)")

if __name__ == "__main__":
    create_care_plan_template()