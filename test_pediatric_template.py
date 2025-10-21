#!/usr/bin/env python3
"""
Test script to verify the enhanced conditional template works correctly
for pediatric patients like Manuela, hiding empty sections and showing
only relevant content.
"""

from caredoc_ehr_app import CareDocEHR

def test_pediatric_template():
    """Test that Manuela gets pediatric-specific content and empty sections are hidden."""
    print("🧪 Testing Enhanced Conditional Template for Pediatric Patient")
    print("=" * 60)

    # Initialize the EHR system
    ehr = CareDocEHR()

    # Get Manuela's data (5-year-old pediatric patient)
    patient_id = 'd3f08bb8-e79f-4529-a37a-8aebdfbffe6a'  # Manuela Lozada
    data, template = ehr.generate_care_plan_data(patient_id, None, "english")

    print(f"👤 Patient: {data['patient_name']} (Age: {data['age']})")
    print(f"📄 Template: {template}")
    print()

    # Flatten the data for template
    flattened = ehr.flatten_data_for_template(data)

    print("📋 Template Field Analysis:")
    print("-" * 40)

    # Check pediatric sections (should be populated)
    print("👶 PEDIATRIC SECTIONS:")
    pediatric_fields = [
        'pediatric_info', 'developmental_milestones', 'nutrition_guidelines',
        'safety_recommendations', 'growth_tracking', 'parent_guidance'
    ]

    for field in pediatric_fields:
        value = flattened.get(field, '')
        status = "✅ POPULATED" if value and value.strip() else "❌ EMPTY"
        print(f"  {field}: {status}")
        if value and len(value) > 50:
            print(f"    Preview: {value[:50]}...")

    print()

    # Check postoperative sections (should be empty for Manuela)
    print("🏥 POSTOPERATIVE SECTIONS (should be empty):")
    postop_fields = [
        'postoperative_info', 'surgery_date', 'surgery_details',
        'wound_care_instructions', 'pain_management_instructions',
        'activity_restrictions', 'warning_signs', 'follow_up_schedule'
    ]

    for field in postop_fields:
        value = flattened.get(field, '')
        status = "❌ UNEXPECTED CONTENT" if value and value.strip() else "✅ CORRECTLY EMPTY"
        print(f"  {field}: {status}")

    print()

    # Check preventive care sections (should be empty for pediatric)
    print("🛡️ PREVENTIVE CARE SECTIONS (should be empty for pediatric):")
    preventive_fields = [
        'preventive_care_info', 'screening_recommendations',
        'lifestyle_recommendations', 'health_goals', 'vaccination_schedule'
    ]

    for field in preventive_fields:
        value = flattened.get(field, '')
        status = "❌ UNEXPECTED CONTENT" if value and value.strip() else "✅ CORRECTLY EMPTY"
        print(f"  {field}: {status}")

    print()

    # Check conditional sections (may or may not be populated)
    print("📋 CONDITIONAL SECTIONS:")
    conditional_fields = [
        ('precaution_1_action', 'precaution_1_frequency'),
        ('vaccination_1_name', 'vaccination_1_due'),
        ('screening_1_name', 'screening_1_due')
    ]

    for field_pair in conditional_fields:
        value1 = flattened.get(field_pair[0], '')
        value2 = flattened.get(field_pair[1], '') if len(field_pair) > 1 else ''
        status = "✅ HAS CONTENT" if (value1 and value1.strip()) else "⚪ NO CONTENT"
        print(f"  {field_pair[0]}: {status}")
        if value2:
            status2 = "✅ HAS CONTENT" if (value2 and value2.strip()) else "⚪ NO CONTENT"
            print(f"  {field_pair[1]}: {status2}")

    print()
    print("🎯 SUMMARY:")
    print("- Pediatric patient Manuela should show pediatric-specific sections")
    print("- Postoperative sections should be hidden (empty)")
    print("- Preventive care sections should be hidden for pediatric patients")
    print("- Conditional sections show only when data exists")
    print("- Sidebar appears only in header, not in main content")

    return flattened

if __name__ == "__main__":
    test_pediatric_template()