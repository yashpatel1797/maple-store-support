from supabase import Client, create_client
from config import supabase_secret_key, supabase_url

def get_database() -> Client:
    if not supabase_url or not supabase_secret_key:
        raise ValueError("Supabase settings are missing.")
    
    return create_client(supabase_url, supabase_secret_key)

if __name__ == "__main__":
    database = get_database()

    response = (
        database.table("policy_chunks")
        .select("chunk_id")
        .limit(1)
        .execute()
    )

    print("Supabase query succeeded.")
    print(response.data)