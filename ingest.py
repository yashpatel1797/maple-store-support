from pathlib import Path
from embeddings import embed_document
from database import get_database

def read_policy() -> str:
    policy_path = (
        Path(__file__).resolve().parent
        / "data"
        / "policies"
        / "returns.md"
    )
    return policy_path.read_text(encoding="utf-8")

def split_policy(policy_text: str) -> list[str]:
    sections = policy_text.split("\n## ")
    chunks = []

    for section in sections[1:]:
        cleaned_section = section.strip()

        if cleaned_section:
            chunks.append(cleaned_section)

    return chunks

def build_records(chunks: list[str]) -> list[dict[str,str]]:
    records = []

    for number, chunk in enumerate(chunks, start = 1):
        record = {
            "chunk_id": f"returns-{number:03d}",
            "title": "Return Policy",
            "content": chunk,
        }
        records.append(record)

    return records

if __name__ == "__main__":
    policy_text = read_policy()
    chunks = split_policy(policy_text)
    records = build_records(chunks)

    database = get_database()

    for record in records:
        record["embedding"] = embed_document(record["content"])

        database.table("policy_chunks").upsert(
            record,
            on_conflict="chunk_id"
        ).execute()
        
        print(f"Saved: {record['chunk_id']}")