import asyncio
import json
from fastmcp import Client

MCP_SERVER_URL = "http://localhost:8001/sse"

async def main():
    async with Client(MCP_SERVER_URL) as client:

        # ── 1. Tool discovery ────────────────────────────────────────
        print("\n=== Discovered MCP Tools ===\n")
        tools = await client.list_tools()
        for tool in tools:
            print(f"  {tool.name}: {tool.description}\n")

        # ── 2. Invoke get_orders ─────────────────────────────────────
        print("\n=== get_orders (limit=5, status=delivered) ===\n")
        result = await client.call_tool("get_orders", {"limit": 5, "status": "delivered"})
        orders = result.content[0].text if hasattr(result, 'content') else result[0].text
        for row in json.loads(orders):
            print(f"  {row['order_id'][:8]}... | {row['order_status']} | {row['order_purchase_timestamp']}")

        # ── 3. Invoke get_customers ──────────────────────────────────
        print("\n=== get_customers (limit=5, state=SP) ===\n")
        result = await client.call_tool("get_customers", {"limit": 5, "state": "SP"})
        customers = result.content[0].text if hasattr(result, 'content') else result[0].text
        for row in json.loads(customers):
            print(f"  {row['customer_id'][:8]}... | {row['customer_city']} | {row['customer_state']}")

        # ── 4. Invoke get_order_details ──────────────────────────────
        print("\n=== get_order_details (limit=5) ===\n")
        result = await client.call_tool("get_order_details", {"limit": 5})
        items = result.content[0].text if hasattr(result, 'content') else result[0].text
        for row in json.loads(items):
            print(f"  {row['order_id'][:8]}... | item {row['order_item_id']} | R${float(row['price']):.2f}")

if __name__ == "__main__":
    asyncio.run(main())