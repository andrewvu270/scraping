"""
Scrapy-based scraper for Ontario engineering programs
No API costs, no rate limits
"""
import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
import json
import re
from typing import List, Dict
from src.database import DatabaseLayer
from src.models import Institution, Program, InstitutionType, ProgramType
from src.logger import StructuredLogger
from src.config_manager import ConfigurationManager


class EngineeringSpider(scrapy.Spider):
    name = 'engineering'
    
    def __init__(self, config_path: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.config_manager = ConfigurationManager(config_path)
        self.structured_logger = StructuredLogger()
        self.db = DatabaseLayer(
            self.config_manager.get_supabase_url(),
            self.config_manager.get_supabase_key(),
            self.structured_logger
        )
        self.institutions_config = self.config_manager.load_institutions_config()
        self.start_urls = [inst['url'] for inst in self.institutions_config]
        self.url_to_institution = {inst['url']: inst for inst in self.institutions_config}
        
    def parse(self, response):
        """Parse engineering program listing page"""
        institution_config = self.url_to_institution.get(response.url)
        if not institution_config:
            return
            
        institution_name = institution_config['name']
        self.structured_logger.info("scraping", f"Scraping {institution_name}")
        
        # Store institution
        institution = Institution(
            name=institution_name,
            type=InstitutionType.UNIVERSITY,
            website_url=response.url
        )
        self.db.insert_institution(institution)
        
        # Extract programs from links
        programs = self._extract_programs(response, institution_name)
        
        # Store programs
        for program in programs:
            self.db.insert_program(program)
            
        self.structured_logger.info("scraping", f"Found {len(programs)} programs for {institution_name}")
        
    def _extract_programs(self, response, institution_name: str) -> List[Program]:
        """Extract engineering programs from page"""
        programs = []
        seen_names = set()
        
        # Skip keywords for filtering out junk
        skip_keywords = [
            'browse', 'search', 'filter', 'sort', 'view all', 'show all',
            'rankings', 'rating', 'compare', 'apply now', 'learn more',
            'contact', 'visit', 'tour', 'event', 'news', 'blog',
            'about', 'admission', 'tuition', 'scholarship', 'financial',
            'student life', 'campus', 'residence', 'housing',
            'faculty', 'staff', 'directory', 'department',
            'undergraduate', 'graduate', 'program', 'degree',
            'bachelor', 'master', 'phd', 'diploma', 'certificate',
            'co-op', 'internship', 'career', 'employment',
            'login', 'sign in', 'register', 'account',
            'home', 'back to', 'return to', 'go to',
            'next', 'previous', 'page', 'menu', 'navigation'
        ]
        
        # Find all links that might be programs
        for link in response.css('a'):
            text = link.css('::text').get()
            href = link.css('::attr(href)').get()
            
            if not text or not href:
                continue
                
            text = text.strip()
            
            # Skip if too short or too long
            if len(text) < 5 or len(text) > 100:
                continue
                
            # Skip if contains skip keywords
            if any(keyword in text.lower() for keyword in skip_keywords):
                continue
                
            # Must contain "engineering" or common engineering terms
            engineering_terms = [
                'engineering', 'engineer', 'eng.', 'b.eng', 'basc',
                'computer science', 'software', 'electrical', 'mechanical',
                'civil', 'chemical', 'biomedical', 'aerospace', 'industrial',
                'systems', 'architectural', 'environmental', 'materials',
                'mining', 'petroleum', 'nuclear', 'robotics', 'mechatronics'
            ]
            
            if not any(term in text.lower() for term in engineering_terms):
                continue
                
            # Skip duplicates
            if text.lower() in seen_names:
                continue
                
            seen_names.add(text.lower())
            
            # Create program
            program_url = response.urljoin(href) if href.startswith('/') else href
            
            program = Program(
                institution_name=institution_name,
                program_name=text,
                type=ProgramType.UNDERGRADUATE,
                program_url=program_url
            )
            programs.append(program)
            
        return programs


def run_scrapy_scraper(config_path: str):
    """Run the Scrapy scraper"""
    process = CrawlerProcess({
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'ROBOTSTXT_OBEY': True,
        'CONCURRENT_REQUESTS': 1,  # Be polite
        'DOWNLOAD_DELAY': 2,  # 2 seconds between requests
        'LOG_LEVEL': 'INFO',
    })
    
    process.crawl(EngineeringSpider, config_path=config_path)
    process.start()


if __name__ == '__main__':
    import sys
    config_path = sys.argv[1] if len(sys.argv) > 1 else 'config/all_ontario_engineering.json'
    
    print("=" * 60)
    print("Scrapy-based Ontario Engineering Scraper")
    print("=" * 60)
    print(f"Config: {config_path}")
    print("=" * 60)
    
    run_scrapy_scraper(config_path)
