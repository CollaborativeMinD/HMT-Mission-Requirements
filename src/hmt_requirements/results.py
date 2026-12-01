"""Published output envelopes; nested projections retain complete records."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class Output(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Assessment(Output):
    schema_version: Literal["1.0"]
    project_id: str
    plan_status: Literal["STRUCTURALLY_COMPLETE", "GAPS"]
    findings: list[dict[str, Any]]
    sources: list[dict[str, Any]]
    observations: list[dict[str, Any]]
    trade_study: dict[str, Any]
    graph: dict[str, Any]
    contract: dict[str, Any]
    admission_authorized: Literal[False]
    security_certification: Literal[False]
    limitations: list[str]


class Comparison(Output):
    trade_study: dict[str, Any]


class Impact(Output):
    baseline_digest: str
    hypothetical: Literal[True]
    baseline_modified: Literal[False]
    changes: list[dict[str, Any]]
    paths: dict[str, list[str]]
    affected_ids: list[str]
    verification_ids: list[str]
    limitation: str


class Report(Output):
    assessment: Assessment
    markdown: str
    html: str
