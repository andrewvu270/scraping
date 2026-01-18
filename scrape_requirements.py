"""
Scrape admission requirements for existing programs
This script takes programs already in the database and scrapes their individual pages for requirements
"""
import os
import time
import re
from dotenv import load_dotenv
from supabase import create_client
from firecrawl import FirecrawlApp
from src.extractor import DataExtractor
from src.validator import Validator
from src.logger import StructuredLogger

load_dotenv()

# Initialize
logger = StructuredLogger()
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
firecrawl = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))
extractor = DataExtractor()
validator = Validator()

def construct_program_url(program_name: str, institution_name: str, base_url: str) -> str:
    """Construct URL for individual program page"""
    # Create slug from program name
    slug = program_name.lower()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[-\s]+', '-', slug)
    
    # Institution-specific URL patterns
    if 'waterloo' in institution_name.lower():
        return f"https://uwaterloo.ca/future-students/programs/{slug}"
    elif 'toronto' in institution_name.lower() and 'metropolitan' not in institution_name.lower():
        return f"https://future.utoronto.ca/undergraduate-programs/{slug}/"
    elif 'mcmaster' in institution_name.lower():
        return f"https://www.eng.mcmaster.ca/programs/{slug}"
    elif 'western' in institution_name.lower():
        return f"https://www.eng.uwo.ca/undergraduate/programs/{slug}.html"
    elif 'queen' in institution_name.lower():
        return f"https://engineering.queensu.ca/programs/{slug}"
    elif 'metropolitan' in institution_name.lower() or 'ryerson' in institution_name.lower():
        return f"https://www.torontomu.ca/programs/undergraduate/{slug}/"
    elif 'ottawa' in institution_name.lower():
        return f"https://engineering.uottawa.ca/undergraduate/{slug}"
    elif 'carleton' in institution_name.lower():
        return f"https://carleton.ca/engineering-design/{slug}/"
    elif 'guelph' in institution_name.lower():
        return f"https://www.uoguelph.ca/engineering/programs/{slug}"
    elif 'ontario tech' in institution_name.lower():
        return f"https://ontariotechu.ca/programs/engineering/{slug}.php"
    else:
        return base_url

def scrape_program_requirements(program_id: str, program_name: str, institution_name: str, program_url: str):
    """Scrape requirements for a single program"""
    try:
        # Use the actual program URL if available, otherwise construct one
        if not program_url or program_url.startswith('#'):
            logger.warning("scraping", f"No valid URL for {program_name}, skipping")
            return False
        
        logger.info("scraping", f"Scraping requirements for {program_name}", {
            "program": program_name,
            "institution": institution_name,
            "url": program_url
        })
        
        # Scrape the page
        result = firecrawl.scrape(program_url, formats=['markdown'])
        content = result.markdown if hasattr(result, 'markdown') else result['markdown']
        
        # Extract requirements
        requirements = extractor.extract_admission_requirements(content, program_name)
        
        if requirements:
            # Validate
            validation = validator.validate_admission_requirements(requirements)
            if validation.is_valid:
                # Check if requirements already exist
                existing = supabase.table("admission_requirements").select("id").eq("program_id", program_id).execute()
                
                if existing.data:
                    # Update existing
                    supabase.table("admission_requirements").update(requirements.to_dict(program_id)).eq("program_id", program_id).execute()
                    logger.info("database", f"Updated requirements for {program_name}")
                else:
                    # Insert new
                    supabase.table("admission_requirements").insert(requirements.to_dict(program_id)).execute()
                    logger.info("database", f"Inserted requirements for {program_name}")
                
                return True
            else:
                logger.warning("validation", f"Invalid requirements for {program_name}", {
                    "errors": [{"field": e.field, "message": e.message} for e in validation.errors]
                })
        else:
            logger.info("extraction", f"No requirements found for {program_name}")
        
        return False
        
    except Exception as e:
        logger.error("scraping", f"Failed to scrape {program_name}", {
            "error": str(e),
            "program": program_name
        })
        return False

def main():
    print("="*60)
    print("Scraping Admission Requirements for Engineering Programs")
    print("="*60)
    
    # Get all programs without requirements
    programs = supabase.table("programs").select("id, name, institution_id, institutions(name, website_url)").execute()
    
    print(f"\nFound {len(programs.data)} programs")
    
    # Filter programs that don't have requirements yet
    programs_to_scrape = []
    for prog in programs.data:
        existing_req = supabase.table("admission_requirements").select("id").eq("program_id", prog['id']).execute()
        if not existing_req.data:
            programs_to_scrape.append(prog)
    
    print(f"Programs without requirements: {len(programs_to_scrape)}")
    
    if not programs_to_scrape:
        print("\n✅ All programs already have requirements!")
        return
    
    # Ask for confirmation
    print(f"\nThis will scrape {len(programs_to_scrape)} program pages.")
    print(f"Estimated Firecrawl credits: {len(programs_to_scrape)}")
    response = input("\nContinue? (y/n): ")
    
    if response.lower() != 'y':
        print("Cancelled.")
        return
    
    # Scrape requirements
    success_count = 0
    failed_count = 0
    
    for i, prog in enumerate(programs_to_scrape, 1):
        print(f"\n[{i}/{len(programs_to_scrape)}] {prog['name']}...")
        
        institution = prog['institutions']
        success = scrape_program_requirements(
            prog['id'],
            prog['name'],
            institution['name'],
            institution['website_url']
        )
        
        if success:
            success_count += 1
        else:
            failed_count += 1
        
        # Rate limiting
        time.sleep(2)
    
    print("\n" + "="*60)
    print("SCRAPING COMPLETE")
    print("="*60)
    print(f"Successfully scraped: {success_count}")
    print(f"Failed: {failed_count}")
    print(f"\n✅ Check your database for updated requirements!")

if __name__ == "__main__":
    main()
