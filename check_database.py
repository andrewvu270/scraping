"""Check what data is currently in the Supabase database"""
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

print("=" * 60)
print("Database Contents")
print("=" * 60)

# Check institutions
print("\n📚 INSTITUTIONS:")
institutions = supabase.table("institutions").select("*").execute()
if institutions.data:
    for inst in institutions.data:
        print(f"  • {inst['name']} ({inst['type']})")
        print(f"    URL: {inst['website_url']}")
        print(f"    Scraped: {inst['scraped_at']}")
else:
    print("  (none)")

# Check programs
print(f"\n🎓 PROGRAMS:")
programs = supabase.table("programs").select("*, institutions(name)").execute()
if programs.data:
    for prog in programs.data:
        inst_name = prog['institutions']['name'] if prog.get('institutions') else 'Unknown'
        print(f"  • {prog['name']}")
        print(f"    Institution: {inst_name}")
        print(f"    Type: {prog['type']}")
        if prog.get('description'):
            print(f"    Description: {prog['description'][:100]}...")
else:
    print("  (none)")

# Check admission requirements
print(f"\n📋 ADMISSION REQUIREMENTS:")
requirements = supabase.table("admission_requirements").select("*, programs(name)").execute()
if requirements.data:
    for req in requirements.data:
        prog_name = req['programs']['name'] if req.get('programs') else 'Unknown'
        print(f"  • {prog_name}")
        if req.get('minimum_gpa'):
            print(f"    Min GPA: {req['minimum_gpa']} ({req.get('gpa_scale', 'N/A')} scale)")
        if req.get('essay_required'):
            print(f"    Essay: Required ({req.get('essay_word_count', 'N/A')} words)")
        if req.get('extracurriculars_required'):
            print(f"    Extracurriculars: Required")
else:
    print("  (none)")

# Summary
print("\n" + "=" * 60)
print("SUMMARY:")
print(f"  Institutions: {len(institutions.data)}")
print(f"  Programs: {len(programs.data)}")
print(f"  Admission Requirements: {len(requirements.data)}")
print("=" * 60)

if len(institutions.data) > 0:
    print("\n✅ Data successfully stored in Supabase!")
    print("\nNext steps:")
    print("1. Add more Ontario institutions to scrape")
    print("2. Build the full scraper with program extraction")
    print("3. Add admission requirements extraction")
else:
    print("\n⚠️  No data in database yet")
