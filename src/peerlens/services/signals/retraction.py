from peerlens.models.context import AnalysisContext
from peerlens.models.schemas import QualitySignal, SignalSeverity
from peerlens.services.signals.base import SignalChecker


def _norm_type(value: str | None) -> str:
    return (value or "").lower().replace("_", "-").replace(" ", "-")


def _is_retracted(record: dict) -> tuple[bool, str | None]:
    """True when this DOI is the work that was retracted.

    A record whose relation is ``retracts`` is the notice, not the retracted paper.
    """
    for update in record.get("update-to", []) or []:
        if _norm_type(update.get("type")) == "retraction":
            label = update.get("label") or update.get("DOI") or "retraction record"
            return True, f"Crossref update-to: {label}"

    for relation in record.get("relation", []) or []:
        if _norm_type(relation.get("type")) == "is-retracted-by":
            target = relation.get("id") or relation.get("doi") or "is-retracted-by"
            return True, f"Crossref relation: {target}"

    title = " ".join(record.get("title") or []).lower()
    if "retracted" in title:
        return True, "Title contains 'retracted'"

    return False, None


def _is_retraction_notice(record: dict) -> tuple[bool, str | None]:
    for relation in record.get("relation", []) or []:
        if _norm_type(relation.get("type")) == "retracts":
            target = relation.get("id") or relation.get("doi") or "another work"
            return True, f"Crossref relation: retracts {target}"
    return False, None


def _expression_of_concern(record: dict) -> tuple[bool, str | None]:
    for update in record.get("update-to", []) or []:
        if _norm_type(update.get("type")) == "expression-of-concern":
            label = update.get("label") or update.get("DOI") or "expression of concern"
            return True, f"Crossref update-to: {label}"
    return False, None


class RetractionChecker(SignalChecker):
    id = "retraction_status"
    name = "Retraction status"
    dimension = "integrity"

    def check(self, context: AnalysisContext) -> list[QualitySignal]:
        if not context.paper.doi:
            return [
                QualitySignal(
                    id="no_doi_for_retraction_check",
                    name="Retraction check skipped",
                    severity=SignalSeverity.INFO,
                    message="No DOI available; Crossref retraction status could not be checked.",
                    dimension=self.dimension,
                )
            ]

        if not context.crossref_record:
            return [
                QualitySignal(
                    id="crossref_unavailable",
                    name="Retraction check unavailable",
                    severity=SignalSeverity.INFO,
                    message="Crossref metadata was not loaded for this DOI.",
                    dimension=self.dimension,
                )
            ]

        retracted, evidence = _is_retracted(context.crossref_record)
        if retracted:
            return [
                QualitySignal(
                    id="paper_retracted",
                    name="Retracted publication",
                    severity=SignalSeverity.CONCERN,
                    message=(
                        "Crossref metadata indicates this DOI is associated with a retraction. "
                        "Do not use this work as established evidence without reviewing the notice."
                    ),
                    evidence=evidence,
                    dimension=self.dimension,
                )
            ]

        notice, notice_evidence = _is_retraction_notice(context.crossref_record)
        if notice:
            return [
                QualitySignal(
                    id="retraction_notice",
                    name="Retraction notice",
                    severity=SignalSeverity.WARNING,
                    message=(
                        "This DOI is a retraction notice for another work, "
                        "not the retracted paper. Read the notice, then check the original DOI."
                    ),
                    evidence=notice_evidence,
                    dimension=self.dimension,
                )
            ]

        concern, concern_evidence = _expression_of_concern(context.crossref_record)
        if concern:
            return [
                QualitySignal(
                    id="expression_of_concern",
                    name="Expression of concern",
                    severity=SignalSeverity.WARNING,
                    message=(
                        "Crossref records an expression of concern for this DOI. "
                        "Review the notice before treating the paper as settled."
                    ),
                    evidence=concern_evidence,
                    dimension=self.dimension,
                )
            ]

        return [
            QualitySignal(
                id="not_retracted",
                name="No retraction on record",
                severity=SignalSeverity.INFO,
                message="Crossref shows no retraction relation or update for this DOI.",
                dimension=self.dimension,
            )
        ]
