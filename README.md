# Company Policy Q&A Assistant

A REST API that answers employee questions using the supplied Kestrel Nova Ltd company policy documents. Every supported answer includes citations identifying the source document and section. When the documents do not contain the requested information, the assistant refuses to guess.

## Features

- Processes Markdown company policy documents.
- Extracts numbered policy sections and creates searchable text chunks.
- Retrieves relevant policy content using keyword-based scoring.
- Generates answers using predefined rules grounded in policy evidence.
- Provides citations with document IDs, section numbers, and supporting quotations.
- Refuses unsupported questions instead of inventing answers.
- Exposes the assistant through a FastAPI REST API.
- Validates incoming questions.

## Technologies

- Python
- FastAPI
- Pydantic
- Uvicorn

## Project Structure

```text
company-policy-assistant/
├── app/
│   ├── main.py
│   ├── ingest.py
│   ├── retriever.py
│   └── generator.py
├── data/
│   ├── policies/
│   └── processed/
├── evaluation/
│   ├── test_questions.json
│   ├── all_test_results.json
│   └── results.csv
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_PUBLIC_REPOSITORY_URL
cd company-policy-assistant
```

Replace `YOUR_PUBLIC_REPOSITORY_URL` with the actual repository URL after publishing.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Process the policy documents

```bash
python -m app.ingest
```

This processes the policy documents and generates the searchable policy index in `data/processed/`.

### 6. Start the API

```bash
python -m app.main
```

The service runs on port 8000 by default.

To use a different port in PowerShell:

```powershell
$env:PORT = "8001"
python -m app.main
```

## API Documentation

### Health Check

**Method:** GET

**Endpoint:** `/health`

Example:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok"
}
```

### Ask a Policy Question

**Method:** POST

**Endpoint:** `/ask`

**Content-Type:** `application/json`

Example request:

```json
{
  "question": "How many annual leave days do full-time employees receive after probation?"
}
```

Example response:

```json
{
  "question": "How many annual leave days do full-time employees receive after probation?",
  "answered": true,
  "answer": "Full-time employees receive 20 working days of paid annual leave per calendar year after completing probation.",
  "citations": [
    {
      "doc_id": "01_annual_leave_policy",
      "section": "3",
      "quote": "- Full-time employees receive **20 working days** of paid annual leave per calendar year after completing probation."
    }
  ]
}
```

If the supplied documents do not contain the requested information, the API returns:

```json
{
  "question": "Can I bring my dog to the office?",
  "answered": false,
  "answer": "The policy documents do not contain information about this.",
  "citations": []
}
```

Invalid questions return HTTP 422 with a JSON error response.

## Evaluation

The assistant was tested against all 15 questions in the available `evaluation/test_questions.json` file.

| Evaluation result | Count |
|---|---:|
| Correct answers | 12 |
| Correct refusals | 3 |
| Failures | 0 |
| Total questions | 15 |

The evaluation results are recorded in `evaluation/results.csv`.

The three correctly refused questions concerned pension contributions, bringing pets into the office, and employee stock-option vesting. These topics were not covered by the supplied policy documents.

## Limitations and Possible Improvements

- The current implementation uses keyword-based retrieval and predefined answer-generation rules rather than a generative language model.
- Keyword matching may not recognise every possible way an employee can phrase a question.
- Semantic search and embeddings could improve retrieval across different question phrasings.
- A future version could integrate a language model while retaining strict document-grounding and citation verification.
- Additional tests with paraphrased and ambiguous questions could improve reliability.

## Project Scope

This project demonstrates document processing, policy-based question answering, evidence retrieval, source citations, refusal handling, REST API development, and evaluation against a supplied company policy dataset.
