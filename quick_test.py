#!/usr/bin/env python
"""Quick test to insert one institution into Supabase"""
import sys
import os
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client
from firecrawl import FirecrawlApp

load_dotenv()

try:
    # Initialize
    print("Initializing...", file=sys.stderr)
    firecrawl = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))
    supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
    
    # Scrape
    print("Scraping U of T...", file=sys.stderr)
    result = firecrawl.scrape("https://www.utoronto.ca", formats=['markdown'])
    markdown = result.markdown if hasattr(result, 'markdown') else result['markdown']
    
    # Insert institution
    print("Inserting into database...", file=sys.stderr)
    data = {
        'name': 'University of Toronto',
        'type': 'university',
        'website_url': 'https://www.utoronto.ca',
        'scraped_at': datetime.now().isoformat()
    }
    
    # Check if exists
    existing = supabase.table("institutions").select("*").eq("name", data['name']).execute()
    if existing.data:
        print(f"Institution already exists: {data['name']}")
    else:
        result = supabase.table("institutions").insert(data).execute()
        print(f"SUCCESS! Inserted: {data['name']}")
        print(f"ID: {result.data[0]['id']}")
    
    # Count total
    count = supabase.table("institutions").select("*", count="exact").execute()
    print(f"Total institutions in database: {count.count}")
    
except Exception as e:
    print(f"ERROR: {e}", file=sys.stderr)
    import traceback
    traceback.print_exc()
    sys.exit(1)
