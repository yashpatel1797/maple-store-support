from database import get_database
from embeddings import embed_query

def search_policies(question: str):
    query_embedding = embed_query(question)
    database = get_database()

    response = database.rpc(
        "match_policy_chunks",
        {
            "query_embedding": query_embedding,
            "match_count": 3,
        },
    ).execute()

    return response.data

if __name__ == "__main__":
    results = search_policies("Can I return a gift card?")

    for result in results:
        print(f"Chunk: {result['chunk_id']}")
        print(f"Similarity: {result['similarity']:.3f}")
        print(result["content"])
        print()
