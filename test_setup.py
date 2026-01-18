"""
Quick test script to verify Firecrawl and Supabase connections work
"""
import os
from dotenv import load_dotenv
from supabase import create_client
from firecrawl import FirecrawlApp

# Load environment variables
load_dotenv()

def test_supabase_connection():
    """Test if we can connect to Supabase"""
    print("Testing Supabase connection...")
    try:
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        if not supabase_url or not supabase_key:
            print("❌ SUPABASE_URL or SUPABASE_KEY not found in .env")
            return False
        
        supabase = create_client(supabase_url, supabase_key)
        
        # Try to query existing tables (will fail if no tables exist, which is expected)
        try:
            result = supabase.table("institutions").select("*").limit(1).execute()
            print(f"✅ Supabase connected! Found {len(result.data)} institutions")
            return True
        except Exception as e:
            if "relation" in str(e).lower() or "does not exist" in str(e).lower():
                print("✅ Supabase connected! (No tables created yet - this is expected)")
                return True
            else:
                print(f"❌ Supabase query error: {e}")
                return False
                
    except Exception as e:
        print(f"❌ Supabase connection failed: {e}")
        return False

def test_firecrawl_connection():
    """Test if we can use Firecrawl API"""
    print("\nTesting Firecrawl API...")
    try:
        api_key = os.getenv("FIRECRAWL_API_KEY")
        
        if not api_key:
            print("❌ FIRECRAWL_API_KEY not found in .env")
            return False
        
        app = FirecrawlApp(api_key=api_key)
        
        # Try to scrape a simple page (using correct method for newer version)
        print("Scraping test page (University of Toronto homepage)...")
        result = app.scrape("https://www.utoronto.ca", formats=['markdown'])
        
        # Check if result has markdown content (newer API returns object with markdown attribute)
        if hasattr(result, 'markdown') and result.markdown:
            content_preview = result.markdown[:200]
            print(f"✅ Firecrawl working! Scraped content preview:\n{content_preview}...")
            return True
        elif isinstance(result, dict) and 'markdown' in result:
            content_preview = result['markdown'][:200]
            print(f"✅ Firecrawl working! Scraped content preview:\n{content_preview}...")
            return True
        else:
            print(f"❌ Firecrawl returned unexpected format")
            return False
            
    except Exception as e:
        print(f"❌ Firecrawl API failed: {e}")
        return False

def test_openai_optional():
    """Check if OpenAI key is configured (optional)"""
    print("\nChecking OpenAI configuration (optional)...")
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key or api_key.strip() == "":
        print("ℹ️  OpenAI key not configured - vector embeddings will be skipped (this is fine)")
        return True
    else:
        print("✅ OpenAI key found - vector embeddings will be generated")
        return True

if __name__ == "__main__":
    print("=" * 60)
    print("Ontario Education Scraper - Setup Test")
    print("=" * 60)
    
    results = []
    results.append(("Supabase", test_supabase_connection()))
    results.append(("Firecrawl", test_firecrawl_connection()))
    results.append(("OpenAI (optional)", test_openai_optional()))
    
    print("\n" + "=" * 60)
    print("Test Summary:")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{name}: {status}")
    
    all_required_passed = results[0][1] and results[1][1]  # Supabase and Firecrawl
    
    if all_required_passed:
        print("\n🎉 All required services are working!")
        print("\nNext steps:")
        print("1. Set up database schema in Supabase (run SQL migration)")
        print("2. Create config/institutions.json with Ontario schools")
        print("3. Run the scraper")
    else:
        print("\n⚠️  Some required services failed. Please fix the issues above.")
