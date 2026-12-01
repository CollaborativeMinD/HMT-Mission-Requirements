import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from hmt_requirements.graph import build
from hmt_requirements.server import TOOLS, dispatch


def test_dispatch_limits(raw):
    assert dispatch("invalid", {}).isError
    assert dispatch("inspect_requirements", {"secret": "do not echo"}).content[0].text == "INVALID_CONTRACT"
    assert dispatch("inspect_requirements", {"x": "a" * 1048576}).content[0].text == "INPUT_TOO_LARGE"
    assert dispatch("inspect_requirements", {"x": float("nan")}).isError
    assert not dispatch("inspect_requirements", {"contract": raw}).isError


def test_real_stdio(raw, contract):
    async def run():
        params = StdioServerParameters(command=sys.executable, args=["-m", "hmt_requirements.server"])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                listing = await session.list_tools()
                assert {t.name for t in listing.tools} == set(TOOLS)
                assert all(t.annotations.readOnlyHint and not t.annotations.openWorldHint for t in listing.tools)
                for name in TOOLS:
                    payload = {"contract": raw}
                    if name == "analyze_change_impact":
                        payload["proposal"] = {"baseline_digest": build(contract)["baseline_digest"],
                            "changes": [{"node_id": "G_digest", "operation": "remove", "reason": "test"}]}
                    result = await session.call_tool(name, payload)
                    assert not result.isError
                    assert result.structuredContent
                bad = await session.call_tool("inspect_requirements", {"contract": {"secret": "do not echo"}})
                assert bad.isError and "do not echo" not in str(bad)
                first = await session.call_tool("inspect_requirements", {"contract": raw})
                second = await session.call_tool("inspect_requirements", {"contract": raw})
                assert first.structuredContent == second.structuredContent
    asyncio.run(run())
