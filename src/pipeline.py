"""
Data Pipeline - Task 12
Orchestrates the complete scraping workflow
"""
from typing import List, Dict
from src.config_manager import ConfigurationManager
from src.logger import StructuredLogger
from src.scraper_service import ScraperService
from src.extractor import DataExtractor
from src.validator import Validator
from src.database import DatabaseLayer
from src.embedding_service import EmbeddingService


class DataPipeline:
    """Orchestrates the complete data pipeline"""
    
    def __init__(self, config: ConfigurationManager):
        """Initialize pipeline
        
        Args:
            config: Configuration manager instance
        """
        self.config = config
        self.logger = StructuredLogger()
        
        # Initialize services
        self.scraper = ScraperService(
            api_key=config.get_firecrawl_api_key(),
            logger=self.logger,
            request_delay_ms=config.get_request_delay(),
            request_timeout_ms=config.get_request_timeout()
        )
        
        self.extractor = DataExtractor()
        self.validator = Validator()
        
        self.database = DatabaseLayer(
            supabase_url=config.get_supabase_url(),
            supabase_key=config.get_supabase_key(),
            logger=self.logger
        )
        
        self.embedding_service = EmbeddingService(
            api_key=config.get_openai_api_key(),
            logger=self.logger
        )
        
        # Statistics
        self.stats = {
            'institutions_processed': 0,
            'programs_extracted': 0,
            'records_stored': 0,
            'errors': []
        }
    
    def run(self):
        """Run the complete pipeline"""
        self.logger.info("pipeline", "Starting Ontario Education Scraper")
        
        # Load institutions
        institutions_config = self.config.load_institutions_config()
        self.logger.info("pipeline", f"Loaded {len(institutions_config)} institutions to scrape")
        
        # Process each institution
        for inst_config in institutions_config:
            try:
                self._process_institution(inst_config)
            except Exception as e:
                self.logger.error("pipeline", f"Failed to process {inst_config['name']}", 
                                {"error": str(e)})
                self.stats['errors'].append({
                    'institution': inst_config['name'],
                    'error': str(e)
                })
        
        # Log summary
        self.logger.log_summary(
            institutions_processed=self.stats['institutions_processed'],
            programs_extracted=self.stats['programs_extracted'],
            records_stored=self.stats['records_stored'],
            errors_count=len(self.stats['errors'])
        )
        
        return self.stats
    
    def _process_institution(self, inst_config: Dict):
        """Process a single institution"""
        name = inst_config['name']
        url = inst_config['url']
        
        self.logger.log_scrape_start(name, url)
        
        # Crawl multiple pages from the institution
        try:
            pages = self.scraper.crawl_site(url, max_pages=50)
        except Exception as e:
            self.logger.log_scrape_error(name, str(e))
            raise
        
        # Combine all content for institution extraction
        combined_content = "\n\n".join([page['markdown'] for page in pages])
        
        # Extract institution from first page
        institution = self.extractor.extract_institution(pages[0]['markdown'], url)
        
        # Validate institution
        validation = self.validator.validate_institution(institution)
        if not validation.is_valid:
            for error in validation.errors:
                self.logger.log_validation_error("institution", error.field, 
                                                error.value, error.message)
            return
        
        # Store institution
        existing_id = self.database.institution_exists(institution.name)
        if existing_id:
            institution_id = existing_id
            self.logger.info("database", f"Institution already exists: {institution.name}")
        else:
            institution_id = self.database.insert_institution(institution)
            self.stats['records_stored'] += 1
            self.logger.info("database", f"Stored institution: {institution.name}")
        
        self.stats['institutions_processed'] += 1
        
        # Extract programs from all pages
        all_programs = []
        for page in pages:
            # Filter for engineering programs only
            programs = self.extractor.extract_programs(page['markdown'], institution.name, filter_keyword="engineering")
            all_programs.extend(programs)
        
        self.stats['programs_extracted'] += len(all_programs)
        
        # Deduplicate programs
        all_programs = self.validator.deduplicate_programs(all_programs)
        
        self.logger.info("extraction", f"Found {len(all_programs)} unique programs for {name}")
        
        # Process each program with its page content
        for program in all_programs:
            try:
                # Find the page that mentions this program most
                best_page_content = self._find_best_page_for_program(program.name, pages)
                self._process_program(program, institution_id, best_page_content)
            except Exception as e:
                self.logger.error("pipeline", f"Failed to process program {program.name}",
                                {"error": str(e)})
        
        self.logger.log_scrape_complete(name, len(all_programs))
    
    def _find_best_page_for_program(self, program_name: str, pages: List[Dict]) -> str:
        """Find the page with most mentions of the program"""
        best_content = pages[0]['markdown']
        max_mentions = 0
        
        for page in pages:
            mentions = page['markdown'].lower().count(program_name.lower())
            if mentions > max_mentions:
                max_mentions = mentions
                best_content = page['markdown']
        
        return best_content
    
    def _process_program(self, program, institution_id: str, content: str):
        """Process a single program"""
        # Validate program
        validation = self.validator.validate_program(program)
        if not validation.is_valid:
            for error in validation.errors:
                self.logger.log_validation_error("program", error.field,
                                                error.value, error.message)
            return
        
        # Generate embedding if enabled
        if program.description and self.embedding_service.is_enabled():
            embedding = self.embedding_service.generate_embedding(program.description)
            program.description_embedding = embedding
        
        # Store program
        existing_id = self.database.program_exists(program.name, institution_id)
        if existing_id:
            program_id = existing_id
        else:
            program_id = self.database.insert_program(program, institution_id)
            self.stats['records_stored'] += 1
        
        # Extract and store admission requirements
        requirements = self.extractor.extract_admission_requirements(content, program.name)
        if requirements:
            validation = self.validator.validate_admission_requirements(requirements)
            if validation.is_valid:
                try:
                    self.database.insert_admission_requirements(requirements, program_id)
                    self.stats['records_stored'] += 1
                except Exception as e:
                    # Might already exist, that's okay
                    pass
