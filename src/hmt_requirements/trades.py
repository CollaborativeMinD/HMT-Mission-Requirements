"""Exact study bounds and preserved alternatives; no fabricated ranking."""

from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from .base import ID, Model, Refs, Text, Texts
from .vocabulary import ROLES


class Candidate(Model):
    id: ID
    label: Text
    disposition: Literal["RETAINED", "OUT_OF_SCOPE_RECC"]
    rationale: Text
    risks: Texts


class Criterion(Model):
    id: ID
    label: Text
    acceptance: Text


class Cell(Model):
    candidate_id: ID
    criterion_id: ID
    judgment: Text
    status: Literal["SUPPORTED", "INSUFFICIENT_EVIDENCE"]
    source_refs: Refs


class Recommendation(Model):
    role: Literal["primary", "alternate", "contingency", "emergency"]
    candidate_id: ID
    rationale: Text


class Study(Model):
    id: ID
    question: Text
    comparison_group: Text
    candidates: Annotated[tuple[Candidate, ...], Field(min_length=4, max_length=12)]
    criteria: Annotated[tuple[Criterion, ...], Field(min_length=1, max_length=16)]
    source_refs: Annotated[tuple[ID, ...], Field(min_length=1, max_length=32)]
    cells: Annotated[tuple[Cell, ...], Field(max_length=192)]
    recommendations: Annotated[tuple[Recommendation, ...], Field(min_length=4, max_length=4)]
    assumptions: Annotated[tuple[Text, ...], Field(min_length=1, max_length=32)]
    validity_conditions: Annotated[tuple[Text, ...], Field(min_length=1, max_length=32)]
    change_triggers: Annotated[tuple[Text, ...], Field(min_length=1, max_length=32)]

    @model_validator(mode="after")
    def ordered_roles(self) -> Self:
        if tuple(r.role for r in self.recommendations) != ROLES:
            raise ValueError("recommendation order")
        pairs = [(c.candidate_id, c.criterion_id) for c in self.cells]
        if len(pairs) != len(set(pairs)):
            raise ValueError("duplicate matrix cell")
        return self
