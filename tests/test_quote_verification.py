"""Tests that quotes from Gemini are checked against the contract."""

import asyncio
import json
from types import SimpleNamespace

import pytest

from app.models.schemas import QARequest
from app.services.citation_engine import citation_engine
from app.services.gemini_service import gemini_service

REAL_QUOTE = "provide sixty (60) calendar days prior written notice"
FAKE_QUOTE = "the Employee shall receive a severance payment of twelve months salary"


@pytest.fixture
def gemini_replies(monkeypatch):
    """Makes the service act as if Gemini returned the given JSON."""

    def _set(payload):
        client = SimpleNamespace(generate_content=lambda prompt: SimpleNamespace(text=json.dumps(payload)))
        monkeypatch.setattr(gemini_service, "_live_client", client)

    return _set


def ask(doc, question="What is my notice period?"):
    request = QARequest(document_id=doc.document_id, question=question)
    return asyncio.run(gemini_service.answer_question(doc, request))


def answer_with(*citations, found=True):
    return {"answer": "An answer.", "is_found_in_document": found, "citations": list(citations)}


def cite(number, quote):
    return {"clause_number": number, "matched_snippet": quote}


def test_real_quote_is_verified(parsed_employment_doc, gemini_replies):
    gemini_replies(answer_with(cite("Clause 8.2", REAL_QUOTE)))
    res = ask(parsed_employment_doc)
    assert res.quotes_verified is True
    assert res.unverified_quote_count == 0
    assert "8.2" in res.citations[0].clause_number
    assert res.grounded_clauses == [res.citations[0].clause_number]


def test_invented_quote_is_removed(parsed_employment_doc, gemini_replies):
    gemini_replies(answer_with(cite("8.2", FAKE_QUOTE)))
    res = ask(parsed_employment_doc)
    assert res.quotes_verified is False
    assert res.unverified_quote_count == 1
    assert res.citations == []
    assert res.grounded_clauses == []
    assert "could not find" in res.verification_guidance


def test_one_bad_quote_marks_the_answer_unverified(parsed_employment_doc, gemini_replies):
    gemini_replies(answer_with(cite("8.2", REAL_QUOTE), cite("9.1", FAKE_QUOTE)))
    res = ask(parsed_employment_doc)
    assert res.quotes_verified is False
    assert len(res.citations) == 1
    assert res.unverified_quote_count == 1


def test_changed_number_is_rejected(parsed_employment_doc, gemini_replies):
    gemini_replies(answer_with(cite("8.2", REAL_QUOTE.replace("sixty (60)", "thirty (30)"))))
    assert ask(parsed_employment_doc).quotes_verified is False


def test_wrong_clause_number_is_corrected(parsed_employment_doc, gemini_replies):
    gemini_replies(answer_with(cite("9.1", REAL_QUOTE)))
    res = ask(parsed_employment_doc)
    assert res.quotes_verified is True
    assert "8.2" in res.citations[0].clause_number


@pytest.mark.parametrize("citations", [[], None, "8.2", ["8.2"], [{"clause_number": "8.2"}], [cite("8.2", None)]])
def test_missing_or_malformed_citations_are_not_verified(parsed_employment_doc, gemini_replies, citations):
    gemini_replies({"answer": "An answer.", "is_found_in_document": True, "citations": citations})
    res = ask(parsed_employment_doc)
    assert res.answer == "An answer."
    assert res.quotes_verified is False
    assert res.citations == []


def test_not_found_answer_has_no_citations(parsed_employment_doc, gemini_replies):
    gemini_replies(answer_with(cite("8.2", REAL_QUOTE), found=False))
    res = ask(parsed_employment_doc)
    assert res.is_found_in_document is False
    assert res.citations == []
    assert res.quotes_verified is False


def test_fallback_quotes_are_in_the_contract(parsed_employment_doc):
    res = ask(parsed_employment_doc)
    assert res.quotes_verified is True
    for citation in res.citations:
        clause = citation_engine.find_cited_clause(citation.clause_id, parsed_employment_doc)
        assert citation_engine.quote_is_in_clause(citation.matched_snippet, clause)


def test_quote_matching_rules(parsed_employment_doc):
    clause = citation_engine.resolve_clause("8.2", parsed_employment_doc)
    matches = citation_engine.quote_is_in_clause
    assert matches("“Provide  SIXTY (60)\ncalendar days”", clause)
    assert matches("provide sixty ... prior written notice", clause)
    assert not matches("prior written notice ... provide sixty", clause)
    assert not matches("provide sixty written notice", clause)
    assert not matches("notice", clause)
    assert not matches("...", clause)


def test_unknown_clause_is_not_guessed(parsed_employment_doc):
    for reference in ("99.9", "", None, "."):
        assert citation_engine.find_cited_clause(reference, parsed_employment_doc) is None


def test_analysis_drops_or_repairs_bad_findings(parsed_employment_doc):
    data = {
        "key_findings": [
            {"clause_number": "Clause 8.2", "original_snippet": REAL_QUOTE},
            {"clause_number": "9.1", "original_snippet": FAKE_QUOTE},
            {"clause_number": "99.9", "original_snippet": FAKE_QUOTE},
        ],
        "obligations_checklist": [{"clause_number": "8.2"}, {"clause_number": "99.9"}],
    }
    res = gemini_service._build_response_from_json(parsed_employment_doc, data)
    assert len(res.key_findings) == 2
    assert res.key_findings[0].original_snippet == REAL_QUOTE
    assert "9.1" in res.key_findings[1].clause_number
    for finding in res.key_findings:
        clause = citation_engine.find_cited_clause(finding.clause_id, parsed_employment_doc)
        assert citation_engine.quote_is_in_clause(finding.original_snippet, clause)
    assert len(res.obligations_checklist) == 1
