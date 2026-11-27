from peerlens.models.context import AnalysisContext
from peerlens.models.schemas import PaperMetadata, PaperSource, SignalSeverity
from peerlens.services.ingestion.pdf import extract_sections
from peerlens.services.signals.artifacts import ArtifactAvailabilityChecker
from peerlens.services.signals.retraction import (
    RetractionChecker,
    _expression_of_concern,
    _is_retracted,
    _is_retraction_notice,
)

SAMPLE_SECTION_TEXT = """
Abstract
This paper studies reproducible workflows.

Introduction
We motivate the problem.

Methods
We trained models on public data hosted at https://github.com/example/research-code.

Results
Accuracy improved by twelve points over the baseline on all held-out evaluation splits.

Discussion
Future work remains.
"""


def test_extract_sections_finds_methods_and_results():
    sections = extract_sections(SAMPLE_SECTION_TEXT)
    assert "methods" in sections
    assert "results" in sections
    assert "github.com" in sections["methods"]


def test_artifact_checker_finds_github_link():
    paper = PaperMetadata(
        identifier="test",
        source=PaperSource.UPLOAD,
        title="Test",
        pdf_analyzed=True,
    )
    context = AnalysisContext(
        paper=paper,
        full_text=SAMPLE_SECTION_TEXT,
        sections=extract_sections(SAMPLE_SECTION_TEXT),
        pdf_analyzed=True,
    )
    signals = ArtifactAvailabilityChecker().check(context)
    assert any(signal.id == "artifacts_found" for signal in signals)


def test_retraction_checker_flags_crossref_retraction():
    paper = PaperMetadata(
        identifier="10.1234/example",
        source=PaperSource.CROSSREF,
        title="Example",
        doi="10.1234/example",
    )
    record = {
        "title": ["Example paper"],
        "update-to": [{"type": "retraction", "label": "Retraction notice"}],
    }
    context = AnalysisContext(paper=paper, crossref_record=record)
    signals = RetractionChecker().check(context)
    assert any(signal.severity == SignalSeverity.CONCERN for signal in signals)


def test_is_retracted_detects_relation():
    retracted, evidence = _is_retracted(
        {"relation": [{"type": "is-retracted-by", "id": "10.5555/retraction"}]}
    )
    assert retracted is True
    assert evidence is not None


def test_retraction_notice_is_not_treated_as_the_retracted_paper():
    record = {"relation": [{"type": "retracts", "id": "10.5555/original"}]}
    retracted, _evidence = _is_retracted(record)
    notice, evidence = _is_retraction_notice(record)
    assert retracted is False
    assert notice is True
    assert evidence is not None

    paper = PaperMetadata(
        identifier="10.5555/notice",
        source=PaperSource.CROSSREF,
        title="Retraction notice",
        doi="10.5555/notice",
    )
    signals = RetractionChecker().check(AnalysisContext(paper=paper, crossref_record=record))
    assert any(signal.id == "retraction_notice" for signal in signals)
    assert all(signal.id != "paper_retracted" for signal in signals)


def test_expression_of_concern_is_a_warning():
    record = {"update-to": [{"type": "expression_of_concern", "label": "EoC"}]}
    flagged, evidence = _expression_of_concern(record)
    assert flagged is True
    assert evidence is not None

    paper = PaperMetadata(
        identifier="10.5555/eoc",
        source=PaperSource.CROSSREF,
        title="Example",
        doi="10.5555/eoc",
    )
    signals = RetractionChecker().check(AnalysisContext(paper=paper, crossref_record=record))
    assert any(
        signal.id == "expression_of_concern" and signal.severity == SignalSeverity.WARNING
        for signal in signals
    )
