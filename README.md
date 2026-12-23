# JurisLens AI

Ask questions about a contract and get answers that link back to the exact clause they came from. If the contract doesn't cover something, JurisLens says so instead of guessing.

![JurisLens analysing a sample employment agreement](docs/screenshot.jpg)

**Python · FastAPI · Streamlit · Pydantic v2 · Google Gemini 2.5 Flash · pytest**

## The problem

General chatbots can misquote a contract or invent a term that isn't there. For a notice period or a non-compete, that's a costly mistake. JurisLens splits the contract into clauses first, then ties each finding to a clause you can open and check.

## What it does

- **Cited answers:** each answer points to its clause and page.
- **Missing-term detection:** ask about stock options in a contract that has none, and it tells you the topic is absent.
- **Risk and obligation lists:** flags one-sided terms and lists duties and deadlines.
- **Contract comparison:** compares two versions and highlights where risk has shifted.
- **Lawyer brief:** exports a one-page summary with questions for a real lawyer.

## How it works

```mermaid
flowchart LR
    A[Contract text] --> B[Clause parser]
    B --> C[Citation engine]
    C --> D{Gemini key set?}
    D -- Yes --> E[Gemini 2.5 Flash]
    D -- No --> F[Rule-based analyser]
    E --> G[Cited answers, risks and brief]
    F --> G
```

The same engine sits behind a Streamlit app and a FastAPI service. The API adds rate limiting, file-type checks on uploads, security headers and a bounded cache. Contracts are processed in memory and aren't written to a database.

## Run it locally

```bash
git clone https://github.com/mohith1402/jurislens.git
cd jurislens
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

It works without an API key, using the rule-based analyser. To use Gemini, copy `.env.example` to `.env` and add your `GEMINI_API_KEY`.

To run the API and its web client instead:

```bash
uvicorn app.main:app --reload
```

## Tests

```bash
pytest
```

39 tests cover clause parsing, citations, missing-term detection, contract comparison, the API endpoints, upload security and caching.

## Project layout

| Path | Contents |
|---|---|
| `app/services/` | Clause parser, citation engine, comparison engine, Gemini service |
| `app/api/` | FastAPI routes |
| `app/core/` | Config, caching and security |
| `streamlit_app.py` | Streamlit interface |
| `sample_documents/` | Sample employment agreement and NDAs |

## Background

Built for the PromptWars Google for Developers Exclusive Challenge.

JurisLens is an educational tool and doesn't provide legal advice. Released under the [MIT License](LICENSE).
