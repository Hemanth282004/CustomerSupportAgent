
import asyncio
import sys

from mcp import Client, StdioServerParameters


async def call_mcp_tool(tool_name: str, arguments: dict):

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server.order_server"]
    )

    async with Client(server_params) as client:

        result = await client.call_tool(
            tool_name,
            arguments
        )

        return result


def run_mcp_tool(tool_name: str, arguments: dict):

    return asyncio.run(
        call_mcp_tool(tool_name, arguments)
    )


if __name__ == "__main__":

    result = run_mcp_tool(
        "lookup_order",
        {"order_id": "ORD1001"}
    )

    print(result)
