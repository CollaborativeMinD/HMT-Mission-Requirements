"""Retain the complete matrix, including absent cells and rejected alternatives."""

from .evidence import sources


def evaluate(c):
    study = c.trade_study
    valid = {s["id"] for s in sources(c) if s["status"] == "INTEGRITY_CHECKED"}
    supplied = {(x.candidate_id, x.criterion_id): x for x in study.cells}
    cells = []
    for candidate in study.candidates:
        for criterion in study.criteria:
            cell = supplied.get((candidate.id, criterion.id))
            row = {"candidate_id": candidate.id, "criterion_id": criterion.id,
                   "status": "INSUFFICIENT_EVIDENCE", "judgment": "No supplied comparison.",
                   "source_refs": [], "reason": "CELL_MISSING"}
            if cell:
                row.update(cell.model_dump(mode="json"))
                row["reason"] = "DECLARED_INSUFFICIENT"
                if cell.status == "SUPPORTED" and cell.source_refs and set(cell.source_refs) <= valid:
                    row["reason"] = "QUOTATION_BOUND_NOT_SEMANTICALLY_VERIFIED"
                else:
                    row["status"] = "INSUFFICIENT_EVIDENCE"
            cells.append(row)
    result = study.model_dump(mode="json")
    result["cells"] = cells
    result["supported_cells"] = sum(x["status"] == "SUPPORTED" for x in cells)
    result["semantic_ranking_verified"] = False
    return result
