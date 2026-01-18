from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()
s = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

# Get all engineering programs
programs = s.table('programs').select('name, institutions(name)').execute()

print(f"\nTotal Engineering Programs: {len(programs.data)}\n")
print("="*60)

for prog in programs.data[:30]:
    inst_name = prog['institutions']['name'] if prog.get('institutions') else 'Unknown'
    print(f"{inst_name}: {prog['name']}")
