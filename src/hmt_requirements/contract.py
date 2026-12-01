"""A complete request-time modeling snapshot; no hidden session state."""

from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from .base import ID, Digest, Model, Text, Texts, utc
from .nodes import Facet, Link, Node
from .records import Evidence, Source
from .trades import Study


class Gate(Model):
    id: ID
    expected: Text
    verification_refs: Annotated[tuple[ID, ...], Field(min_length=1, max_length=64)]


class Contract(Model):
    schema_version: Literal["1.0"] = "1.0"
    project_id: ID
    baseline: Text
    environment: ID
    as_of: Annotated[str, Field(max_length=40)]
    max_age_seconds: Annotated[int, Field(ge=1, le=31536000)] = 86400
    scope: Text
    authority: Text
    definition_of_done: Text
    task_plan: Annotated[tuple[Text, ...], Field(min_length=1, max_length=32)]
    gates: Annotated[tuple[Gate, ...], Field(min_length=1, max_length=32)]
    exclusions: Texts
    limitations: Annotated[tuple[Text, ...], Field(min_length=1, max_length=32)]
    nodes: Annotated[tuple[Node, ...], Field(min_length=1, max_length=128)]
    links: Annotated[tuple[Link, ...], Field(max_length=512)]
    sources: Annotated[tuple[Source, ...], Field(min_length=1, max_length=32)]
    facets: Annotated[tuple[Facet, ...], Field(max_length=11)]
    trade_study: Study
    evidence: Annotated[tuple[Evidence, ...], Field(max_length=256)] = ()

    @model_validator(mode="after")
    def references(self) -> Self:
        from .links import validate_links
        utc(self.as_of)
        validate_links(self)
        return self


class Request(Model):
    contract: Contract


class Change(Model):
    node_id: ID
    operation: Literal["remove", "modify"]
    reason: Text


class Proposal(Model):
    baseline_digest: Digest
    changes: Annotated[tuple[Change, ...], Field(min_length=1, max_length=32)]


class ChangeRequest(Model):
    contract: Contract
    proposal: Proposal
