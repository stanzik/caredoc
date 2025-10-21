#!/usr/bin/env python3
"""
Create a conditional template with icons that only shows sections with actual data.
Uses empty field detection to hide unused sections completely.
"""

from docx import Document

def create_conditional_template():
    """Create a template that conditionally shows sections based on data availability."""
    doc = Document()
    
    # Title - always shown
    title = doc.add_heading('🏥 PATIENT CARE PLAN', 0)
    title.alignment = 1  # Center
    
    subtitle = doc.add_heading('PLAN DE ATENCIÓN AL PACIENTE', level=1)
    subtitle.alignment = 1  # Center
    
    doc.add_paragraph()
    
    # Patient Information - always shown
    doc.add_heading('👤 Patient Information / Información del Paciente', level=2)
    doc.add_paragraph('Patient Name / Nombre: {{patient_name}}')
    doc.add_paragraph('Age / Edad: {{age}} years / años')
    doc.add_paragraph('Gender / Género: {{gender}}')
    
    doc.add_paragraph()
    
    # Medical Conditions - only show if not empty
    conditions_text = "{{conditions_text}}"
    if conditions_text and conditions_text.strip():
        doc.add_heading('🏥 Medical Conditions / Condiciones Médicas', level=2)
        doc.add_paragraph(conditions_text)
        doc.add_paragraph()
    
    # Precautions - conditional sections
    precaution_1 = "{{precaution_1_action}}"
    precaution_2 = "{{precaution_2_action}}"
    if (precaution_1 and precaution_1.strip()) or (precaution_2 and precaution_2.strip()):
        doc.add_heading('Recommended Precautions / Precauciones Recomendadas', level=2)
        
        # Only show precaution lines if they have data
        if precaution_1 and precaution_1.strip():
            precaution1_para = doc.add_paragraph()
            precaution1_para.add_run('• ' + precaution_1)
            precaution1_freq = "{{precaution_1_frequency}}"
            if precaution1_freq and precaution1_freq.strip():
                precaution1_para.add_run(' - ' + precaution1_freq)
        
        if precaution_2 and precaution_2.strip():
            precaution2_para = doc.add_paragraph()
            precaution2_para.add_run('• ' + precaution_2)
            precaution2_freq = "{{precaution_2_frequency}}"
            if precaution2_freq and precaution2_freq.strip():
                precaution2_para.add_run(' - ' + precaution2_freq)
        
        doc.add_paragraph()
    
    # Vaccinations - conditional sections
    vaccination_1 = "{{vaccination_1_name}}"
    vaccination_2 = "{{vaccination_2_name}}"
    if (vaccination_1 and vaccination_1.strip()) or (vaccination_2 and vaccination_2.strip()):
        doc.add_heading('💉 Required Vaccinations / Vacunaciones Requeridas', level=2)
        
        if vaccination_1 and vaccination_1.strip():
            vaccination1_para = doc.add_paragraph()
            vaccination1_para.add_run('• ' + vaccination_1)
            vaccination1_due = "{{vaccination_1_due}}"
            if vaccination1_due and vaccination1_due.strip():
                vaccination1_para.add_run(' - Due: ' + vaccination1_due)
        
        if vaccination_2 and vaccination_2.strip():
            vaccination2_para = doc.add_paragraph()
            vaccination2_para.add_run('• ' + vaccination_2)
            vaccination2_due = "{{vaccination_2_due}}"
            if vaccination2_due and vaccination2_due.strip():
                vaccination2_para.add_run(' - Due: ' + vaccination2_due)
        
        doc.add_paragraph()
    
    # Screenings - conditional sections  
    screening_1 = "{{screening_1_name}}"
    screening_2 = "{{screening_2_name}}"
    if (screening_1 and screening_1.strip()) or (screening_2 and screening_2.strip()):
        doc.add_heading('🩺 Health Screenings / Exámenes de Salud', level=2)
        
        if screening_1 and screening_1.strip():
            screening1_para = doc.add_paragraph()
            screening1_para.add_run('• ' + screening_1)
            screening1_due = "{{screening_1_due}}"
            if screening1_due and screening1_due.strip():
                screening1_para.add_run(' - Due: ' + screening1_due)
        
        if screening_2 and screening_2.strip():
            screening2_para = doc.add_paragraph()
            screening2_para.add_run('• ' + screening_2)
            screening2_due = "{{screening_2_due}}"
            if screening2_due and screening2_due.strip():
                screening2_para.add_run(' - Due: ' + screening2_due)
        
        doc.add_paragraph()
    
    # Footer
    footer = doc.add_paragraph()
    footer.add_run('Generated on: October 21, 2025').italic = True
    footer.alignment = 2  # Right
    
    doc.save('conditional_template.docx')
    print("✅ Conditional template created with icons: conditional_template.docx")
    print("📋 Template features:")
    print("   • Icons for each section (🏥, 👤, 💉, 🩺)")
    print("   • Completely hides unused sections")
    print("   • Only shows content when data exists")
    print("   • Clean, professional layout")

if __name__ == "__main__":
    create_conditional_template()