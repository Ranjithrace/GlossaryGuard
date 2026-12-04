# 🛡️ GlossaryGuard

GlossaryGuard is a small translation-quality assurance tool that combines **deterministic terminology checks** with an **optional LLM reviewer**.

I built it to explore a practical localisation problem: an AI-generated translation can sound fluent while still breaking required product terminology. GlossaryGuard separates exact, testable glossary rules from broader language-quality review.

## What it does

1. Paste source text and its translation.
2. Define controlled terminology as `source = approved target`.
3. Run deterministic glossary checks.
4. See a terminology score and the exact missing terms.
5. Optionally run an LLM review for meaning preservation, omissions and fluency.

### Why use two kinds of checks?

Exact terminology should not depend on an LLM deciding whether a synonym is "close enough." GlossaryGuard therefore handles approved glossary terms with deterministic code and uses the LLM only for less structured language-quality checks.

## Demo

The included example intentionally contains translation inconsistencies:

- `machine learning` should be `apprentissage automatique`
- `training data` should be `données d’entraînement`
- `user interface` is translated correctly

The deterministic checker reports a **33.3% terminology score (1/3)**. The optional LLM reviewer can then identify broader terminology, meaning, fluency or omission issues.

> A UI screenshot is included in the repository demo assets.

## Tech stack

- Python
- Streamlit
- OpenAI Responses API
- pytest

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/Ranjithrace/GlossaryGuard.git
cd GlossaryGuard
```

### 2. Create and activate a virtual environment

Windows Command Prompt:

```cmd
python -m venv .venv
.venv\Scripts\activate
```

PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Start the app

```bash
python -m streamlit run app.py
```

Open the local Streamlit URL, usually:

```text
http://localhost:8501
```

The deterministic glossary checker works without an API key.

## Optional LLM review

To enable the LLM review, set an OpenAI API key in your environment before starting the app.

Windows Command Prompt:

```cmd
set OPENAI_API_KEY=your_key_here
set OPENAI_MODEL=gpt-6-luna
```

PowerShell:

```powershell
$env:OPENAI_API_KEY="your_key_here"
$env:OPENAI_MODEL="gpt-6-luna"
```

Never commit API keys to GitHub.

If the API is unavailable, the application shows a user-friendly warning and the deterministic glossary checker continues to work.

## Tests

Run:

```bash
python -m pytest -q
```

Current test suite:

```text
5 passed
```

The tests cover:

- required-term detection
- missing required terms
- non-applicable glossary entries
- case-insensitive matching
- terminology scoring

## Example

**Source**

> Our machine learning system uses training data to improve the user interface.

**Approved terminology**

| Source term | Approved target |
| --- | --- |
| machine learning | apprentissage automatique |
| training data | données d’entraînement |
| user interface | interface utilisateur |

If a translation uses `intelligence artificielle` instead of `apprentissage automatique`, GlossaryGuard flags the mismatch even when the sentence is otherwise fluent.

## Engineering decisions

### Deterministic rules for exact requirements

My first approach was to rely more heavily on an LLM for translation review. I realised that this could allow a fluent synonym even when a product requires one exact approved term. I moved glossary compliance into deterministic code so these checks are reproducible and easy to test.

### Graceful API failure handling

During testing, an API quota error initially exposed a full Python traceback in the Streamlit UI. I added error handling so API/authentication failures now show a clear message while the deterministic checker remains usable.

### Cost-aware LLM usage

The LLM reviewer is optional and uses a lower-cost model by default so the core application does not depend on expensive inference.

## Current limitations

- glossary matching is substring-based rather than morphology-aware
- source and target sentences are not aligned automatically
- the LLM reviewer still requires human judgment
- no batch file upload yet

## Possible next steps

- CSV/JSON batch evaluation
- language-aware term matching
- a regression evaluation set for prompt/model changes
- side-by-side comparison of translation versions
- exportable QA reports
- configurable model selection

## Author

**Ranjith Rajagopalan**  
Artificial Intelligence student at Kaunas University of Technology
