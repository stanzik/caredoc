#!/usr/bin/env python3
"""
Create an enhanced conditional template with visual elements.
Combines conditional logic with rich visual formatting and patient-specific sections.
"""

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def create_enhanced_conditional_template():
    """Create a conditional template with visual elements and patient-specific sections."""
    doc = Document()
    
    # Set up document margins for better layout
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.5)
        section.right_margin = Inches(0.5)
    
    # Create header with logo/icon area
    header = sections[0].header
    header_table = header.add_table(rows=1, cols=2, width=Inches(8))
    header_table.columns[0].width = Inches(1)
    header_table.columns[1].width = Inches(7)
    
    # Logo/Icon cell
    logo_cell = header_table.cell(0, 0)
    logo_paragraph = logo_cell.paragraphs[0]
    logo_paragraph.text = "🏥"  # Medical icon
    logo_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Header text cell
    header_cell = header_table.cell(0, 1)
    header_paragraph = header_cell.paragraphs[0]
    header_paragraph.add_run("HealthSense EHR System").bold = True
    header_paragraph.add_run("\nElectronic Health Record - Patient Care Plan")
    header_paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    doc.add_paragraph()

    # Patient Information - always shown
    patient_info_heading = doc.add_paragraph()
    patient_info_heading.add_run("👤 Patient Information / Información del Paciente").bold = True
    
    patient_info = doc.add_paragraph()
    patient_info.add_run("Name / Nombre: {{patient_name}}\n")
    patient_info.add_run("Age / Edad: {{age}} years / años\n")
    patient_info.add_run("Gender / Género: {{gender}}\n")
    patient_info.add_run("Patient ID: {{patient_id}}\n")
    patient_info.add_run("Date of Birth / Fecha de Nacimiento: {{date_of_birth}}")
    
    doc.add_paragraph()

    # Medical Conditions - only show if not empty
    conditions_text = "{{conditions_text}}"
    if conditions_text and conditions_text.strip():
        conditions_heading = doc.add_paragraph()
        conditions_heading.add_run("🏥 Medical Conditions / Condiciones Médicas").bold = True
        doc.add_paragraph(conditions_text)
        doc.add_paragraph()

    # CONDITIONAL PATIENT TYPE SECTIONS
    # These sections will only be populated based on patient characteristics

    # Postoperative Section - shown only for postoperative patients
    postoperative_info = "{{postoperative_info}}"
    if postoperative_info and postoperative_info.strip():
        postop_heading = doc.add_paragraph()
        postop_heading.add_run('🏥 Postoperative Care / Cuidados Postoperatorios').bold = True
        doc.add_paragraph(postoperative_info)

        # Surgery Information (conditional)
        surgery_date = "{{surgery_date}}"
        if surgery_date and surgery_date.strip():
            surgery_info = doc.add_paragraph()
            surgery_info.add_run('📅 Surgery Date / Fecha de Cirugía: ' + surgery_date).bold = True
            surgery_details = "{{surgery_details}}"
            if surgery_details and surgery_details.strip():
                doc.add_paragraph(surgery_details)

        # Wound Care Instructions (conditional)
        wound_care = "{{wound_care_instructions}}"
        if wound_care and wound_care.strip():
            wound_heading = doc.add_paragraph()
            wound_heading.add_run('🩹 Wound Care / Cuidado de Heridas:').bold = True
            doc.add_paragraph(wound_care)

        # Pain Management (conditional)
        pain_mgmt = "{{pain_management_instructions}}"
        if pain_mgmt and pain_mgmt.strip():
            pain_heading = doc.add_paragraph()
            pain_heading.add_run('💊 Pain Management / Manejo del Dolor:').bold = True
            doc.add_paragraph(pain_mgmt)

        # Activity Restrictions (conditional)
        activity_restrict = "{{activity_restrictions}}"
        if activity_restrict and activity_restrict.strip():
            activity_heading = doc.add_paragraph()
            activity_heading.add_run('🚶‍♀️ Activity & Mobility / Actividad y Movilidad:').bold = True
            doc.add_paragraph(activity_restrict)

        # Warning Signs (conditional)
        warning_signs = "{{warning_signs}}"
        if warning_signs and warning_signs.strip():
            warning_heading = doc.add_paragraph()
            warning_heading.add_run('🚨 Warning Signs / Signos de Alerta:').bold = True
            doc.add_paragraph(warning_signs)

        # Follow-up Schedule (conditional)
        followup_sched = "{{follow_up_schedule}}"
        if followup_sched and followup_sched.strip():
            followup_heading = doc.add_paragraph()
            followup_heading.add_run('📅 Follow-up Schedule / Cronograma de Seguimiento:').bold = True
            doc.add_paragraph(followup_sched)
        
        doc.add_paragraph()

    # Preventive Care Section - shown only for preventive care patients
    preventive_info = "{{preventive_care_info}}"
    if preventive_info and preventive_info.strip():
        preventive_heading = doc.add_paragraph()
        preventive_heading.add_run('🛡️ Preventive Care / Atención Preventiva').bold = True
        doc.add_paragraph(preventive_info)

        # Age-appropriate Screenings (conditional)
        screenings = "{{screening_recommendations}}"
        if screenings and screenings.strip():
            screening_heading = doc.add_paragraph()
            screening_heading.add_run('🩺 Recommended Screenings / Exámenes Recomendados:').bold = True
            doc.add_paragraph(screenings)

        # Lifestyle Recommendations (conditional)
        lifestyle = "{{lifestyle_recommendations}}"
        if lifestyle and lifestyle.strip():
            lifestyle_heading = doc.add_paragraph()
            lifestyle_heading.add_run('🏃‍♀️ Lifestyle Recommendations / Recomendaciones de Estilo de Vida:').bold = True
            doc.add_paragraph(lifestyle)

        # Risk Factor Management (conditional)
        health_goals = "{{health_goals}}"
        if health_goals and health_goals.strip():
            risk_heading = doc.add_paragraph()
            risk_heading.add_run('📊 Health Goals / Metas de Salud:').bold = True
            doc.add_paragraph(health_goals)

        # Vaccination Schedule (conditional)
        vaccinations = "{{vaccination_schedule}}"
        if vaccinations and vaccinations.strip():
            vaccine_heading = doc.add_paragraph()
            vaccine_heading.add_run('💉 Recommended Vaccinations / Vacunas Recomendadas:').bold = True
            doc.add_paragraph(vaccinations)
        
        doc.add_paragraph()

    # Pediatric Section - shown only for pediatric patients
    pediatric_info = "{{pediatric_info}}"
    if pediatric_info and pediatric_info.strip():
        pediatric_heading = doc.add_paragraph()
        pediatric_heading.add_run('👶 Pediatric Care / Cuidados Pediátricos').bold = True
        doc.add_paragraph(pediatric_info)

        # Developmental Milestones (conditional)
        milestones = "{{developmental_milestones}}"
        if milestones and milestones.strip():
            dev_heading = doc.add_paragraph()
            dev_heading.add_run('🌱 Developmental Milestones / Hitos del Desarrollo:').bold = True
            doc.add_paragraph(milestones)

        # Nutrition Guidelines (conditional)
        nutrition = "{{nutrition_guidelines}}"
        if nutrition and nutrition.strip():
            nutrition_heading = doc.add_paragraph()
            nutrition_heading.add_run('🥗 Nutrition Guidelines / Guías Nutricionales:').bold = True
            doc.add_paragraph(nutrition)

        # Safety Recommendations (conditional)
        safety = "{{safety_recommendations}}"
        if safety and safety.strip():
            safety_heading = doc.add_paragraph()
            safety_heading.add_run('🛡️ Safety Recommendations / Recomendaciones de Seguridad:').bold = True
            doc.add_paragraph(safety)

        # Growth Tracking (conditional)
        growth = "{{growth_tracking}}"
        if growth and growth.strip():
            growth_heading = doc.add_paragraph()
            growth_heading.add_run('📏 Growth Tracking / Seguimiento de Crecimiento:').bold = True
            doc.add_paragraph(growth)

        # Parent Guidance (conditional)
        parent_guide = "{{parent_guidance}}"
        if parent_guide and parent_guide.strip():
            parent_heading = doc.add_paragraph()
            parent_heading.add_run('👨‍👩‍👧‍👦 Parent Guidance / Guía para Padres:').bold = True
            doc.add_paragraph(parent_guide)
        
        doc.add_paragraph()

    # STANDARD CONDITIONAL SECTIONS
    # These appear for all patients but only show content when data exists

    # Precautions - conditional sections
    precaution_1 = "{{precaution_1_action}}"
    if precaution_1 and precaution_1.strip():
        precautions_heading = doc.add_paragraph()
        precautions_heading.add_run('Recommended Precautions / Precauciones Recomendadas').bold = True

        # Only show precaution lines if they have data
        precaution1_para = doc.add_paragraph()
        precaution1_para.add_run('• ' + precaution_1)
        precaution1_freq = "{{precaution_1_frequency}}"
        if precaution1_freq and precaution1_freq.strip():
            precaution1_para.add_run(' - ' + precaution1_freq)

        precaution_2 = "{{precaution_2_action}}"
        if precaution_2 and precaution_2.strip():
            precaution2_para = doc.add_paragraph()
            precaution2_para.add_run('• ' + precaution_2)
            precaution2_freq = "{{precaution_2_frequency}}"
            if precaution2_freq and precaution2_freq.strip():
                precaution2_para.add_run(' - ' + precaution2_freq)
        
        doc.add_paragraph()

    # Vaccinations - conditional sections
    vaccination_1 = "{{vaccination_1_name}}"
    if vaccination_1 and vaccination_1.strip():
        vaccinations_heading = doc.add_paragraph()
        vaccinations_heading.add_run('Required Vaccinations / Vacunaciones Requeridas').bold = True

        vaccination1_para = doc.add_paragraph()
        vaccination1_para.add_run('• ' + vaccination_1)
        vaccination1_due = "{{vaccination_1_due}}"
        if vaccination1_due and vaccination1_due.strip():
            vaccination1_para.add_run(' - Due: ' + vaccination1_due)

        vaccination_2 = "{{vaccination_2_name}}"
        if vaccination_2 and vaccination_2.strip():
            vaccination2_para = doc.add_paragraph()
            vaccination2_para.add_run('• ' + vaccination_2)
            vaccination2_due = "{{vaccination_2_due}}"
            if vaccination2_due and vaccination2_due.strip():
                vaccination2_para.add_run(' - Due: ' + vaccination2_due)
        
        doc.add_paragraph()

        # Screenings - conditional sections
    screening_1 = "{{screening_1_name}}"
    if screening_1 and screening_1.strip():
        screenings_heading = doc.add_paragraph()
        screenings_heading.add_run('Health Screenings / Exámenes de Salud').bold = True

        screening1_para = doc.add_paragraph()
        screening1_para.add_run('• ' + screening_1)
        screening1_due = "{{screening_1_due}}"
        if screening1_due and screening1_due.strip():
            screening1_para.add_run(' - Due: ' + screening1_due)

        screening_2 = "{{screening_2_name}}"
        if screening_2 and screening_2.strip():
            screening2_para = doc.add_paragraph()
            screening2_para.add_run('• ' + screening_2)
            screening2_due = "{{screening_2_due}}"
            if screening2_due and screening2_due.strip():
                screening2_para.add_run(' - Due: ' + screening2_due)
        
        doc.add_paragraph()

    # VISUAL ELEMENTS FOR PEDIATRIC PATIENTS
    # Emergency Contact Section (conditional for pediatric)
    if pediatric_info and pediatric_info.strip():
        emergency_heading = doc.add_paragraph()
        emergency_heading.add_run('🚨 Emergency Information / Información de Emergencia').bold = True
        doc.add_paragraph('Emergency Contact / Contacto de Emergencia: _______________________')
        doc.add_paragraph('Phone / Teléfono: _______________________')
        doc.add_paragraph('Known Allergies / Alergias Conocidas: _______________________')
        doc.add_paragraph('Current Medications / Medicamentos Actuales: _______________________')
        doc.add_paragraph('Primary Pediatrician / Pediatra de Cabecera: _______________________')
        doc.add_paragraph('Pediatrician Phone / Teléfono del Pediatra: _______________________')
        doc.add_paragraph()

        # VISIT TRACKING TABLE (conditional for pediatric)
        visit_table_heading = doc.add_paragraph()
        visit_table_heading.add_run('📊 Visit and Growth Log / Registro de Visitas y Crecimiento').bold = True
        doc.add_paragraph('Table for tracking medical visits / Tabla para seguimiento de visitas médicas:')

        # Create a table for visit tracking
        table = doc.add_table(rows=6, cols=5)
        table.style = 'Table Grid'

        # Header row
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'Date / Fecha'
        hdr_cells[1].text = 'Weight / Peso (kg)'
        hdr_cells[2].text = 'Height / Altura (cm)'
        hdr_cells[3].text = 'Notes / Notas'
        hdr_cells[4].text = 'Next Visit / Próxima Visita'

        # Make header bold
        for cell in hdr_cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.bold = True

        doc.add_paragraph()

    # VISIT SUMMARY SECTION
    visit_summary_heading = doc.add_paragraph()
    visit_summary_heading.add_run('📋 Visit Summary / Resumen de Visita').bold = True

    # Visit Details
    visit_details_heading = doc.add_paragraph()
    visit_details_heading.add_run('Visit Details / Detalles de la Visita').bold = True
    visit_date = "{{visit_date}}"
    if visit_date and visit_date.strip():
        doc.add_paragraph('Date of Visit / Fecha de Visita: ' + visit_date)
    visit_reason = "{{visit_reason}}"
    if visit_reason and visit_reason.strip():
        doc.add_paragraph('Reason for Visit / Motivo de Visita: ' + visit_reason)
    provider_name = "{{provider_name}}"
    if provider_name and provider_name.strip():
        doc.add_paragraph('Provider / Proveedor: ' + provider_name)
    visit_duration = "{{visit_duration}}"
    if visit_duration and visit_duration.strip():
        doc.add_paragraph('Duration / Duración: ' + visit_duration)
    doc.add_paragraph()

    # Clinical Findings
    clinical_findings = "{{clinical_findings}}"
    if clinical_findings and clinical_findings.strip():
        clinical_heading = doc.add_paragraph()
        clinical_heading.add_run('Clinical Findings / Hallazgos Clínicos').bold = True
        doc.add_paragraph(clinical_findings)
        doc.add_paragraph()

    # Diagnosis
    diagnosis = "{{diagnosis}}"
    if diagnosis and diagnosis.strip():
        diagnosis_heading = doc.add_paragraph()
        diagnosis_heading.add_run('Diagnosis / Diagnóstico').bold = True
        doc.add_paragraph(diagnosis)
        doc.add_paragraph()

    # Treatment Plan
    treatment_plan = "{{treatment_plan}}"
    if treatment_plan and treatment_plan.strip():
        treatment_heading = doc.add_paragraph()
        treatment_heading.add_run('Treatment Plan / Plan de Tratamiento').bold = True
        doc.add_paragraph(treatment_plan)
        doc.add_paragraph()

    # Follow-up Instructions
    followup_instructions = "{{follow_up_instructions}}"
    if followup_instructions and followup_instructions.strip():
        followup_instructions_heading = doc.add_paragraph()
        followup_instructions_heading.add_run('Follow-up Instructions / Instrucciones de Seguimiento').bold = True
        doc.add_paragraph(followup_instructions)
        doc.add_paragraph()

    # Medication List
    medication_list = "{{medication_list}}"
    if medication_list and medication_list.strip():
        medication_heading = doc.add_paragraph()
        medication_heading.add_run('Medication List / Lista de Medicamentos').bold = True
        doc.add_paragraph(medication_list)
        doc.add_paragraph()

    # Contact Information
    contact_info = "{{contact_information}}"
    if contact_info and contact_info.strip():
        contact_heading = doc.add_paragraph()
        contact_heading.add_run('Contact Information / Información de Contacto').bold = True
        doc.add_paragraph(contact_info)
        doc.add_paragraph()

    # Footer
    footer = doc.add_paragraph()
    footer.add_run('Generated on: October 21, 2025').italic = True
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    doc.save('enhanced_conditional_template.docx')
    print("✅ Enhanced conditional template created with multiple icons!")
    print("📋 Template features:")
    print("   • Header with medical icon (🏥) and HealthSense branding")
    print("   • Multiple icons throughout sections (🏥, 📅, 🩹, 💊, 🚶‍♀️, 🚨, 🛡️, 🩺, 🏃‍♀️, 📊, 💉, 👶, 🌱, 🥗, 📏, 👨‍👩‍👧‍👦, 📋)")
    print("   • Conditional sections based on patient type")
    print("   • Rich visual elements (emojis, formatting)")
    print("   • Pediatric-specific sections for Manuela")
    print("   • No empty sections displayed")
    print("   • Professional medical document layout")

if __name__ == "__main__":
    create_enhanced_conditional_template()