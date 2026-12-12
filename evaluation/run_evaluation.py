
import json
import urllib.request
import urllib.error
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent

QUESTIONS_FILE = PROJECT_DIR / "evaluation" / "test_questions.json"
RESULTS_FILE = PROJECT_DIR / "evaluation" / "results.json"

API_URL = "http://127.0.0.1:8000/ask"

FALLBACK = (
    "The provided company policies do not specify this information."
)


# These checks are based on the requirements of the 15 official questions
# and the facts contained in the supplied policy documents.
RUBRIC = {
    1: {
        "terms": ["20 working days", "probation"],
        "sources": ["01_annual_leave_policy.md"],
    },
    2: {
        "terms": ["5 unused days", "31 march"],
        "sources": ["01_annual_leave_policy.md"],
    },
    3: {
        "terms": ["2 consecutive working days"],
        "sources": ["02_sick_leave_policy.md"],
    },
    4: {
        "terms": ["tuesday", "thursday"],
        "sources": ["03_remote_and_hybrid_work_policy.md"],
    },
    5: {
        "terms": ["21 days"],
        "sources": ["04_business_travel_policy.md"],
    },
    6: {
        "terms": ["30 days"],
        "sources": ["05_expense_reimbursement_policy.md"],
    },
    7: {
        "terms": ["24 hours", "it support"],
        "sources": ["06_it_equipment_and_security_policy.md"],
    },
    8: {
        "terms": ["400,000"],
        "sources": ["07_learning_and_development_policy.md"],
    },
    9: {
        "terms": ["10 working days"],
        "sources": ["08_parental_leave_policy.md"],
    },
    10: {
        "terms": [
            "15,000",
            "5 working days",
            "compliance decides",
        ],
        "sources": ["09_code_of_conduct_gifts_policy.md"],
    },
    11: {
        "terms": [
            "70,000",
            "80,000",
            "above",
            "50,000",
            "line manager",
            "finance",
        ],
        "sources": [
            "04_business_travel_policy.md",
            "05_expense_reimbursement_policy.md",
        ],
    },
    12: {
        "terms": [
            "50%",
            "ngn 150,000",
            "basic daily rate",
        ],
        "sources": [
            "07_learning_and_development_policy.md",
            "01_annual_leave_policy.md",
        ],
    },
    13: {"refusal": True},
    14: {"refusal": True},
    15: {"refusal": True},
}


def ask_api(question):
    data = json.dumps(
        {"question": question}
    ).encode("utf-8")

    request = urllib.request.Request(
        API_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def evaluate_response(question_id, response):
    rubric = RUBRIC[question_id]

    answer = response.get("answer", "").lower()
    sources = response.get("sources", [])

    if rubric.get("refusal"):
        correct = (
            answer.strip() == FALLBACK.lower()
            and len(sources) == 0
        )

        return {
            "correct": correct,
            "classification": "correct_refusal" if correct else "incorrect",
            "missing_terms": [],
            "missing_sources": [],
        }

    required_terms = rubric["terms"]
    required_sources = rubric["sources"]

    missing_terms = [
        term for term in required_terms
        if term.lower() not in answer
    ]

    missing_sources = [
        source for source in required_sources
        if source not in sources
    ]

    correct = not missing_terms and not missing_sources

    return {
        "correct": correct,
        "classification": "correct_answer" if correct else "incorrect",
        "missing_terms": missing_terms,
        "missing_sources": missing_sources,
    }


def main():
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    results = []

    print("\nCOMPANY POLICY ASSISTANT")
    print("OFFICIAL 15-QUESTION EVALUATION")
    print("=" * 65)

    for item in questions:
        question_id = int(item["id"])
        question = item["question"]

        print(f"\nQuestion {question_id}: {question}")

        try:
            response = ask_api(question)

            answer = response.get("answer", "")
            sources = response.get("sources", [])

            assessment = evaluate_response(
                question_id,
                response
            )

            result = {
                "id": question_id,
                "question": question,
                "answer": answer,
                "sources": sources,
                "api_status": "success",
                **assessment,
            }

            print("Answer:", answer)
            print("Sources:", ", ".join(sources) or "None")
            print("Evaluation:", assessment["classification"])

            if assessment["missing_terms"]:
                print(
                    "Missing answer details:",
                    ", ".join(assessment["missing_terms"])
                )

            if assessment["missing_sources"]:
                print(
                    "Missing sources:",
                    ", ".join(assessment["missing_sources"])
                )

        except (
            urllib.error.URLError,
            TimeoutError,
            ValueError,
        ) as error:
            result = {
                "id": question_id,
                "question": question,
                "answer": "",
                "sources": [],
                "api_status": "error",
                "classification": "api_error",
                "correct": False,
                "error": str(error),
            }

            print("API ERROR:", error)

        results.append(result)
        print("-" * 65)

    total = len(results)

    api_errors = sum(
        1 for result in results
        if result["api_status"] == "error"
    )

    correct_answers = sum(
        1 for result in results
        if result["classification"] == "correct_answer"
    )

    correct_refusals = sum(
        1 for result in results
        if result["classification"] == "correct_refusal"
    )

    incorrect = sum(
        1 for result in results
        if result["classification"] == "incorrect"
    )

    evaluated_correctly = correct_answers + correct_refusals

    accuracy = (
        evaluated_correctly / total * 100
        if total else 0
    )

    report = {
        "total_questions": total,
        "correct_answers": correct_answers,
        "correct_refusals": correct_refusals,
        "incorrect_answers": incorrect,
        "api_errors": api_errors,
        "correct_outcomes": evaluated_correctly,
        "accuracy_percentage": round(accuracy, 2),
        "results": results,
    }

    with open(RESULTS_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print("\nFINAL EVALUATION REPORT")
    print("=" * 65)
    print(f"Total questions: {total}")
    print(f"Correct answers: {correct_answers}")
    print(f"Correct refusals: {correct_refusals}")
    print(f"Incorrect answers: {incorrect}")
    print(f"API errors: {api_errors}")
    print(f"Correct outcomes: {evaluated_correctly}/{total}")
    print(f"Accuracy: {accuracy:.2f}%")
    print(f"\nDetailed report saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    main()
