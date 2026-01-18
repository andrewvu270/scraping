"""Find all program links in the content"""
import os
import re
from dotenv import load_dotenv
from firecrawl import FirecrawlApp

load_dotenv()

firecrawl = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

print("Scraping Waterloo programs page...")
result = firecrawl.scrape("https://uwaterloo.ca/future-students/programs", formats=['markdown'])
content = result.markdown if hasattr(result, 'markdown') else result['markdown']

print("\n" + "="*60)
print("FINDING ALL PROGRAM LINKS:")
print("="*60)

# Find all markdown links that look like programs
link_pattern = r'\[([^\]]+)\]\(https://uwaterloo\.ca/future-students/programs/([^\)]+)\)'
matches = re.findall(link_pattern, content)

print(f"\nFound {len(matches)} program links:")
for i, (name, slug) in enumerate(matches[:30], 1):  # Show first 30
    print(f"{i}. {name}")

# Also look for any text that mentions specific programs
print("\n" + "="*60)
print("LOOKING FOR PROGRAM NAMES IN TEXT:")
print("="*60)

# Search for common program patterns
patterns = [
    r'(?:Bachelor|Master|Doctor)\s+of\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*',
    r'B\.?[A-Z][a-z]+\s+in\s+[A-Z][a-z]+',
]

for pattern in patterns:
    matches = re.findall(pattern, content)
    if matches:
        print(f"\nPattern '{pattern}':")
        for match in set(matches):
            print(f"  - {match}")
