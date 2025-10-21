#!/usr/bin/env python3
"""
Simple script to run the HealthSense EHR application with demo data.
This automatically generates a care plan document without requiring user input.
"""

from caredoc_ehr_app import CareDocEHR

def main():
    print("🏥 HealthSense EHR Application - Auto Demo")
    print("=" * 50)

    # Initialize the EHR system
    ehr = CareDocEHR()

    # Get demo patients
    demo_patients = ehr.get_demo_patients()
    print(f"📋 Available demo patients: {len(demo_patients)}")

    # Select the first patient (pediatric example)
    patient_info = list(demo_patients.values())[0]
    patient_id = patient_info['id']

    print(f"👤 Selected patient: {patient_info['name']} (Age: {patient_info['age']})")
    print(f"📝 Description: {patient_info['description']}")
    print()

    # Generate care plan data
    print("🔄 Generating care plan data...")
    data, template = ehr.generate_care_plan_data(patient_id, None, 'english')

    if data:
        print("✅ Data generation successful")
        print(f"   Age: {data.get('age')} | Gender: {data.get('gender')}")
        print(f"   Conditions: {len(data.get('conditions', []))} found")
        print(f"   Medications: {len(data.get('medications', []))} active")
        print()

        # Generate PDF
        print("📄 Generating PDF document...")
        pdf_content = ehr.generate_pdf(data, 'english', 'care_plan', True)

        if pdf_content:
            print("✅ PDF generation successful!")
            print("🎉 Your enhanced conditional template document is ready!")
            print()
            print("📋 Document features:")
            print("   • Professional header with medical icon")
            print("   • Sidebar with quick reference information")
            print("   • Conditional sections based on patient type")
            print("   • Rich visual elements (emojis, formatting)")
            print("   • Pediatric-specific care sections")
            print("   • Bilingual support (English/Spanish)")
            print("   • Growth tracking table")
            print("   • Comprehensive visit summary")
        else:
            print("❌ PDF generation failed")
    else:
        print("❌ Data generation failed")

if __name__ == "__main__":
    main()