#!/usr/bin/env python3
"""
Create a very simple template for testing Foxit merge fields.
"""

from docx import Document

def create_simple_test_template():
    """Create a very simple template to test basic merge functionality."""
    doc = Document()
    
    # Title
    title = doc.add_heading('TEST CARE PLAN', 0)
    
    # Simple text with placeholders - try different formats
    doc.add_paragraph('Patient: {{patient_name}}')
    doc.add_paragraph('Age: {{age}}')
    doc.add_paragraph('Gender: {{gender}}')
    doc.add_paragraph()
    
    # Also try without handlebars
    doc.add_paragraph('Alternate format:')
    doc.add_paragraph('Patient: [patient_name]')
    doc.add_paragraph('Age: [age]')  
    doc.add_paragraph('Gender: [gender]')
    doc.add_paragraph()
    
    # And try with $ prefix
    doc.add_paragraph('Dollar format:')
    doc.add_paragraph('Patient: $patient_name')
    doc.add_paragraph('Age: $age')
    doc.add_paragraph('Gender: $gender')
    
    doc.save('test_template.docx')
    print("✅ Simple test template created: test_template.docx")

if __name__ == "__main__":
    create_simple_test_template()