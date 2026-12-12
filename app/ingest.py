from pathlib import Path
import json
import re

PROJECT_DIR = Path(__file__).resolve().parent.parent
POLICIES_DIR = PROJECT_DIR / "data" / "policies"
DATABASE_DIR = PROJECT_DIR / "data" / "processed"
OUTPUT_FILE = DATABASE_DIR / "policy_chunks.json"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

SECTION_PATTERN = re.compile(r"^##\s+(\d+)\.\s+(.+?)\s*$")


def split_into_chunks(text):
    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))

        if end < len(text):
            boundary = text.rfind("\n", start, end)

            if boundary <= start:
                boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        next_start = max(start + 1, end - CHUNK_OVERLAP)
        start = next_start

    return chunks


def extract_sections(document_text):
    sections = []
    current_number = None
    current_title = None
    current_lines = []

    for line in document_text.splitlines():
        match = SECTION_PATTERN.match(line)

        if match:
            if current_number is not None:
                body = "\n".join(current_lines).strip()

                if body:
                    sections.append({
                        "section": current_number,
                        "section_title": current_title,
                        "text": body
                    })

            current_number = match.group(1)
            current_title = match.group(2)
            current_lines = []

        elif current_number is not None:
            current_lines.append(line)

    if current_number is not None:
        body = "\n".join(current_lines).strip()

        if body:
            sections.append({
                "section": current_number,
                "section_title": current_title,
                "text": body
            })

    return sections


def ingest_documents():
    if not POLICIES_DIR.exists():
        raise FileNotFoundError("Policy folder not found.")

    policy_files = sorted(POLICIES_DIR.glob("*.md"))

    if not policy_files:
        raise FileNotFoundError("No policy documents found.")

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    records = []

    for policy_file in policy_files:
        document_text = policy_file.read_text(encoding="utf-8")
        sections = extract_sections(document_text)

        if not sections:
            raise ValueError(
                f"No numbered policy sections found in {policy_file.name}."
            )

        for section_data in sections:
            chunks = split_into_chunks(section_data["text"])

            for index, chunk in enumerate(chunks):
                records.append({
                    "id": (
                        f"{policy_file.stem}_"
                        f"{section_data['section']}_{index}"
                    ),
                    "doc_id": policy_file.stem,
                    "source": policy_file.name,
                    "section": section_data["section"],
                    "section_title": section_data["section_title"],
                    "chunk_index": index,
                    "text": chunk
                })

    OUTPUT_FILE.write_text(
        json.dumps(records, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("Document processing completed.")
    print(f"Policy documents processed: {len(policy_files)}")
    print(f"Policy sections processed: {len({
        (r['doc_id'], r['section']) for r in records
    })}")
    print(f"Text chunks created: {len(records)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    ingest_documents()