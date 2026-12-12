from pathlib import Path
import json
import re
from collections import Counter
from math import log

PROJECT_DIR = Path(__file__).resolve().parent.parent
CHUNKS_FILE = PROJECT_DIR / "data" / "processed" / "policy_chunks.json"

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by",
    "can", "do", "does", "for", "from", "how", "i",
    "in", "is", "it", "of", "on", "or", "our",
    "please", "the", "their", "them", "there", "these",
    "they", "this", "to", "was", "we", "what", "when",
    "where", "which", "who", "why", "will", "with",
    "would", "you", "your", "company", "policy",
    "policies", "information", "get", "need", "much",
    "many", "am", "my", "me"
}


def tokenize(text):
    words = re.findall(r"\b[a-z0-9]+\b", text.lower())
    return [word for word in words if word not in STOP_WORDS]


def load_records():
    if not CHUNKS_FILE.exists():
        raise FileNotFoundError(
            "Policy chunks not found. Run python -m app.ingest first."
        )

    with CHUNKS_FILE.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError("The policy index has an invalid format.")

    return records


def get_policy_section(doc_id, section_number):
    records = load_records()

    matching = [
        record for record in records
        if record.get("doc_id") == doc_id
        and str(record.get("section")) == str(section_number)
    ]

    if not matching:
        return None

    matching.sort(key=lambda record: record.get("chunk_index", 0))

    first = matching[0]

    return {
        "doc_id": first["doc_id"],
        "source": first["source"],
        "section": str(first["section"]),
        "section_title": first.get("section_title", ""),
        "text": "\n".join(record["text"] for record in matching)
    }


def search_policies(question, top_k=10):
    records = load_records()

    if not records:
        return []

    question_words = set(tokenize(question))

    if not question_words:
        return []

    documents = [
        tokenize(record.get("text", ""))
        for record in records
    ]

    document_frequency = Counter()

    for words in documents:
        document_frequency.update(set(words))

    total_documents = len(documents)

    idf = {
        word: log(
            (total_documents + 1) / (frequency + 1)
        ) + 1
        for word, frequency in document_frequency.items()
    }

    results = []

    for record, words in zip(records, documents):
        counts = Counter(words)
        matched_words = question_words.intersection(counts)

        score = sum(
            (1 + log(counts[word])) * idf.get(word, 0)
            for word in matched_words
        )

        if score > 0:
            results.append({
                **record,
                "score": round(score, 4),
                "matched_terms": sorted(matched_words)
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


if __name__ == "__main__":
    question = input("Ask a company policy question: ")
    results = search_policies(question)

    if not results:
        print("No relevant policy sections were found.")
    else:
        for result in results:
            print(
                f"\nDocument: {result['doc_id']}"
                f"\nSection: {result['section']} "
                f"- {result['section_title']}"
                f"\nScore: {result['score']}"
            )
            print(result["text"])
            print("-" * 50)