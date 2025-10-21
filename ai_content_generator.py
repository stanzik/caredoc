import os
import random
import openai
import requests
import base64
from io import BytesIO
from PIL import Image


class OpenAIContentGenerator:
    """OpenAI-powered content generator for healthcare templates."""

    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            print("Warning: OPENAI_API_KEY not found. Using mock content generation.")
            self.use_mock = True
        else:
            openai.api_key = self.api_key
            self.use_mock = False

    def generate_visit_reason(self, patient_data, conditions):
        """Generate a realistic reason for visit based on patient conditions."""
        if self.use_mock:
            return self._mock_visit_reason(patient_data, conditions)

        try:
            conditions_text = ', '.join(conditions) if conditions else 'general health check'
            age = patient_data.get('age', 30)

            prompt = f"""Generate a realistic medical visit reason for a {age}-year-old patient with these conditions: {conditions_text}.

Return only the visit reason as a brief, natural-sounding phrase (2-4 words). Examples:
- "Follow-up for hypertension"
- "Annual physical examination"
- "Acute bronchitis symptoms"
- "Diabetes management check" """

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=50,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return self._mock_visit_reason(patient_data, conditions)

    def generate_provider_info(self, patient_data):
        """Generate realistic provider information."""
        if self.use_mock:
            return self._mock_provider_info()

        try:
            age = patient_data.get('age', 30)
            gender = patient_data.get('gender', 'Unknown')

            prompt = f"""Generate realistic healthcare provider information for a {age}-year-old {gender} patient.

Return in this exact format:
Provider: [Full Name], [Credentials]
Specialty: [Medical Specialty]

Examples:
Provider: Dr. Sarah Johnson, MD
Specialty: Internal Medicine

Provider: Jennifer Martinez, NP
Specialty: Family Practice"""

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                temperature=0.8
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return self._mock_provider_info()

    def generate_procedures_and_treatments(self, patient_data, conditions, visit_reason):
        """Generate realistic procedures, medications, and treatments."""
        if self.use_mock:
            return self._mock_procedures_and_treatments(conditions)

        try:
            conditions_text = ', '.join(conditions) if conditions else 'general health'
            age = patient_data.get('age', 30)

            prompt = f"""For a {age}-year-old patient with {conditions_text} visiting for "{visit_reason}", generate realistic medical procedures and treatments.

Return in this exact format:
Procedures: [procedure1, procedure2]
Medications: [medication1, medication2]
Lab Tests: [test1, test2]
Imaging: [study1, study2]

Keep each list to 1-3 items. Use realistic medical terminology. If no procedures/tests needed, use "None"."""

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.6
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return self._mock_procedures_and_treatments(conditions)

    def generate_follow_up_instructions(self, patient_data, conditions, treatments):
        """Generate personalized follow-up instructions."""
        if self.use_mock:
            return self._mock_follow_up_instructions(conditions)

        try:
            conditions_text = ', '.join(conditions) if conditions else 'general health'
            age = patient_data.get('age', 30)

            prompt = f"""Generate personalized follow-up instructions for a {age}-year-old patient with {conditions_text} who received these treatments: {treatments}.

Return 3-5 specific, actionable follow-up instructions as bullet points. Focus on realistic medical advice."""

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0.5
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return self._mock_follow_up_instructions(conditions)

    def generate_diagnosis_notes(self, patient_data, conditions, visit_reason):
        """Generate clinical diagnosis and treatment notes."""
        if self.use_mock:
            return self._mock_diagnosis_notes(conditions)

        try:
            conditions_text = ', '.join(conditions) if conditions else 'no significant conditions'
            age = patient_data.get('age', 30)

            prompt = f"""Generate realistic clinical notes for a {age}-year-old patient presenting with "{visit_reason}" and diagnosed with {conditions_text}.

Write 2-3 sentences of professional clinical documentation covering assessment, plan, and patient education."""

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0.4
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return self._mock_diagnosis_notes(conditions)

    def generate_medical_image(self, image_type, patient_data, conditions=None):
        """
        Generate medical images using DALL-E based on patient data and image type.
        
        Args:
            image_type: Type of image to generate ('growth_chart', 'anatomy', 'medication', 'condition_diagram')
            patient_data: Dictionary with patient information
            conditions: List of patient conditions
            
        Returns:
            PIL Image object or None if generation fails
        """
        if self.use_mock:
            return self._mock_medical_image(image_type)
            
        try:
            age = patient_data.get('age', 30)
            gender = patient_data.get('gender', 'Unknown')
            conditions_text = ', '.join(conditions) if conditions else 'general health'
            
            # Create specific prompts for different image types
            prompts = {
                'growth_chart': f"Create a pediatric growth chart graph showing height and weight percentiles for a {age}-year-old {gender} child. Include percentile lines, current measurements plotted, and normal range shading. Medical chart style, clean and professional.",
                
                'anatomy': f"Create a simple anatomical diagram illustrating {conditions_text} in a {age}-year-old {gender} patient. Show relevant organs or body systems affected, use clear labels, medical illustration style.",
                
                'medication': f"Create an illustration showing proper medication administration for a {age}-year-old {gender} patient. Include dosage forms, administration methods, and safety reminders. Clear, educational style.",
                
                'condition_diagram': f"Create an educational diagram explaining {conditions_text} for a {age}-year-old {gender} patient. Show causes, symptoms, and treatment concepts visually. Medical education style, easy to understand."
            }
            
            prompt = prompts.get(image_type, f"Create a medical illustration related to {conditions_text} for healthcare education.")
            
            # Generate image using DALL-E
            response = openai.Image.create(
                prompt=prompt,
                n=1,
                size="512x512"  # Standard size for medical documents
            )
            
            # Download and return the image
            image_url = response['data'][0]['url']
            image_response = requests.get(image_url)
            
            if image_response.status_code == 200:
                image = Image.open(BytesIO(image_response.content))
                return image
            else:
                print(f"Failed to download generated image: {image_response.status_code}")
                return None
                
        except Exception as e:
            print(f"DALL-E API error: {e}")
            return self._mock_medical_image(image_type)
    
    def generate_growth_chart(self, patient_data, measurements=None):
        """
        Generate a customized growth chart for pediatric patients.
        
        Args:
            patient_data: Patient information dictionary
            measurements: Dictionary with height, weight, head_circumference measurements
            
        Returns:
            PIL Image object of growth chart
        """
        if self.use_mock:
            return self._mock_growth_chart(measurements)
            
        try:
            age = patient_data.get('age', 5)
            gender = patient_data.get('gender', 'Unknown')
            
            # Create detailed growth chart prompt with specific measurements
            prompt = f"""Create a pediatric growth chart for a {age}-year-old {gender} child showing:
- Height-for-age percentile curves (5th, 10th, 25th, 50th, 75th, 90th, 95th percentiles)
- Weight-for-age percentile curves  
- BMI-for-age curves
- Plot current measurements as data points on the curves
- Include normal range shading between 5th-95th percentiles
- Medical chart format with clear axis labels
- Include age markers from 0-18 years
- Professional pediatric growth chart appearance"""
            
            if measurements:
                height = measurements.get('height')
                weight = measurements.get('weight')
                bmi = measurements.get('bmi')
                
                measurement_text = ""
                if height:
                    measurement_text += f" Height: {height}cm"
                if weight:
                    measurement_text += f" Weight: {weight}kg"
                if bmi:
                    measurement_text += f" BMI: {bmi}"
                    
                if measurement_text:
                    prompt += f"\nPlot these current measurements at age {age}:{measurement_text}"
                    prompt += "\nShow the child's current position relative to percentile curves"
            
            response = openai.Image.create(
                prompt=prompt,
                n=1,
                size="512x512"
            )
            
            image_url = response['data'][0]['url']
            image_response = requests.get(image_url)
            
            if image_response.status_code == 200:
                return Image.open(BytesIO(image_response.content))
            return None
            
        except Exception as e:
            print(f"Growth chart generation error: {e}")
            return self._mock_growth_chart(measurements)
    
    def generate_anatomy_diagram(self, conditions, body_system=None):
        """
        Generate anatomical diagrams for specific conditions or body systems.
        
        Args:
            conditions: List of conditions to illustrate
            body_system: Specific body system to focus on
            
        Returns:
            PIL Image object of anatomy diagram
        """
        if self.use_mock:
            return self._mock_anatomy_diagram(conditions)
            
        try:
            conditions_text = ', '.join(conditions) if conditions else 'general anatomy'
            system_text = f" focusing on the {body_system} system" if body_system else ""
            
            # Create more specific prompts based on conditions
            condition_specific_prompts = {
                'diabetes': "Create an anatomical diagram of the pancreas and endocrine system showing insulin production and glucose regulation pathways. Highlight beta cells and blood sugar control mechanisms.",
                'hypertension': "Create a diagram of the cardiovascular system showing heart, arteries, and blood pressure regulation. Illustrate normal vs elevated blood pressure effects on vessels.",
                'asthma': "Create a respiratory system diagram showing lungs, bronchi, and airways. Highlight areas affected by asthma with bronchoconstriction and inflammation.",
                'obesity': "Create a diagram showing adipose tissue distribution, metabolic organs, and hormonal regulation of appetite and metabolism.",
                'depression': "Create a brain diagram showing areas involved in mood regulation, serotonin pathways, and limbic system structures.",
                'arthritis': "Create a joint diagram showing cartilage, synovial fluid, bone structure, and areas affected by arthritis with inflammation.",
                'cancer': "Create an anatomical diagram showing cell division, tumor growth, and affected organs with metastasis pathways."
            }
            
            # Check if any condition matches our specific prompts
            prompt = None
            for condition in conditions:
                condition_lower = condition.lower()
                for key in condition_specific_prompts:
                    if key in condition_lower:
                        prompt = condition_specific_prompts[key]
                        break
                if prompt:
                    break
            
            # Default prompt if no specific match
            if not prompt:
                prompt = f"""Create a clear anatomical diagram illustrating {conditions_text}{system_text}.
- Show relevant organs and structures affected by the condition
- Use medical illustration style with accurate proportions
- Include labels for key anatomical features and affected areas
- Highlight pathological changes or areas of concern
- Educational and easy to understand for patient education
- Professional medical diagram format with clean lines"""
            
            response = openai.Image.create(
                prompt=prompt,
                n=1,
                size="512x512"
            )
            
            image_url = response['data'][0]['url']
            image_response = requests.get(image_url)
            
            if image_response.status_code == 200:
                return Image.open(BytesIO(image_response.content))
            return None
            
        except Exception as e:
            print(f"Anatomy diagram generation error: {e}")
            return self._mock_anatomy_diagram(conditions)

    # Mock methods for fallback
    def _mock_visit_reason(self, patient_data, conditions):
        reasons = [
            "Annual physical examination",
            "Follow-up for chronic condition",
            "Acute symptoms evaluation",
            "Preventive health screening",
            "Medication management",
            "Chronic disease monitoring"
        ]
        return random.choice(reasons)

    def _mock_provider_info(self):
        providers = [
            "Provider: Dr. Sarah Johnson, MD\nSpecialty: Internal Medicine",
            "Provider: Jennifer Martinez, NP\nSpecialty: Family Practice",
            "Provider: Dr. Michael Chen, DO\nSpecialty: Family Medicine",
            "Provider: Dr. Emily Rodriguez, MD\nSpecialty: Primary Care"
        ]
        return random.choice(providers)

    def _mock_procedures_and_treatments(self, conditions):
        procedures = ["Physical examination", "Vital signs assessment", "None"]
        medications = ["Prescription medication", "Over-the-counter supplement", "None"]
        labs = ["Complete blood count", "Metabolic panel", "None"]
        imaging = ["Chest X-ray", "None", "Ultrasound"]

        return f"""Procedures: {random.choice(procedures)}
Medications: {random.choice(medications)}
Lab Tests: {random.choice(labs)}
Imaging: {random.choice(imaging)}"""

    def _mock_follow_up_instructions(self, conditions):
        instructions = [
            "• Take medications as prescribed\n• Return if symptoms worsen\n• Follow up in 2 weeks",
            "• Monitor symptoms daily\n• Keep follow-up appointment\n• Call if new symptoms develop",
            "• Rest and hydrate\n• Return for re-evaluation\n• Complete prescribed treatment"
        ]
        return random.choice(instructions)

    def _mock_diagnosis_notes(self, conditions):
        notes = [
            "Patient presents with stable chronic conditions. Treatment plan optimized. Patient educated on lifestyle modifications.",
            "Assessment reveals controlled conditions with good response to current therapy. Continue monitoring and follow-up as scheduled.",
            "Patient evaluated for acute concerns. Diagnosis confirmed. Treatment initiated with appropriate follow-up plan."
        ]
        return random.choice(notes)
    
    def _mock_medical_image(self, image_type):
        """Return a placeholder image when API is unavailable."""
        # Create a simple colored rectangle as placeholder
        img = Image.new('RGB', (512, 512), color=(200, 200, 200))
        return img
    
    def _mock_growth_chart(self, measurements=None):
        """Return a mock growth chart with percentile curves and data points."""
        from PIL import ImageDraw, ImageFont
        
        # Create image with light background
        img = Image.new('RGB', (512, 512), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        
        # Try to use default font, fallback to basic if not available
        try:
            font_small = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 12)
            font_medium = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 16)
        except:
            font_small = ImageFont.load_default()
            font_medium = ImageFont.load_default()
        
        # Chart dimensions
        margin = 60
        chart_width = 512 - 2 * margin
        chart_height = 512 - 2 * margin
        
        # Draw chart background and grid
        draw.rectangle([margin, margin, 512-margin, 512-margin], outline=(0,0,0), width=2)
        
        # Draw percentile curves (simplified representation)
        # Height percentiles (simulated curves)
        height_percentiles = {
            '95th': [(0, 120), (2, 140), (5, 160), (10, 175), (15, 185)],
            '50th': [(0, 100), (2, 120), (5, 140), (10, 155), (15, 165)],
            '5th': [(0, 80), (2, 100), (5, 120), (10, 135), (15, 145)]
        }
        
        # Weight percentiles
        weight_percentiles = {
            '95th': [(0, 25), (2, 35), (5, 45), (10, 55), (15, 65)],
            '50th': [(0, 15), (2, 25), (5, 35), (10, 45), (15, 55)],
            '5th': [(0, 8), (2, 15), (5, 25), (10, 35), (15, 45)]
        }
        
        # Function to scale points to chart coordinates
        def scale_point(age, value, max_age=18, max_value=200):
            x = margin + (age / max_age) * chart_width
            y = 512 - margin - (value / max_value) * chart_height
            return (x, y)
        
        # Draw height percentile curves (blue)
        for percentile, points in height_percentiles.items():
            scaled_points = [scale_point(age, height) for age, height in points]
            color = (100, 149, 237) if percentile == '50th' else (173, 216, 230)
            width = 3 if percentile == '50th' else 1
            for i in range(len(scaled_points) - 1):
                draw.line([scaled_points[i], scaled_points[i+1]], fill=color, width=width)
        
        # Draw weight percentile curves (green)
        for percentile, points in weight_percentiles.items():
            scaled_points = [scale_point(age, weight) for age, weight in points]
            color = (34, 139, 34) if percentile == '50th' else (144, 238, 144)
            width = 3 if percentile == '50th' else 1
            for i in range(len(scaled_points) - 1):
                draw.line([scaled_points[i], scaled_points[i+1]], fill=color, width=width)
        
        # Plot actual measurements if provided
        if measurements:
            age = 5  # Default age for plotting, could be passed in
            
            if 'height' in measurements:
                height = measurements['height']
                x, y = scale_point(age, height)
                draw.ellipse([x-5, y-5, x+5, y+5], fill=(255, 0, 0), outline=(0,0,0))
                draw.text((x+10, y-10), f"H: {height}cm", fill=(255,0,0), font=font_small)
            
            if 'weight' in measurements:
                weight = measurements['weight']
                x, y = scale_point(age, weight)
                draw.ellipse([x-5, y-5, x+5, y+5], fill=(0, 100, 0), outline=(0,0,0))
                draw.text((x+10, y-10), f"W: {weight}kg", fill=(0,100,0), font=font_small)
        
        # Add labels
        draw.text((margin, margin-30), "Pediatric Growth Chart", fill=(0,0,0), font=font_medium)
        draw.text((margin, 512-margin+10), "Age (years)", fill=(0,0,0), font=font_small)
        draw.text((margin-50, margin+chart_height//2), "Height/Weight", fill=(0,0,0), font=font_small)
        
        # Add legend
        legend_x = 512 - margin - 100
        legend_y = margin + 20
        draw.text((legend_x, legend_y), "Height", fill=(100,149,237), font=font_small)
        draw.text((legend_x, legend_y+20), "Weight", fill=(34,139,34), font=font_small)
        draw.text((legend_x, legend_y+40), "Measurements", fill=(255,0,0), font=font_small)
        
        return img
    
    def _mock_anatomy_diagram(self, conditions=None):
        """Return a mock anatomy diagram based on conditions."""
        from PIL import ImageDraw, ImageFont
        
        img = Image.new('RGB', (512, 512), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        
        # Try to use default font
        try:
            font_small = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 12)
            font_medium = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 16)
        except:
            font_small = ImageFont.load_default()
            font_medium = ImageFont.load_default()
        
        # Determine diagram type based on conditions
        diagram_type = "general"
        if conditions:
            conditions_text = ' '.join(conditions).lower()
            if 'diabetes' in conditions_text or 'pancreas' in conditions_text:
                diagram_type = "endocrine"
            elif 'asthma' in conditions_text or 'lung' in conditions_text or 'respiratory' in conditions_text:
                diagram_type = "respiratory"
            elif 'hypertension' in conditions_text or 'heart' in conditions_text or 'cardiovascular' in conditions_text:
                diagram_type = "cardiovascular"
            elif 'arthritis' in conditions_text or 'joint' in conditions_text:
                diagram_type = "musculoskeletal"
            elif 'depression' in conditions_text or 'brain' in conditions_text:
                diagram_type = "neurological"
        
        # Draw different diagrams based on type
        if diagram_type == "endocrine":
            # Pancreas and endocrine system
            draw.ellipse([200, 200, 312, 312], fill=(255, 200, 150), outline=(0,0,0), width=2)
            draw.text((230, 240), "Pancreas", fill=(0,0,0), font=font_medium)
            draw.text((230, 260), "Beta Cells", fill=(0,0,0), font=font_small)
            draw.text((200, 180), "Endocrine System", fill=(0,0,0), font=font_medium)
            
        elif diagram_type == "respiratory":
            # Lungs and airways
            draw.ellipse([150, 150, 250, 250], fill=(200, 255, 200), outline=(0,0,0), width=2)
            draw.ellipse([262, 150, 362, 250], fill=(200, 255, 200), outline=(0,0,0), width=2)
            draw.text((190, 190), "Left Lung", fill=(0,0,0), font=font_small)
            draw.text((290, 190), "Right Lung", fill=(0,0,0), font=font_small)
            draw.text((200, 120), "Respiratory System", fill=(0,0,0), font=font_medium)
            
        elif diagram_type == "cardiovascular":
            # Heart and vessels
            draw.ellipse([200, 200, 312, 312], fill=(255, 150, 150), outline=(0,0,0), width=2)
            draw.text((230, 240), "Heart", fill=(0,0,0), font=font_medium)
            # Draw blood vessels
            draw.line([256, 150, 256, 200], fill=(255, 0, 0), width=4)
            draw.line([256, 312, 256, 362], fill=(0, 0, 255), width=4)
            draw.text((200, 120), "Cardiovascular System", fill=(0,0,0), font=font_medium)
            
        elif diagram_type == "musculoskeletal":
            # Joint and bones
            draw.rectangle([200, 200, 312, 312], fill=(240, 240, 200), outline=(0,0,0), width=2)
            draw.text((230, 240), "Joint", fill=(0,0,0), font=font_medium)
            draw.text((220, 270), "Cartilage", fill=(0,0,0), font=font_small)
            draw.text((180, 120), "Musculoskeletal System", fill=(0,0,0), font=font_medium)
            
        elif diagram_type == "neurological":
            # Brain regions
            draw.ellipse([200, 180, 312, 280], fill=(200, 200, 255), outline=(0,0,0), width=2)
            draw.text((230, 220), "Brain", fill=(0,0,0), font=font_medium)
            draw.text((220, 240), "Limbic System", fill=(0,0,0), font=font_small)
            draw.text((200, 120), "Neurological System", fill=(0,0,0), font=font_medium)
            
        else:
            # General anatomy diagram
            draw.ellipse([200, 150, 312, 250], fill=(255, 200, 200), outline=(0,0,0), width=2)
            draw.ellipse([200, 262, 312, 362], fill=(200, 255, 200), outline=(0,0,0), width=2)
            draw.text((230, 190), "Organ A", fill=(0,0,0), font=font_small)
            draw.text((230, 300), "Organ B", fill=(0,0,0), font=font_small)
            draw.text((200, 120), "Anatomical Diagram", fill=(0,0,0), font=font_medium)
        
        # Add condition information if available
        if conditions:
            condition_text = ', '.join(conditions[:2])  # Show first 2 conditions
            if len(condition_text) > 30:
                condition_text = condition_text[:27] + "..."
            draw.text((150, 400), f"Conditions: {condition_text}", fill=(100,100,100), font=font_small)
        
        return img