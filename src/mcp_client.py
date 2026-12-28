
import asyncio
import sys

from mcp import Client, StdioServerParameters

async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server.order_server"]
    )

    async with Client(server_params) as client:

        # Discover tools
        tools = await client.list_tools()

        print("Available tools:")
        for tool in tools.tools:
            print("-", tool.name)

        # Invoke lookup_order
        result = await client.call_tool(
            "execute_refund",
            {"order_id": "ORD1001",
             "approved": False}
        )

        print("\nRefund Execution Result:")
        print(result)


if __name__ == "__main__":
    asyncio.run(main())
