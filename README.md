# Company Policy Q&A Assistant

**Kestrel Nova Ltd | Internal Policy Support**

A policy-based question-answering assistant that helps employees find information in company policy documents. It uses keyword-based retrieval and predefined answer rules to provide evidence-grounded answers with supporting citations. When the supplied documents do not contain the requested information, the assistant refuses to guess.

## Features

- Processes Markdown company policy documents.
- Extracts numbered policy sections and creates searchable text chunks.
- Retrieves relevant policy content using keyword-based scoring.
- Generates answers using predefined rules grounded in policy evidence.
- Provides citations containing document IDs, section numbers, and supporting quotations.
- Refuses unsupported questions instead of inventing answers.
- Exposes the assistant through a FastAPI REST API.
- Validates incoming questions, including empty questions and questions exceeding 1,000 characters.
- Includes a responsive web interface for employee questions.

## Technologies

- Python
- FastAPI
- Pydantic
- Uvicorn
- HTML
- CSS
- JavaScript

## Project Structure

```text
company-policy-assistant/
│
├── app/
│   ├── main.py
│   ├── ingest.py
│   ├── retriever.py
│   └── generator.py
│
├── data/
│   └── policies/
│       ├── 01_annual_leave_policy.md
│       ├── 02_sick_leave_policy.md
│       ├── 03_remote_and_hybrid_work_policy.md
│       ├── 04_business_travel_policy.md
│       ├── 05_expense_reimbursement_policy.md
│       ├── 06_it_equipment_and_security_policy.md
│       ├── 07_learning_and_development_policy.md
│       ├── 08_parental_leave_policy.md
│       ├── 09_code_of_conduct_gifts_policy.md
│       └── 10_working_hours_and_overtime_policy.md
│
├── evaluation/
│   ├── test_questions.json
│   ├── all_test_results.json
│   ├── results.json
│   ├── results.csv
│   └── run_evaluation.py
│
├── .env.example
├── .gitignore
├── index.html
├── requirements.txt
└── README.md
```

The processed policy index is generated in `data/processed/` when the ingestion script runs. This generated directory is excluded from Git.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ecstasy1/company-policy-assistant.git
cd company-policy-assistant
```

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

This processes the supplied policy documents and generates the searchable policy index in `data/processed/`.

### 6. Start the backend API

```bash
python -m app.main
```

The FastAPI service runs on port `8000` by default.

To use a different port in PowerShell:

```powershell
$env:PORT = "8001"
python -m app.main
```

### 7. Start the frontend

Open a second terminal in the project directory and activate the virtual environment if necessary.

Run:

```powershell
python -m http.server 5500 --bind 127.0.0.1
```

Open the following address in your browser:

```text
http://127.0.0.1:5500
```

The frontend communicates with the backend API at `http://127.0.0.1:8000`.

## API Documentation

### Health Check

**Method:** `GET`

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

**Method:** `POST`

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

### Unsupported Questions

When the supplied policy documents do not contain the requested information, the assistant returns a refusal.

Example request:

```json
{
  "question": "Can I bring my dog to the office?"
}
```

Example response:

```json
{
  "question": "Can I bring my dog to the office?",
  "answered": false,
  "answer": "The policy documents do not contain information about this.",
  "citations": []
}
```

### Input Validation

Questions must contain between 1 and 1,000 characters and cannot be empty or whitespace-only.

Invalid requests return HTTP 422 with a JSON error response.

## Evaluation

The assistant was evaluated against all 15 questions in the supplied evaluation dataset.

| Evaluation result | Count |
|---|---:|
| Correct answers | 12 |
| Correct refusals | 3 |
| Failures | 0 |
| **Total questions** | **15** |

The evaluation results are recorded in `evaluation/results.csv`, with detailed outputs also available in the evaluation JSON files.

The three correctly refused questions concerned pension contributions, bringing pets into the office, and employee stock-option vesting. These topics were not covered by the supplied policy documents.

## Limitations and Possible Improvements

The current implementation uses keyword-based retrieval and predefined answer-generation rules rather than a generative language model.

- Keyword matching may not recognise every possible way an employee can phrase a question.
- Semantic search and embeddings could improve retrieval across different question phrasings.
- A future version could integrate a language model while retaining strict document grounding and citation verification.
- Additional tests with paraphrased and ambiguous questions could improve reliability.

## Project Scope

This project demonstrates document processing, policy-based question answering, evidence retrieval, source citations, refusal handling, REST API development, frontend integration, input validation, and evaluation against a supplied company policy dataset.