"""Debug script to see what content Firecrawl is returning"""
import os
from dotenv import load_dotenv
from firecrawl import FirecrawlApp

load_dotenv()

firecrawl = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

# Test Waterloo programs page
print("Scraping Waterloo programs page...")
result = firecrawl.scrape("https://uwaterloo.ca/future-students/programs", formats=['markdown'])
content = result.markdown if hasattr(result, 'markdown') else result['markdown']

print(f"\nContent length: {len(content)} characters")
print("\n" + "="*60)
print("FIRST 2000 CHARACTERS:")
print("="*60)
print(content[:2000])

print("\n" + "="*60)
print("SEARCHING FOR PROGRAM PATTERNS:")
print("="*60)

# Look for program mentions
import re

# Count different patterns
bachelor_count = len(re.findall(r'Bachelor', content, re.IGNORECASE))
master_count = len(re.findall(r'Master', content, re.IGNORECASE))
program_count = len(re.findall(r'Program', content, re.IGNORECASE))

print(f"'Bachelor' mentions: {bachelor_count}")
print(f"'Master' mentions: {master_count}")
print(f"'Program' mentions: {program_count}")

# Find all lines with "Bachelor"
print("\nLines containing 'Bachelor':")
for i, line in enumerate(content.split('\n')[:100]):  # First 100 lines
    if 'bachelor' in line.lower():
        print(f"  Line {i}: {line[:100]}")
