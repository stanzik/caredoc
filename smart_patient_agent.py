"""
Smart Patient Analysis Agent

This module provides an AI-powered agent that analyzes patient data
and intelligently selects the most appropriate templates and models
for healthcare document generation.
"""

from typing import Dict, List, Any, Tuple, Optional
import random
from datetime import datetime, timedelta
from enum import Enum


class PriorityLevel(Enum):
    """Priority levels for patient care and document generation."""
    ROUTINE = "routine"
    URGENT = "urgent"
    CRITICAL = "critical"
    PREVENTIVE = "preventive"
    POSTOPERATIVE = "postoperative"


class TemplateType(Enum):
    """Available template types for document generation."""
    PEDIATRIC = "pediatric"
    ADULT_STANDARD = "adult_standard"
    ADULT_PREVENTIVE = "adult_preventive"
    POSTOPERATIVE = "postoperative"
    EMERGENCY = "emergency"
    SPECIALTY = "specialty"


class PatientAnalysisAgent:
    """
    AI-powered agent that analyzes patient data and selects optimal
    templates and models for healthcare document generation.
    """

    def __init__(self, ai_generator=None):
        self.ai_generator = ai_generator

    def analyze_patient(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform comprehensive analysis of patient data to determine
        optimal template selection and priority level.

        Args:
            patient_data: Complete patient record dictionary

        Returns:
            Analysis results with recommendations
        """
        # Build analysis components
        patient_profile = self._analyze_patient_profile(patient_data)
        medical_priority = self._assess_medical_priority(patient_data)
        template_recommendations = self._recommend_templates(patient_data)
        content_priorities = self._prioritize_content_sections(patient_data)
        risk_factors = self._identify_risk_factors(patient_data)
        care_pathway = self._determine_care_pathway(patient_data, medical_priority, risk_factors)

        analysis = {
            'patient_profile': patient_profile,
            'medical_priority': medical_priority,
            'template_recommendations': template_recommendations,
            'content_priorities': content_priorities,
            'risk_factors': risk_factors,
            'care_pathway': care_pathway
        }

        return analysis

    def _analyze_patient_profile(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze basic patient demographics and characteristics."""
        age = patient_data.get('age', 0)
        gender = patient_data.get('gender', 'Unknown')
        conditions = patient_data.get('conditions', [])

        # Age categorization
        if age < 2:
            age_group = 'infant'
            developmental_stage = 'critical_early_development'
        elif age < 5:
            age_group = 'toddler_preschool'
            developmental_stage = 'active_learning'
        elif age < 12:
            age_group = 'child'
            developmental_stage = 'school_age'
        elif age < 18:
            age_group = 'adolescent'
            developmental_stage = 'puberty_transition'
        elif age < 40:
            age_group = 'young_adult'
            developmental_stage = 'career_building'
        elif age < 65:
            age_group = 'middle_adult'
            developmental_stage = 'family_responsibilities'
        else:
            age_group = 'senior'
            developmental_stage = 'retirement_aging'

        # Medical complexity assessment
        medical_complexity = self._assess_medical_complexity(conditions)

        return {
            'age': age,
            'age_group': age_group,
            'developmental_stage': developmental_stage,
            'gender': gender,
            'medical_complexity': medical_complexity,
            'condition_count': len(conditions),
            'chronic_conditions': [c for c in conditions if self._is_chronic_condition(c)]
        }

    def _assess_medical_complexity(self, conditions: List[str]) -> str:
        """Assess the medical complexity based on conditions."""
        if not conditions:
            return 'low'

        chronic_count = sum(1 for c in conditions if self._is_chronic_condition(c))
        acute_count = len(conditions) - chronic_count

        if chronic_count >= 3 or acute_count >= 2:
            return 'high'
        elif chronic_count >= 1 or acute_count >= 1:
            return 'medium'
        else:
            return 'low'

    def _is_chronic_condition(self, condition: str) -> bool:
        """Determine if a condition is chronic."""
        chronic_keywords = [
            'chronic', 'hypertension', 'diabetes', 'asthma', 'arthritis',
            'depression', 'anxiety', 'migraine', 'fibromyalgia', 'obesity',
            'copd', 'heart disease', 'kidney disease', 'liver disease'
        ]
        return any(keyword.lower() in condition.lower() for keyword in chronic_keywords)

    def _assess_medical_priority(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assess the medical priority level for the patient."""
        age = patient_data.get('age', 0)
        conditions = patient_data.get('conditions', [])
        procedures = patient_data.get('procedures', [])

        # Check for emergency conditions
        emergency_indicators = [
            'chest pain', 'shortness of breath', 'severe bleeding',
            'stroke', 'heart attack', 'unconscious', 'seizure'
        ]

        has_emergency = any(any(indicator in cond.lower() for indicator in emergency_indicators)
                          for cond in conditions)

        if has_emergency:
            priority = PriorityLevel.CRITICAL
            urgency_score = 10
        elif self._has_recent_surgery(patient_data):
            priority = PriorityLevel.POSTOPERATIVE
            urgency_score = 8
        elif age < 2 or age > 75:
            priority = PriorityLevel.URGENT
            urgency_score = 7
        elif len([c for c in conditions if self._is_chronic_condition(c)]) >= 2:
            priority = PriorityLevel.URGENT
            urgency_score = 6
        elif age >= 40 and not self._has_recent_preventive_care(patient_data):
            priority = PriorityLevel.PREVENTIVE
            urgency_score = 4
        else:
            priority = PriorityLevel.ROUTINE
            urgency_score = 2

        return {
            'priority_level': priority.value,
            'urgency_score': urgency_score,
            'requires_immediate_attention': priority in [PriorityLevel.CRITICAL, PriorityLevel.URGENT],
            'follow_up_timeline': self._calculate_follow_up_timeline(priority, age)
        }

    def _has_recent_surgery(self, patient_data: Dict[str, Any]) -> bool:
        """Check if patient has had recent surgery."""
        procedures = patient_data.get('procedures', [])
        if not procedures:
            return False

        # Check for surgical procedures within last 6 months
        cutoff_date = datetime.now() - timedelta(days=180)
        for proc in procedures:
            if isinstance(proc, dict) and 'date' in proc:
                try:
                    proc_date = datetime.fromisoformat(proc['date'].replace('Z', '+00:00'))
                    if proc_date >= cutoff_date:
                        return True
                except:
                    continue
        return False

    def _has_recent_preventive_care(self, patient_data: Dict[str, Any]) -> bool:
        """Check if patient has had recent preventive care."""
        encounters = patient_data.get('encounters', [])
        if not encounters:
            return False

        # Check for preventive visits within last year
        cutoff_date = datetime.now() - timedelta(days=365)
        preventive_keywords = ['wellness', 'physical', 'checkup', 'preventive']

        for encounter in encounters:
            if isinstance(encounter, dict):
                desc = encounter.get('description', '').lower()
                if any(keyword in desc for keyword in preventive_keywords):
                    try:
                        encounter_date = datetime.fromisoformat(encounter.get('start', '').replace('Z', '+00:00'))
                        if encounter_date >= cutoff_date:
                            return True
                    except:
                        continue
        return False

    def _calculate_follow_up_timeline(self, priority: PriorityLevel, age: int) -> str:
        """Calculate appropriate follow-up timeline."""
        if priority == PriorityLevel.CRITICAL:
            return 'immediate'
        elif priority == PriorityLevel.URGENT:
            return 'within_24_hours'
        elif priority == PriorityLevel.POSTOPERATIVE:
            return 'within_1_week'
        elif age < 2:
            return 'within_1_week'
        elif age < 18:
            return 'within_1_month'
        elif age >= 65:
            return 'within_3_months'
        else:
            return 'within_6_months'

    def _recommend_templates(self, patient_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Recommend appropriate templates based on patient analysis."""
        age = patient_data.get('age', 0)
        priority = self._assess_medical_priority(patient_data)['priority_level']

        recommendations = []

        # Primary template recommendation
        if age < 18:
            primary_template = TemplateType.PEDIATRIC
            confidence = 0.95
        elif priority == PriorityLevel.POSTOPERATIVE.value:
            primary_template = TemplateType.POSTOPERATIVE
            confidence = 0.90
        elif priority == PriorityLevel.PREVENTIVE.value or age >= 40:
            primary_template = TemplateType.ADULT_PREVENTIVE
            confidence = 0.85
        elif priority in [PriorityLevel.CRITICAL.value, PriorityLevel.URGENT.value]:
            primary_template = TemplateType.EMERGENCY
            confidence = 0.95
        else:
            primary_template = TemplateType.ADULT_STANDARD
            confidence = 0.80

        recommendations.append({
            'template_type': primary_template.value,
            'confidence': confidence,
            'reason': self._get_template_reason(primary_template, patient_data),
            'is_primary': True
        })

        # Secondary recommendations
        if primary_template != TemplateType.PEDIATRIC and age < 18:
            recommendations.append({
                'template_type': TemplateType.PEDIATRIC.value,
                'confidence': 0.60,
                'reason': 'Patient is under 18, consider pediatric-specific content',
                'is_primary': False
            })

        if primary_template != TemplateType.ADULT_PREVENTIVE and age >= 40:
            recommendations.append({
                'template_type': TemplateType.ADULT_PREVENTIVE.value,
                'confidence': 0.70,
                'reason': 'Patient age suggests preventive care focus',
                'is_primary': False
            })

        return recommendations

    def _get_template_reason(self, template: TemplateType, patient_data: Dict[str, Any]) -> str:
        """Get the reason for recommending a specific template."""
        age = patient_data.get('age', 0)

        if template == TemplateType.PEDIATRIC:
            return f'Patient age {age} requires pediatric-specific care and development tracking'
        elif template == TemplateType.POSTOPERATIVE:
            return 'Recent surgical procedure detected, postoperative care template recommended'
        elif template == TemplateType.ADULT_PREVENTIVE:
            return f'Patient age {age} indicates need for preventive care and screening focus'
        elif template == TemplateType.EMERGENCY:
            return 'Medical priority assessment indicates emergency care requirements'
        elif template == TemplateType.ADULT_STANDARD:
            return 'Standard adult care template for routine health maintenance'
        else:
            return 'General healthcare template'

    def _prioritize_content_sections(self, patient_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Prioritize content sections based on patient needs."""
        age = patient_data.get('age', 0)
        conditions = patient_data.get('conditions', [])
        priority = self._assess_medical_priority(patient_data)['priority_level']

        sections = [
            {'name': 'patient_header', 'priority': 1, 'reason': 'Always required'},
            {'name': 'visit_details', 'priority': 1, 'reason': 'Essential visit information'},
            {'name': 'clinical_findings', 'priority': 2, 'reason': 'Current health status'},
        ]

        # Add condition-specific sections
        if conditions:
            sections.append({
                'name': 'diagnosis',
                'priority': 1 if priority in ['critical', 'urgent'] else 2,
                'reason': 'Active medical conditions require diagnosis documentation'
            })

        # Add age-specific sections
        if age < 18:
            sections.extend([
                {'name': 'developmental_milestones', 'priority': 2, 'reason': 'Pediatric development tracking'},
                {'name': 'parent_guidance', 'priority': 3, 'reason': 'Parental education and support'},
                {'name': 'vaccination_schedule', 'priority': 2, 'reason': 'Age-appropriate immunization tracking'}
            ])
        elif age >= 40:
            sections.extend([
                {'name': 'preventive_screenings', 'priority': 2, 'reason': 'Age-appropriate preventive care'},
                {'name': 'risk_assessment', 'priority': 3, 'reason': 'Chronic disease prevention'}
            ])

        # Add postoperative sections
        if priority == PriorityLevel.POSTOPERATIVE.value:
            sections.extend([
                {'name': 'wound_care', 'priority': 1, 'reason': 'Critical postoperative care'},
                {'name': 'pain_management', 'priority': 1, 'reason': 'Essential postoperative care'},
                {'name': 'activity_restrictions', 'priority': 2, 'reason': 'Recovery guidelines'}
            ])

        # Sort by priority (lower number = higher priority)
        sections.sort(key=lambda x: x['priority'])

        return sections

    def _identify_risk_factors(self, patient_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify patient risk factors that should influence care."""
        age = patient_data.get('age', 0)
        conditions = patient_data.get('conditions', [])
        medications = patient_data.get('medications', [])

        risk_factors = []

        # Age-related risks
        if age >= 65:
            risk_factors.append({
                'factor': 'advanced_age',
                'level': 'high',
                'implications': 'Increased fall risk, medication interactions, geriatric considerations'
            })

        if age < 2:
            risk_factors.append({
                'factor': 'infant_age',
                'level': 'high',
                'implications': 'Critical developmental period, vaccination timing, growth monitoring'
            })

        # Condition-related risks
        high_risk_conditions = ['diabetes', 'hypertension', 'heart disease', 'cancer', 'stroke']
        for condition in conditions:
            if any(risk in condition.lower() for risk in high_risk_conditions):
                risk_factors.append({
                    'factor': 'chronic_condition',
                    'level': 'high',
                    'condition': condition,
                    'implications': 'Requires specialized monitoring and management'
                })

        # Medication-related risks
        if len(medications) >= 5:
            risk_factors.append({
                'factor': 'polypharmacy',
                'level': 'medium',
                'implications': 'Increased risk of drug interactions and side effects'
            })

        return risk_factors

    def _determine_care_pathway(self, patient_data: Dict[str, Any], medical_priority: Dict[str, Any] = None, risk_factors: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Determine the optimal care pathway for the patient."""
        # Use provided analysis components or calculate them
        if medical_priority is None:
            medical_priority = self._assess_medical_priority(patient_data)
        if risk_factors is None:
            risk_factors = self._identify_risk_factors(patient_data)

        # Create a minimal analysis dict for coordination assessment
        analysis = {
            'risk_factors': risk_factors,
            'care_pathway': {
                'specialty_referrals': self._identify_specialty_needs(patient_data)
            }
        }

        pathway = {
            'primary_care_provider': self._recommend_provider_type(patient_data),
            'specialty_referrals': analysis['care_pathway']['specialty_referrals'],
            'care_coordination': self._assess_coordination_needs(analysis),
            'follow_up_schedule': medical_priority['follow_up_timeline'],
            'monitoring_requirements': self._determine_monitoring_needs(patient_data)
        }

        return pathway

    def _recommend_provider_type(self, patient_data: Dict[str, Any]) -> str:
        """Recommend the appropriate type of primary care provider."""
        age = patient_data.get('age', 0)
        conditions = patient_data.get('conditions', [])

        if age < 18:
            return 'pediatrician'
        elif age >= 65 or len([c for c in conditions if self._is_chronic_condition(c)]) >= 2:
            return 'geriatrician' if age >= 65 else 'internal_medicine'
        else:
            return 'family_medicine'

    def _identify_specialty_needs(self, patient_data: Dict[str, Any]) -> List[str]:
        """Identify if patient needs specialty referrals."""
        conditions = patient_data.get('conditions', [])
        specialties = []

        specialty_map = {
            'cardiology': ['heart', 'cardiac', 'hypertension', 'cholesterol'],
            'endocrinology': ['diabetes', 'thyroid', 'hormone'],
            'pulmonology': ['asthma', 'copd', 'lung'],
            'neurology': ['stroke', 'seizure', 'migraine', 'neurological'],
            'oncology': ['cancer', 'tumor', 'malignancy'],
            'psychiatry': ['depression', 'anxiety', 'mental health'],
            'orthopedics': ['fracture', 'joint', 'bone'],
            'dermatology': ['skin', 'rash', 'dermatological']
        }

        for condition in conditions:
            condition_lower = condition.lower()
            for specialty, keywords in specialty_map.items():
                if any(keyword in condition_lower for keyword in keywords):
                    if specialty not in specialties:
                        specialties.append(specialty)

        return specialties

    def _assess_coordination_needs(self, analysis: Dict[str, Any]) -> str:
        """Assess if patient needs care coordination."""
        risk_factors = analysis.get('risk_factors', [])
        specialty_needs = analysis.get('care_pathway', {}).get('specialty_referrals', [])

        if len(risk_factors) >= 2 or len(specialty_needs) >= 2:
            return 'high_coordination_needed'
        elif len(risk_factors) >= 1 or len(specialty_needs) >= 1:
            return 'moderate_coordination_needed'
        else:
            return 'standard_care'

    def _determine_monitoring_needs(self, patient_data: Dict[str, Any]) -> List[str]:
        """Determine what monitoring is needed for the patient."""
        age = patient_data.get('age', 0)
        conditions = patient_data.get('conditions', [])
        monitoring = []

        # Age-based monitoring
        if age < 2:
            monitoring.extend(['growth_parameters', 'developmental_milestones'])
        elif age < 18:
            monitoring.extend(['growth_velocity', 'pubertal_development'])
        elif age >= 65:
            monitoring.extend(['fall_risk_assessment', 'cognitive_screening'])

        # Condition-based monitoring
        if any('diabetes' in c.lower() for c in conditions):
            monitoring.extend(['blood_glucose', 'hba1c', 'foot_exams'])
        if any('hypertension' in c.lower() for c in conditions):
            monitoring.extend(['blood_pressure', 'cardiovascular_risk'])
        if any('asthma' in c.lower() for c in conditions):
            monitoring.extend(['peak_flow', 'symptom_control'])

        return list(set(monitoring))  # Remove duplicates

    def select_optimal_model(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main method to select the optimal model and configuration
        for document generation based on patient analysis.
        """
        analysis = self.analyze_patient(patient_data)

        # Select primary template
        primary_template = None
        for rec in analysis['template_recommendations']:
            if rec['is_primary']:
                primary_template = rec['template_type']
                break

        # Configure AI content generation based on patient needs
        ai_config = self._configure_ai_generation(analysis)

        # Determine document sections to include
        sections_to_include = [s['name'] for s in analysis['content_priorities'] if s['priority'] <= 3]

        return {
            'analysis': analysis,
            'selected_template': primary_template,
            'ai_configuration': ai_config,
            'document_sections': sections_to_include,
            'care_recommendations': analysis['care_pathway'],
            'confidence_score': self._calculate_confidence_score(analysis)
        }

    def _configure_ai_generation(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Configure AI content generation based on patient analysis."""
        priority = analysis['medical_priority']['priority_level']
        complexity = analysis['patient_profile']['medical_complexity']

        config = {
            'model': 'gpt-3.5-turbo',  # Default model
            'temperature': 0.7,  # Default creativity
            'max_tokens': 500,  # Default length
            'special_instructions': []
        }

        # Adjust based on priority
        if priority == PriorityLevel.CRITICAL.value:
            config['temperature'] = 0.3  # More conservative for critical cases
            config['special_instructions'].append('Focus on immediate safety concerns and emergency protocols')
        elif priority == PriorityLevel.POSTOPERATIVE.value:
            config['temperature'] = 0.4
            config['special_instructions'].append('Emphasize wound care, pain management, and recovery milestones')

        # Adjust based on complexity
        if complexity == 'high':
            config['max_tokens'] = 800  # More detailed for complex cases
            config['special_instructions'].append('Provide comprehensive care coordination guidance')
        elif complexity == 'low':
            config['max_tokens'] = 300  # Concise for simple cases

        # Age-specific instructions
        age_group = analysis['patient_profile']['age_group']
        if age_group in ['infant', 'toddler_preschool']:
            config['special_instructions'].append('Include developmental milestones and parental guidance')
        elif age_group == 'senior':
            config['special_instructions'].append('Address geriatric considerations and fall prevention')

        return config

    def _calculate_confidence_score(self, analysis: Dict[str, Any]) -> float:
        """Calculate overall confidence score for the recommendations."""
        base_score = 0.7  # Base confidence

        # Adjust based on data completeness
        if analysis['patient_profile']['condition_count'] > 0:
            base_score += 0.1
        if analysis['patient_profile']['age'] > 0:
            base_score += 0.1

        # Adjust based on analysis factors
        if len(analysis['risk_factors']) > 0:
            base_score += 0.05
        if len(analysis['template_recommendations']) > 1:
            base_score += 0.05

        return min(base_score, 0.95)  # Cap at 95%