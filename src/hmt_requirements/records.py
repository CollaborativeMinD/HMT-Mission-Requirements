"""Inert source quotations and submitted execution records."""

from typing import Annotated, Literal

from pydantic import Field, field_validator

from .base import ID, Digest, Model, Text, utc


class Source(Model):
    id: ID
    label: Text
    locator: Text
    content: Annotated[str, Field(max_length=16000)] | None = None
    quote: Text | None = None
    sha256: Digest | None = None


class Evidence(Model):
    id: ID
    verification_id: ID
    baseline: Text
    environment: ID
    captured_at: Annotated[str, Field(max_length=40)]
    source_ref: Text
    content: Annotated[str, Field(min_length=1, max_length=16000)]
    sha256: Digest

    @field_validator("captured_at")
    @classmethod
    def time(cls, value):
        utc(value)
        return value


class Witness(Model):
    verification_id: ID
    actual: Text
    method: Literal["executed", "narrative"]
    producer: Text
    run_id: ID
    case_id: Text
