print("Starting test...")
import os
from dotenv import load_dotenv
print("Imports successful")
load_dotenv()
print("Loaded .env")
print(f"Firecrawl key exists: {bool(os.getenv('FIRECRAWL_API_KEY'))}")
print(f"Supabase URL exists: {bool(os.getenv('SUPABASE_URL'))}")
