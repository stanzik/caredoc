#!/usr/bin/env python3
"""
Create a Word template with proper merge fields for Foxit API.
Using Word's native MERGEFIELD syntax instead of handlebars.
"""

from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.shared import qn
from docx.oxml import OxmlElement

def add_merge_field(paragraph, field_name):
    """Add a proper Word MERGEFIELD to a paragraph."""
    run = paragraph.add_run()
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    
    instrText = OxmlElement('w:instrText')
    instrText.text = f'MERGEFIELD {field_name}'
    
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    
    return run

def create_foxit_compatible_template():
    """Create a Word template compatible with Foxit API merge fields."""
    doc = Document()
    
    # Title
    title = doc.add_heading('PATIENT CARE PLAN', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    subtitle = doc.add_heading('PLAN DE ATENCIÓN AL PACIENTE', level=1)
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()
    
    # Patient Information
    doc.add_heading('Patient Information / Información del Paciente', level=2)
    
    # Patient Name
    name_para = doc.add_paragraph()
    name_para.add_run('Patient Name / Nombre: ').bold = True
    add_merge_field(name_para, 'patient_name')
    
    # Age  
    age_para = doc.add_paragraph()
    age_para.add_run('Age / Edad: ').bold = True
    add_merge_field(age_para, 'age')
    age_para.add_run(' years / años')
    
    # Gender
    gender_para = doc.add_paragraph()
    gender_para.add_run('Gender / Género: ').bold = True
    add_merge_field(gender_para, 'gender')
    
    doc.add_paragraph()
    
    # Medical Conditions
    doc.add_heading('Medical Conditions / Condiciones Médicas', level=2)
    conditions_para = doc.add_paragraph()
    conditions_para.add_run('• ')
    add_merge_field(conditions_para, 'conditions')
    
    doc.add_paragraph()
    
    # Precautions
    doc.add_heading('Recommended Precautions / Precauciones Recomendadas', level=2)
    precautions_para = doc.add_paragraph()
    precautions_para.add_run('• Action: ')
    add_merge_field(precautions_para, 'precautions_action')
    precautions_para.add_run(' - Frequency: ')
    add_merge_field(precautions_para, 'precautions_frequency')
    
    doc.add_paragraph()
    
    # Vaccinations
    doc.add_heading('Required Vaccinations / Vacunaciones Requeridas', level=2)
    vaccinations_para = doc.add_paragraph()
    vaccinations_para.add_run('• ')
    add_merge_field(vaccinations_para, 'vaccinations_name')
    vaccinations_para.add_run(' - Due: ')
    add_merge_field(vaccinations_para, 'vaccinations_due')
    
    doc.add_paragraph()
    
    # Screenings
    doc.add_heading('Health Screenings / Exámenes de Salud', level=2)
    screenings_para = doc.add_paragraph()
    screenings_para.add_run('• ')
    add_merge_field(screenings_para, 'screenings_name')
    screenings_para.add_run(' - Due: ')
    add_merge_field(screenings_para, 'screenings_due')
    
    doc.add_paragraph()
    doc.add_paragraph()
    
    # Footer
    footer = doc.add_paragraph()
    footer.add_run('Generated on: October 20, 2025').italic = True
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    
    # Save
    doc.save('precaution_template_v2.docx')
    print("✅ Foxit-compatible template created: precaution_template_v2.docx")
    print("\n📋 Template uses Word MERGEFIELD syntax")
    print("📋 Fields: patient_name, age, gender, conditions, precautions_action, precautions_frequency, vaccinations_name, vaccinations_due, screenings_name, screenings_due")

if __name__ == "__main__":
    create_foxit_compatible_template()