import os

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from app.generator import generate_answer


app = FastAPI(
    title="Company Policy Q&A Assistant",
    description=(
        "Answers employee questions using the supplied "
        "company policy documents and supporting citations."
    ),
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=1000
    )

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value):
        if not value.strip():
            raise ValueError("Question cannot be empty.")

        return value


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={
            "error": "Question is required and must contain 1 to 1000 characters."
        }
    )


@app.get("/")
def home():
    return {
        "message": "Company Policy Q&A Assistant API is running."
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


@app.post("/ask")
def ask_question(request: QuestionRequest):
    try:
        result = generate_answer(request.question)

        return {
            "question": request.question,
            "answered": result["answered"],
            "answer": result["answer"],
            "citations": result["citations"]
        }

    except Exception:
        return JSONResponse(
            status_code=500,
            content={
                "error": "An internal error occurred while processing the question."
            }
        )


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8000"))

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port
    )