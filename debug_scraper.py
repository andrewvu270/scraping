import os
from dotenv import load_dotenv

load_dotenv()

print("Step 1: Testing Firecrawl import...")
try:
    from firecrawl import FirecrawlApp
    print("✅ Firecrawl imported")
except Exception as e:
    print(f"❌ Firecrawl import failed: {e}")
    exit(1)

print("\nStep 2: Testing Supabase import...")
try:
    from supabase import create_client
    print("✅ Supabase imported")
except Exception as e:
    print(f"❌ Supabase import failed: {e}")
    exit(1)

print("\nStep 3: Initializing Firecrawl...")
try:
    firecrawl = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))
    print("✅ Firecrawl initialized")
except Exception as e:
    print(f"❌ Firecrawl init failed: {e}")
    exit(1)

print("\nStep 4: Initializing Supabase...")
try:
    supabase = create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_KEY")
    )
    print("✅ Supabase initialized")
except Exception as e:
    print(f"❌ Supabase init failed: {e}")
    exit(1)

print("\nStep 5: Testing Firecrawl scrape...")
try:
    result = firecrawl.scrape("https://www.utoronto.ca", formats=['markdown'])
    markdown = result.markdown if hasattr(result, 'markdown') else result['markdown']
    print(f"✅ Scraped {len(markdown)} characters")
    print(f"Preview: {markdown[:100]}...")
except Exception as e:
    print(f"❌ Scrape failed: {e}")
    exit(1)

print("\nStep 6: Testing Supabase query...")
try:
    result = supabase.table("institutions").select("*").limit(1).execute()
    print(f"✅ Supabase query successful - found {len(result.data)} rows")
except Exception as e:
    print(f"❌ Supabase query failed: {e}")
    exit(1)

print("\n🎉 All steps passed! Ready to run full scraper.")
