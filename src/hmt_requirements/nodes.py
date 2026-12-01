"""Architecture assertions with explicit meaning and typed reference fields."""

from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from .base import ID, Model, Refs, Text
from .vocabulary import PROPERTIES


class Property(Model):
    name: ID
    value: Text


class Node(Model):
    id: ID
    kind: Literal["requirement", "operation", "quality", "entity", "substrate", "dependency", "mode",
                  "transition", "guard", "model", "interface", "design", "verification", "constraint"]
    label: Text
    state: Literal["declared", "unknown", "not_applicable"] = "declared"
    rationale: Text
    properties: Annotated[tuple[Property, ...], Field(max_length=16)]
    source_refs: Refs = ()
    requirement_refs: Refs = ()
    verification_refs: Refs = ()
    substrate_refs: Refs = ()
    constraint_refs: Refs = ()
    guard_refs: Refs = ()

    @model_validator(mode="after")
    def known_properties(self) -> Self:
        names = [p.name for p in self.properties]
        if len(names) != len(set(names)) or set(names) - set(PROPERTIES[self.kind]):
            raise ValueError("duplicate or unknown property")
        return self


class Link(Model):
    source: ID
    target: ID
    relation: Literal["supports", "constrains", "realized_by", "governs", "verified_by", "requires", "transitions_to"]
    rationale: Text


class Facet(Model):
    policy_id: Annotated[str, Field(pattern=r"^RE-00[1-9]$|^RE-01[01]$")]
    node_refs: Refs
    rationale: Text
