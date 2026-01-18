"""
Database Layer - Task 5
Manages Supabase connections and CRUD operations
"""
import time
from typing import Optional, Dict, Any
from functools import wraps
from supabase import create_client, Client
from src.models import Institution, Program, AdmissionRequirements
from src.logger import StructuredLogger


def retry_on_error(max_retries: int = 3):
    """Decorator to retry database operations with exponential backoff"""
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            last_error = None
            for attempt in range(max_retries):
                try:
                    return func(self, *args, **kwargs)
                except Exception as e:
                    last_error = e
                    if attempt < max_retries - 1:
                        wait_time = 2 ** attempt  # 1s, 2s, 4s
                        self.logger.warning("database", 
                            f"Retry attempt {attempt + 1}/{max_retries} after {wait_time}s",
                            {"error": str(e), "function": func.__name__})
                        time.sleep(wait_time)
                    else:
                        self.logger.error("database",
                            f"Max retries exceeded for {func.__name__}",
                            {"error": str(e)})
            raise last_error
        return wrapper
    return decorator


class DatabaseLayer:
    """Manages database operations with Supabase"""
    
    def __init__(self, supabase_url: str, supabase_key: str, logger: StructuredLogger):
        """Initialize database layer
        
        Args:
            supabase_url: Supabase project URL
            supabase_key: Supabase API key
            logger: Structured logger instance
        """
        self.client: Client = create_client(supabase_url, supabase_key)
        self.logger = logger
    
    @retry_on_error(max_retries=3)
    def insert_institution(self, institution: Institution) -> str:
        """Insert institution into database
        
        Args:
            institution: Institution to insert
            
        Returns:
            UUID of inserted institution
        """
        data = institution.to_dict()
        result = self.client.table("institutions").insert(data).execute()
        return result.data[0]['id']
    
    def institution_exists(self, name: str) -> Optional[str]:
        """Check if institution exists by name
        
        Args:
            name: Institution name
            
        Returns:
            Institution ID if exists, None otherwise
        """
        result = self.client.table("institutions").select("id").eq("name", name).execute()
        return result.data[0]['id'] if result.data else None
    
    @retry_on_error(max_retries=3)
    def insert_program(self, program: Program, institution_id: str) -> str:
        """Insert program into database
        
        Args:
            program: Program to insert
            institution_id: UUID of institution
            
        Returns:
            UUID of inserted program
        """
        data = program.to_dict(institution_id)
        result = self.client.table("programs").insert(data).execute()
        return result.data[0]['id']
    
    def program_exists(self, name: str, institution_id: str) -> Optional[str]:
        """Check if program exists by name and institution
        
        Args:
            name: Program name
            institution_id: Institution UUID
            
        Returns:
            Program ID if exists, None otherwise
        """
        result = (self.client.table("programs")
                 .select("id")
                 .eq("name", name)
                 .eq("institution_id", institution_id)
                 .execute())
        return result.data[0]['id'] if result.data else None
    
    @retry_on_error(max_retries=3)
    def insert_admission_requirements(self, requirements: AdmissionRequirements, 
                                     program_id: str) -> None:
        """Insert admission requirements into database
        
        Args:
            requirements: Admission requirements to insert
            program_id: UUID of program
        """
        data = requirements.to_dict(program_id)
        self.client.table("admission_requirements").insert(data).execute()
    
    def close(self):
        """Close database connection (Supabase client doesn't need explicit close)"""
        pass
