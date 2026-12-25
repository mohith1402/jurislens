# ⚖️ JurisLens AI

**Ask a contract a question and get an answer that links to the exact clause it came from.**

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-4285F4?logo=google&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![JurisLens answering a notice-period question with a quote from clause 8.2](docs/screenshot.jpg)

Contracts are long, and chatbots can invent terms that aren't there. JurisLens shows you where each answer comes from, and tells you when the contract doesn't cover something.

## ✨ Key features

- **Answers you can check:** every quote is checked against the contract. If the wording isn't there, the quote is removed and the answer is marked as not verified.
- **Honest about gaps:** ask about stock options in a contract that has none, and it says so.
- **Risks and obligations:** see one-sided terms, duties and deadlines in plain English.
- **Contract comparison:** compare two versions and see where the risk has shifted.
- **Lawyer brief:** export a one-page summary with questions to ask a lawyer.
- **Readable text:** text contrast in the Streamlit app was measured against the WCAG 2.1 AA minimums, and keyboard focus is visible.

## 🛠️ Tech stack

| Part | Built with |
|---|---|
| App | Streamlit |
| API | FastAPI, Pydantic v2 |
| AI | Google Gemini 2.5 Flash, with a rule-based fallback |
| Tests | pytest |

## 🚀 Getting started

You need Python 3.9 or later. **You don't need an API key to try it.**

**1. Download and install**

```bash
git clone https://github.com/mohith1402/jurislens.git
cd jurislens
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, use `.venv\Scripts\activate` instead of the `source` line.

**2. Start the app**

```bash
streamlit run streamlit_app.py
```

**3. Try it**

Open http://localhost:8501. A sample employment agreement is already loaded, so click **Stock Options** to see how JurisLens handles a missing term.

<details>
<summary><b>Optional: use Gemini, run the API or run the tests</b></summary>

**Use Gemini:** copy the example settings, then add your `GEMINI_API_KEY` to `.env`.

```bash
cp .env.example .env
```

**Run the API and its web client** at http://localhost:8000:

```bash
uvicorn app.main:app --reload
```

**Run the tests:**

```bash
pytest
```

</details>

## 🗺️ Roadmap

- [ ] Bring back the public live demo
- [ ] Move to Google's newer `google-genai` library
- [ ] Replace the fixed confidence score with a measured one
- [ ] Run the tests automatically on every push

## 🤝 Contributing

Ideas and fixes are welcome. [Open an issue](https://github.com/mohith1402/jurislens/issues) to discuss a change, or fork the repo and send a pull request. Please run `pytest` first.

## 📄 License

Released under the [MIT License](LICENSE).

JurisLens is an educational tool and doesn't provide legal advice.
