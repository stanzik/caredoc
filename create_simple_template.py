#!/usr/bin/env python3
"""
Create a template that only uses simple text fields (no arrays).
Based on the finding that age and gender populated successfully.
"""

from docx import Document

def create_simple_populated_template():
    """Create a template with only simple fields that we know work."""
    doc = Document()
    
    # Title
    title = doc.add_heading('PATIENT CARE PLAN', 0)
    title.alignment = 1  # Center
    
    subtitle = doc.add_heading('PLAN DE ATENCIÓN AL PACIENTE', level=1)
    subtitle.alignment = 1  # Center
    
    doc.add_paragraph()
    
    # Patient Information (these should work)
    doc.add_heading('Patient Information / Información del Paciente', level=2)
    
    doc.add_paragraph('Patient Name / Nombre: {{patient_name}}')
    doc.add_paragraph('Age / Edad: {{age}} years / años')
    doc.add_paragraph('Gender / Género: {{gender}}')
    
    doc.add_paragraph()
    
    # Medical Conditions (flatten to single string)
    doc.add_heading('Medical Conditions / Condiciones Médicas', level=2)
    doc.add_paragraph('{{conditions_text}}')
    
    doc.add_paragraph()
    
    # Precautions (flatten to individual fields)
    doc.add_heading('Recommended Precautions / Precauciones Recomendadas', level=2)
    doc.add_paragraph('• {{precaution_1_action}} - {{precaution_1_frequency}}')
    doc.add_paragraph('• {{precaution_2_action}} - {{precaution_2_frequency}}')
    
    doc.add_paragraph()
    
    # Vaccinations (flatten to individual fields)
    doc.add_heading('Required Vaccinations / Vacunaciones Requeridas', level=2)
    doc.add_paragraph('• {{vaccination_1_name}} - Due: {{vaccination_1_due}}')
    doc.add_paragraph('• {{vaccination_2_name}} - Due: {{vaccination_2_due}}')
    
    doc.add_paragraph()
    
    # Screenings (flatten to individual fields)
    doc.add_heading('Health Screenings / Exámenes de Salud', level=2)
    doc.add_paragraph('• {{screening_1_name}} - Due: {{screening_1_due}}')
    doc.add_paragraph('• {{screening_2_name}} - Due: {{screening_2_due}}')
    
    doc.add_paragraph()
    doc.add_paragraph()
    
    # Footer
    footer = doc.add_paragraph()
    footer.add_run('Generated on: October 20, 2025').italic = True
    footer.alignment = 2  # Right
    
    doc.save('simple_working_template.docx')
    print("✅ Simple working template created: simple_working_template.docx")
    print("📋 Uses only simple {{field}} syntax - no arrays or complex structures")

if __name__ == "__main__":
    create_simple_populated_template()