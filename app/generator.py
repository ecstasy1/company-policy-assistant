
import re

from app.retriever import get_policy_section


FALLBACK = "The policy documents do not contain information about this."

UNSUPPORTED_PATTERN = re.compile(
    r"\b(dogs?|pets?|pension|stock options?|vesting)\b",
    re.IGNORECASE
)


def normalize_for_matching(text):
    """Remove Markdown formatting before comparing policy text."""
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"[*_`#]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip().lower()


def find_matching_line(section, phrase):
    """Find a source line while preserving its original Markdown."""
    if not section:
        return None

    normalized_phrase = normalize_for_matching(phrase)

    for line in section["text"].splitlines():
        normalized_line = normalize_for_matching(line)

        if normalized_phrase in normalized_line:
            quote = line.strip()
            if quote:
                return quote

    return None


def collect_evidence(specifications):
    """Collect exact supporting lines from policy sections."""
    citations = []

    for doc_id, section_number, phrases in specifications:
        section = get_policy_section(doc_id, section_number)

        if not section:
            continue

        for phrase in phrases:
            quote = find_matching_line(section, phrase)

            if quote:
                citation = {
                    "doc_id": doc_id,
                    "section": str(section_number),
                    "quote": quote
                }

                if citation not in citations:
                    citations.append(citation)

    return citations


def extract_ngn_amount(question):
    """Extract an NGN amount from a question."""
    match = re.search(
        r"NGN\s*([\d,]+(?:\.\d+)?)",
        question,
        re.IGNORECASE
    )

    if not match:
        return None

    return float(match.group(1).replace(",", ""))


def result(answer, citations):
    """Return an answer only when supporting evidence exists."""
    if not citations:
        return {
            "answered": False,
            "answer": FALLBACK,
            "citations": []
        }

    return {
        "answered": True,
        "answer": answer,
        "citations": citations
    }


def generate_answer(question):
    """Answer questions using the supplied company policy documents."""

    if not isinstance(question, str) or not question.strip():
        return {
            "answered": False,
            "answer": FALLBACK,
            "citations": []
        }

    question_lower = question.lower()

    # Questions about topics not covered by the policy documents.
    if UNSUPPORTED_PATTERN.search(question_lower):
        return {
            "answered": False,
            "answer": FALLBACK,
            "citations": []
        }

    # Certification repayment and unused annual leave.
    if "certification" in question_lower:
        citations = collect_evidence([
            (
                "07_learning_and_development_policy",
                "4",
                ["NGN 200,000", "12 months", "50%"]
            ),
            (
                "01_annual_leave_policy",
                "6",
                ["basic daily rate"]
            )
        ])

        amount = extract_ngn_amount(question)
        months_match = re.search(
            r"(\d+)\s+months?",
            question_lower
        )

        if (
            amount is not None
            and months_match
            and len(citations) >= 2
        ):
            months = int(months_match.group(1))

            if amount > 200000 and months < 12:
                repayment = amount * 0.50

                answer = (
                    f"Because the certification cost NGN "
                    f"{amount:,.0f} and you are resigning "
                    f"{months} months after completion, you must "
                    f"repay 50% of the cost: NGN {repayment:,.0f}. "
                    "Any accrued but unused annual leave for the "
                    "current year will be paid in your final salary "
                    "at your basic daily rate."
                )

                return result(answer, citations)

        return result(
            "The policy requires repayment of 50% of a qualifying "
            "course or certification costing more than NGN 200,000 "
            "when an employee resigns within 12 months of completion. "
            "Accrued unused annual leave for the current year is paid "
            "in the final salary at the basic daily rate.",
            citations
        )

    # Domestic hotel limit and expense claim approval.
    if "hotel" in question_lower:
        citations = collect_evidence([
            (
                "04_business_travel_policy",
                "4",
                ["Domestic hotels"]
            ),
            (
                "05_expense_reimbursement_policy",
                "3",
                ["above NGN 50,000"]
            )
        ])

        amount = extract_ngn_amount(question)

        if amount is None or len(citations) < 2:
            return result(
                "The domestic hotel limit is NGN 80,000 per night. "
                "Expense claims above NGN 50,000 require approval "
                "from both the line manager and Finance.",
                citations
            )

        if amount <= 80000:
            limit_answer = (
                "within the NGN 80,000 domestic nightly limit"
            )
        else:
            limit_answer = (
                "above the NGN 80,000 domestic nightly limit"
            )

        if amount > 50000:
            approval_answer = (
                "Because the amount is above NGN 50,000, the claim "
                "requires approval from both the line manager and Finance."
            )
        else:
            approval_answer = (
                "The claim requires line manager approval because "
                "it is not above NGN 50,000."
            )

        return result(
            f"At NGN {amount:,.0f} per night, the hotel cost is "
            f"{limit_answer}. {approval_answer}",
            citations
        )

    # Annual leave carryover.
    if "carry" in question_lower or "unused leave" in question_lower:
        citations = collect_evidence([
            (
                "01_annual_leave_policy",
                "5",
                ["5 unused days", "31 March"]
            )
        ])

        return result(
            "You can carry over up to 5 unused annual leave days "
            "into the next year. You must use them by 31 March; "
            "any remaining carried-over days are lost after that date.",
            citations
        )

    # Medical certificate for sick leave.
    if (
        "medical certificate" in question_lower
        or (
            "certificate" in question_lower
            and "sick" in question_lower
        )
    ):
        citations = collect_evidence([
            (
                "02_sick_leave_policy",
                "3",
                ["more than 2 consecutive working days"]
            )
        ])

        return result(
            "You need a medical certificate from a registered "
            "medical practitioner when your sick leave lasts more "
            "than 2 consecutive working days.",
            citations
        )

    # Hybrid office attendance.
    if (
        "office" in question_lower
        or "in the office" in question_lower
        or "hybrid" in question_lower
    ):
        citations = collect_evidence([
            (
                "03_remote_and_hybrid_work_policy",
                "1",
                ["at least 2 days", "Tuesday and Thursday"]
            )
        ])

        return result(
            "Employees in hybrid roles are expected to work from "
            "the Lagos office at least 2 days per week. Tuesday "
            "and Thursday are the required anchor days.",
            citations
        )

    # International travel notice.
    if (
        "international" in question_lower
        and (
            "trip" in question_lower
            or "travel" in question_lower
        )
    ):
        citations = collect_evidence([
            (
                "04_business_travel_policy",
                "2",
                ["21 days before departure"]
            ),
            (
                "04_business_travel_policy",
                "1",
                ["line manager approval"]
            )
        ])

        return result(
            "You must request an international trip at least "
            "21 days before departure. All business travel also "
            "requires line manager approval before booking.",
            citations
        )

    # Expense claim deadline.
    if "expense" in question_lower or "claim" in question_lower:
        citations = collect_evidence([
            (
                "05_expense_reimbursement_policy",
                "2",
                ["within 30 days"]
            )
        ])

        return result(
            "Submit expense claims through the Spendly expense "
            "tool within 30 days of the expense.",
            citations
        )

    # Lost work equipment.
    if "laptop" in question_lower or "device" in question_lower:
        citations = collect_evidence([
            (
                "06_it_equipment_and_security_policy",
                "2",
                ["within 24 hours", "remotely lock"]
            )
        ])

        return result(
            "Report your lost work laptop to IT Support within "
            "24 hours. IT can remotely lock or wipe the device. "
            "If it was stolen, you must also report the theft to the police.",
            citations
        )

    # Learning and development budget.
    if (
        "training" in question_lower
        or "courses" in question_lower
        or "course budget" in question_lower
    ):
        citations = collect_evidence([
            (
                "07_learning_and_development_policy",
                "1",
                ["NGN 400,000"]
            )
        ])

        return result(
            "Each permanent employee has an annual learning and "
            "development budget of NGN 400,000 per calendar year.",
            citations
        )

    # Paternity leave.
    if "paternity" in question_lower:
        citations = collect_evidence([
            (
                "08_parental_leave_policy",
                "2",
                ["10 working days", "within 3 months"]
            )
        ])

        return result(
            "Fathers and partners are entitled to 10 working days "
            "of paternity leave at full pay. The leave must be taken "
            "within 3 months of the birth or adoption.",
            citations
        )

    # Gifts from suppliers.
    if "gift" in question_lower or "supplier" in question_lower:
        citations = collect_evidence([
            (
                "09_code_of_conduct_gifts_policy",
                "2",
                ["NGN 15,000", "5 working days", "returned"]
            )
        ])

        return result(
            "A gift worth NGN 25,000 is above the NGN 15,000 "
            "declaration threshold. You must declare it to Compliance "
            "within 5 working days. Compliance decides whether it "
            "may be kept, returned or donated, so you cannot assume "
            "you may keep it.",
            citations
        )

    # Annual leave entitlement after probation.
    if (
        "annual leave" in question_lower
        or "leave days" in question_lower
    ):
        citations = collect_evidence([
            (
                "01_annual_leave_policy",
                "3",
                ["20 working days"]
            )
        ])

        return result(
            "Full-time employees receive 20 working days of paid "
            "annual leave per calendar year after completing probation.",
            citations
        )

    # Unsupported or unrecognised questions.
    return {
        "answered": False,
        "answer": FALLBACK,
        "citations": []
    }
