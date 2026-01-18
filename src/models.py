"""
Data Models - Task 7
Domain objects for institutions, programs, and admission requirements
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List


class InstitutionType(Enum):
    """Type of educational institution"""
    UNIVERSITY = "university"
    COLLEGE = "college"


class ProgramType(Enum):
    """Type of academic program"""
    UNDERGRADUATE = "undergraduate"
    GRADUATE = "graduate"
    DIPLOMA = "diploma"
    CERTIFICATE = "certificate"


@dataclass
class Institution:
    """Educational institution"""
    name: str
    type: InstitutionType
    website_url: str
    scraped_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        """Convert to dictionary for database insertion"""
        return {
            'name': self.name,
            'type': self.type.value,
            'website_url': self.website_url,
            'scraped_at': self.scraped_at.isoformat()
        }


@dataclass
class Program:
    """Academic program"""
    name: str
    type: ProgramType
    institution_name: str
    description: Optional[str] = None
    description_embedding: Optional[List[float]] = None
    program_url: Optional[str] = None  # Add URL field
    
    def to_dict(self, institution_id: str) -> dict:
        """Convert to dictionary for database insertion
        
        Args:
            institution_id: UUID of the institution this program belongs to
        """
        data = {
            'institution_id': institution_id,
            'name': self.name,
            'type': self.type.value,
            'description': self.description
        }
        
        # Only add program_url if it exists (optional field)
        if self.program_url:
            data['program_url'] = self.program_url
        
        if self.description_embedding:
            data['description_embedding'] = self.description_embedding
        
        return data


@dataclass
class AdmissionRequirements:
    """Admission requirements for a program"""
    program_name: str
    minimum_gpa: Optional[float] = None
    gpa_scale: Optional[str] = None  # "4.0" or "100"
    essay_required: bool = False
    essay_word_count: Optional[int] = None
    essay_topics: Optional[List[str]] = None
    extracurriculars_required: bool = False
    extracurricular_types: Optional[List[str]] = None
    prerequisite_courses: Optional[List[str]] = None
    standardized_tests: Optional[List[str]] = None
    
    def to_dict(self, program_id: str) -> dict:
        """Convert to dictionary for database insertion
        
        Args:
            program_id: UUID of the program these requirements belong to
        """
        return {
            'program_id': program_id,
            'minimum_gpa': self.minimum_gpa,
            'gpa_scale': self.gpa_scale,
            'essay_required': self.essay_required,
            'essay_word_count': self.essay_word_count,
            'essay_topics': self.essay_topics,
            'extracurriculars_required': self.extracurriculars_required,
            'extracurricular_types': self.extracurricular_types,
            'prerequisite_courses': self.prerequisite_courses,
            'standardized_tests': self.standardized_tests
        }
