from glossary_guard import GlossaryEntry, check_glossary, score_findings


def test_required_term_passes_when_target_is_present():
    glossary = [GlossaryEntry("machine learning", "apprentissage automatique")]
    findings = check_glossary(
        "We use machine learning.",
        "Nous utilisons l'apprentissage automatique.",
        glossary,
    )
    assert findings[0].status == "pass"


def test_required_term_fails_when_target_is_missing():
    glossary = [GlossaryEntry("machine learning", "apprentissage automatique")]
    findings = check_glossary(
        "We use machine learning.",
        "Nous utilisons l'intelligence artificielle.",
        glossary,
    )
    assert findings[0].status == "missing_required_term"


def test_term_is_not_applicable_when_source_is_absent():
    glossary = [GlossaryEntry("machine learning", "apprentissage automatique")]
    findings = check_glossary("Hello world.", "Bonjour le monde.", glossary)
    assert findings[0].status == "not_applicable"


def test_matching_is_case_insensitive():
    glossary = [GlossaryEntry("Machine Learning", "Apprentissage Automatique")]
    findings = check_glossary(
        "MACHINE LEARNING helps.",
        "L'apprentissage automatique aide.",
        glossary,
    )
    assert findings[0].status == "pass"


def test_score_ignores_non_applicable_terms():
    findings = check_glossary(
        "machine learning",
        "apprentissage automatique",
        [
            GlossaryEntry("machine learning", "apprentissage automatique"),
            GlossaryEntry("user interface", "interface utilisateur"),
        ],
    )
    passed, total, score = score_findings(findings)
    assert (passed, total, score) == (1, 1, 100.0)
