# Company Policy Q&A Assistant
## Project Write-up

### 1. Project Overview

The Company Policy Q&A Assistant was developed for Kestrel Nova Ltd to help employees find answers to questions about company policies.

The application retrieves relevant information from 10 supplied policy documents, provides answers supported by document citations, and refuses to answer questions when the available documents do not contain sufficient information.

The project was built using Python and FastAPI, with a simple HTML, CSS and JavaScript frontend.

### 2. How the Assistant Works

The application follows a retrieval-based workflow:

1. **Document ingestion:** The policy documents are loaded, processed and divided into smaller sections for retrieval.
2. **Question processing:** When an employee submits a question, the system processes it and identifies relevant terms.
3. **Information retrieval:** A keyword-based retrieval method using term frequency and inverse document frequency (TF-IDF) scoring identifies relevant policy content.
4. **Answer generation:** Predefined response rules use the retrieved policy information to produce an answer.
5. **Citations:** The response includes references to the policy document and section supporting the answer.
6. **Refusal:** If the available policies do not support an answer, the assistant refuses instead of inventing information.

The implementation uses deterministic, rule-based answer generation rather than an external large language model.

### 3. Evaluation Results

The assistant was tested against all 15 questions supplied in the assignment.

| Evaluation result | Count |
|---|---:|
| Correct answers | 12 |
| Correct refusals | 3 |
| Incorrect outcomes | 0 |
| API errors | 0 |
| Total questions | 15 |
| Accuracy | 100% |

The assistant correctly answered the 12 supported questions and refused the three questions whose answers were not available in the policy documents.

These results demonstrate successful performance on the supplied test set. They do not guarantee the same accuracy for every possible employee question.

### 4. Limitations and Areas for Improvement

The current implementation has some limitations:

- Keyword-based retrieval may not identify relevant information when employees use wording that differs significantly from the policy documents.
- Predefined response rules limit the flexibility of generated answers.
- The system does not currently use semantic embeddings or a vector database.
- Further testing is needed to assess performance on a wider variety of employee questions.

Future improvements could include semantic search using embeddings, integration with a language model that generates answers strictly from retrieved policy content, improved confidence thresholds, and a larger evaluation dataset.

Any future language-model integration would need safeguards to ensure that answers remain grounded in the supplied policies and include verifiable citations.

### 5. Conclusion

The project demonstrates how company policy documents can be processed and searched through a REST API to provide employees with useful, source-supported answers.

It also demonstrates the importance of refusing unsupported questions rather than presenting assumptions as company policy.

The implementation provides a working foundation that can be extended with more advanced retrieval and generation techniques.