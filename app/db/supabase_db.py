from supabase import create_client, Client
import os

SUPABASE_URL = "https://jximiaixyhttljsxehus.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imp4aW1pYWl4eWh0dGxqc3hlaHVzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTMzNTIzNjQsImV4cCI6MjA2ODkyODM2NH0.CxMejad5AB9R3aTn_I4kjxQdCeHewbjPb5_snChOWW8"

try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("Supabase client created successfully")
except Exception as e:
    print(f"Error creating Supabase client: {e}")
    exit(1)

