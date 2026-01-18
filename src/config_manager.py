"""
Configuration Manager - Task 2
Handles loading of environment variables and configuration files
"""
import os
import json
from typing import List, Dict, Optional
from dotenv import load_dotenv


class ConfigurationManager:
    """Manages configuration from environment variables and config files"""
    
    def __init__(self, config_file_path: str = "config/institutions.json"):
        """Initialize configuration manager
        
        Args:
            config_file_path: Path to institutions configuration file
        """
        load_dotenv()
        self.config_file_path = config_file_path
        self._institutions_config = None
    
    def get_firecrawl_api_key(self) -> str:
        """Get Firecrawl API key from environment"""
        key = os.getenv("FIRECRAWL_API_KEY")
        if not key:
            raise ValueError("FIRECRAWL_API_KEY not found in environment variables")
        return key
    
    def get_supabase_url(self) -> str:
        """Get Supabase URL from environment"""
        url = os.getenv("SUPABASE_URL")
        if not url:
            raise ValueError("SUPABASE_URL not found in environment variables")
        return url
    
    def get_supabase_key(self) -> str:
        """Get Supabase API key from environment"""
        key = os.getenv("SUPABASE_KEY")
        if not key:
            raise ValueError("SUPABASE_KEY not found in environment variables")
        return key
    
    def get_openai_api_key(self) -> Optional[str]:
        """Get OpenAI API key from environment (optional)"""
        key = os.getenv("OPENAI_API_KEY")
        return key if key and key.strip() else None
    
    def get_request_delay(self) -> int:
        """Get request delay in milliseconds (default: 1000ms)"""
        delay = os.getenv("REQUEST_DELAY_MS", "1000")
        try:
            return int(delay)
        except ValueError:
            return 1000
    
    def get_request_timeout(self) -> int:
        """Get request timeout in milliseconds (default: 30000ms)"""
        timeout = os.getenv("REQUEST_TIMEOUT_MS", "30000")
        try:
            return int(timeout)
        except ValueError:
            return 30000
    
    def get_max_retries(self) -> int:
        """Get maximum number of retries (default: 3)"""
        retries = os.getenv("MAX_RETRIES", "3")
        try:
            return int(retries)
        except ValueError:
            return 3
    
    def load_institutions_config(self) -> List[Dict[str, str]]:
        """Load institutions configuration from JSON file
        
        Returns:
            List of institution configurations with name, url, and programsPath
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            json.JSONDecodeError: If config file is invalid JSON
            ValueError: If config structure is invalid
        """
        if self._institutions_config is not None:
            return self._institutions_config
        
        if not os.path.exists(self.config_file_path):
            raise FileNotFoundError(f"Configuration file not found: {self.config_file_path}")
        
        with open(self.config_file_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        if not isinstance(config, dict) or 'institutions' not in config:
            raise ValueError("Invalid config structure: missing 'institutions' key")
        
        institutions = config['institutions']
        if not isinstance(institutions, list):
            raise ValueError("Invalid config structure: 'institutions' must be a list")
        
        # Validate each institution has required fields
        for inst in institutions:
            if not isinstance(inst, dict):
                raise ValueError("Invalid config: each institution must be a dict")
            if 'name' not in inst or 'url' not in inst:
                raise ValueError("Invalid config: each institution must have 'name' and 'url'")
        
        self._institutions_config = institutions
        return institutions
    
    def get_institution_urls(self) -> List[str]:
        """Get list of institution URLs from config
        
        Returns:
            List of institution URLs
        """
        institutions = self.load_institutions_config()
        return [inst['url'] for inst in institutions]
