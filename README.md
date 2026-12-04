# GlossaryGuard

GlossaryGuard is a small translation-quality tool that combines **deterministic glossary checks** with an **optional LLM reviewer**.

I built it to explore a practical problem in AI-assisted localisation: a translation can sound fluent while still breaking product terminology. For example, the same source term may be translated differently across a training video, documentation and UI text.

## What it does

1. You provide source text, a translation, and a controlled glossary.
2. A deterministic checker verifies that approved target terms appear whenever their corresponding source terms are used.
3. An optional LLM reviewer looks for broader issues such as changed meaning, omissions and awkward wording.
4. The UI keeps these two signals separate instead of asking the LLM to judge everything.

That separation is intentional: exact terminology rules are easier to test deterministically, while an LLM is useful for less structured language-quality checks.

## Screenshot / demo

Run the app locally with Streamlit and use the included sample text to see a glossary failure immediately. A short demo video can be added here later.

## Tech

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

### 2. Create a virtual environment

Windows PowerShell:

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
pip install -r requirements.txt
```

### 4. Optional: enable the LLM reviewer

The glossary checker works without an API key. To enable the LLM review, set an OpenAI API key in your environment.

```powershell
$env:OPENAI_API_KEY="your-key"
$env:OPENAI_MODEL="gpt-6.2-astra"
```

Do **not** commit API keys to GitHub.

### 5. Start the app

```bash
streamlit run app.py
```

Then open the local URL shown by Streamlit.

## Run tests

```bash
pytest -q
```

The tests cover required-term detection, missing terms, non-applicable glossary entries, case-insensitive matching and scoring.

## Example failure

Source:

> Our machine learning system uses training data to improve the user interface.

Approved terminology:

- `machine learning` → `apprentissage automatique`
- `training data` → `données d’entraînement`
- `user interface` → `interface utilisateur`

If a translation uses *intelligence artificielle* instead of the required *apprentissage automatique*, GlossaryGuard flags the terminology mismatch even if the sentence still sounds natural.

## Why I built it this way

My first idea was to let an LLM judge the entire translation. The problem is that an LLM can accept a fluent synonym even when a product requires one exact approved term. I moved glossary compliance into deterministic code and kept the LLM for the parts that actually benefit from language understanding.

This also makes the system easier to evaluate: glossary checks have clear pass/fail expectations, while LLM feedback can be reviewed separately.

## Current limitations

- Glossary matching is substring-based rather than morphology-aware.
- It does not yet align source and target sentences.
- The LLM reviewer depends on prompt quality and still needs human review.
- There is no batch file upload yet.

## Next improvements

- CSV/JSON batch evaluation
- language-aware term matching
- regression eval set for prompt/model changes
- side-by-side comparison of two translation versions
- exportable QA report

## Author

Ranjith Rajagopalan  
Artificial Intelligence student at Kaunas University of Technology
