"""
Validator - Task 8
Validates data before storage and handles deduplication
"""
from typing import List, Dict, Any
from dataclasses import dataclass
from src.models import Institution, Program, AdmissionRequirements


@dataclass
class ValidationError:
    """Validation error details"""
    field: str
    message: str
    value: Any


@dataclass
class ValidationResult:
    """Result of validation"""
    is_valid: bool
    errors: List[ValidationError]


class Validator:
    """Validates scraped data before storage"""
    
    def validate_institution(self, institution: Institution) -> ValidationResult:
        """Validate institution data
        
        Args:
            institution: Institution to validate
            
        Returns:
            ValidationResult with any errors found
        """
        errors = []
        
        # Validate name
        if not institution.name or not institution.name.strip():
            errors.append(ValidationError(
                field="name",
                message="Institution name cannot be empty",
                value=institution.name
            ))
        elif len(institution.name) > 200:
            errors.append(ValidationError(
                field="name",
                message="Institution name too long (max 200 characters)",
                value=institution.name
            ))
        
        # Validate URL
        if not institution.website_url or not institution.website_url.strip():
            errors.append(ValidationError(
                field="website_url",
                message="Website URL cannot be empty",
                value=institution.website_url
            ))
        elif not (institution.website_url.startswith('http://') or 
                 institution.website_url.startswith('https://')):
            errors.append(ValidationError(
                field="website_url",
                message="Website URL must start with http:// or https://",
                value=institution.website_url
            ))
        
        return ValidationResult(is_valid=len(errors) == 0, errors=errors)
    
    def validate_program(self, program: Program) -> ValidationResult:
        """Validate program data
        
        Args:
            program: Program to validate
            
        Returns:
            ValidationResult with any errors found
        """
        errors = []
        
        # Validate name
        if not program.name or not program.name.strip():
            errors.append(ValidationError(
                field="name",
                message="Program name cannot be empty",
                value=program.name
            ))
        elif len(program.name) > 300:
            errors.append(ValidationError(
                field="name",
                message="Program name too long (max 300 characters)",
                value=program.name
            ))
        
        return ValidationResult(is_valid=len(errors) == 0, errors=errors)
    
    def validate_admission_requirements(self, requirements: AdmissionRequirements) -> ValidationResult:
        """Validate admission requirements data
        
        Args:
            requirements: Admission requirements to validate
            
        Returns:
            ValidationResult with any errors found
        """
        errors = []
        
        # Validate GPA if present
        if requirements.minimum_gpa is not None:
            gpa = requirements.minimum_gpa
            scale = requirements.gpa_scale
            
            if scale == "4.0":
                if not (0.0 <= gpa <= 4.0):
                    errors.append(ValidationError(
                        field="minimum_gpa",
                        message="GPA must be between 0.0 and 4.0 for 4.0 scale",
                        value=gpa
                    ))
            elif scale == "100":
                if not (0 <= gpa <= 100):
                    errors.append(ValidationError(
                        field="minimum_gpa",
                        message="GPA must be between 0 and 100 for percentage scale",
                        value=gpa
                    ))
            else:
                # Unknown scale, just check it's positive
                if gpa < 0:
                    errors.append(ValidationError(
                        field="minimum_gpa",
                        message="GPA cannot be negative",
                        value=gpa
                    ))
        
        # Validate essay word count if present
        if requirements.essay_word_count is not None:
            if requirements.essay_word_count < 0:
                errors.append(ValidationError(
                    field="essay_word_count",
                    message="Essay word count cannot be negative",
                    value=requirements.essay_word_count
                ))
        
        return ValidationResult(is_valid=len(errors) == 0, errors=errors)
    
    def deduplicate_institutions(self, institutions: List[Institution]) -> List[Institution]:
        """Remove duplicate institutions by name
        
        Args:
            institutions: List of institutions
            
        Returns:
            List with duplicates removed (keeps first occurrence)
        """
        seen_names = set()
        unique = []
        
        for inst in institutions:
            if inst.name not in seen_names:
                seen_names.add(inst.name)
                unique.append(inst)
        
        return unique
    
    def deduplicate_programs(self, programs: List[Program]) -> List[Program]:
        """Remove duplicate programs by name + institution
        
        Args:
            programs: List of programs
            
        Returns:
            List with duplicates removed (keeps first occurrence)
        """
        seen_keys = set()
        unique = []
        
        for prog in programs:
            key = (prog.name, prog.institution_name)
            if key not in seen_keys:
                seen_keys.add(key)
                unique.append(prog)
        
        return unique
