import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_ANON_KEY = os.environ["SUPABASE_ANON_KEY"]

# Single shared client. We'll attach per-request JWT to the PostgREST layer when needed.
supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
