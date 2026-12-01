"""Read-only stdio MCP with fresh validation and no target access."""

import asyncio

from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from mcp.types import CallToolResult, TextContent, Tool, ToolAnnotations

from .codec import MAX_BYTES, canonical
from .contract import ChangeRequest, Request
from .engine import evaluate
from .impact import analyze
from .reports import report
from .results import Assessment, Comparison, Impact, Report
from .study import evaluate as compare

TOOLS = {
    "inspect_requirements": (Request, Assessment, lambda r: evaluate(r.contract), "Inspect plan structure and submitted observations."),
    "evaluate_trade_study": (Request, Comparison, lambda r: {"trade_study": compare(r.contract)}, "Retain and review the complete comparison matrix."),
    "analyze_change_impact": (ChangeRequest, Impact, lambda r: analyze(r.contract, r.proposal), "Project declared downstream impacts without changing the baseline."),
    "emit_architecture_report": (Request, Report, lambda r: report(r.contract), "Return self-contained JSON, Markdown and interactive HTML."),
}


def error(code):
    return CallToolResult(isError=True, content=[TextContent(type="text", text=code)])


def dispatch(name, arguments):
    if name not in TOOLS:
        return error("UNKNOWN_TOOL")
    try:
        raw = canonical(arguments)
        if len(raw.encode()) > MAX_BYTES:
            return error("INPUT_TOO_LARGE")
        request_type, output_type, action, _ = TOOLS[name]
        result = action(request_type.model_validate_json(raw))
        payload = output_type.model_validate(result).model_dump(mode="json")
        return CallToolResult(isError=False, structuredContent=payload,
                              content=[TextContent(type="text", text=canonical(payload))])
    except (ValueError, TypeError, RecursionError):
        return error("INVALID_CONTRACT")


def create_server():
    server = Server("hmt-mission-requirements")

    @server.list_tools()
    async def list_tools():
        return [Tool(name=name, description=entry[3], inputSchema=entry[0].model_json_schema(),
                     outputSchema=entry[1].model_json_schema(), annotations=ToolAnnotations(
                         readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False))
                for name, entry in TOOLS.items()]

    @server.call_tool(validate_input=False)
    async def call_tool(name, arguments):
        return dispatch(name, arguments)

    return server


async def run():
    server = create_server()
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


def main():
    asyncio.run(run())


if __name__ == "__main__":
    main()
