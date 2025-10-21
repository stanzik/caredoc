# Word Template Instructions for Patient Care Plan

## Template File: precaution_template.docx

Create a Word document with the following structure and merge fields:

### Header
```
PATIENT CARE PLAN / PLAN DE ATENCIÓN AL PACIENTE
```

### Patient Information Section
```
Patient Name: {{patient_name}}
Age: {{age}} years
Gender: {{gender}}
```

### Medical Conditions Section
```
CONDITIONS / CONDICIONES:
{{#conditions}}
• {{.}}
{{/conditions}}
```

### Precautions Section
```
PRECAUTIONS / PRECAUCIONES:
{{#precautions}}
• Action: {{action}}
  Frequency: {{frequency}}
{{/precautions}}
```

### Vaccinations Section
```
VACCINATIONS / VACUNACIONES:
{{#vaccinations}}
• {{name}} - Due: {{due}}
{{/vaccinations}}
```

### Screenings Section
```
SCREENINGS / EXÁMENES:
{{#screenings}}
• {{name}} - Due: {{due}}
{{/screenings}}
```

## How to Create the Template:

1. Open Microsoft Word
2. Create a new document
3. Add the structure above
4. For merge fields, use Word's Insert > Field feature or just type the {{field_name}} syntax
5. Save as "precaution_template.docx" in your project folder

## Merge Field Format:
- Simple fields: {{field_name}}
- Arrays: {{#array_name}} ... {{/array_name}}
- Array items: {{.}} for simple values, {{property_name}} for objects

The current script generates this exact data structure, so these field names will work perfectly.