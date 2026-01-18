"""Clear all data from database to start fresh"""
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

print("Clearing database...")

# Delete in correct order (admission_requirements -> programs -> institutions)
supabase.table("admission_requirements").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
print("✅ Cleared admission_requirements")

supabase.table("programs").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
print("✅ Cleared programs")

supabase.table("institutions").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
print("✅ Cleared institutions")

print("\n✅ Database cleared! Ready for fresh scrape.")
