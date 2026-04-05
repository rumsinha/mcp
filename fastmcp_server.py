import asyncio
from fastmcp import FastMCP
from typing import Optional
from database import AsyncSessionLocal, settings
import services

mcp = FastMCP(
    name='OlistMCPServer',
    instructions=(
        'Provides tools to query the Olist e-commerce dataset. '
        'Use get_orders, get_customers, and get_order_details to retrieve data.'
    ),
)


@mcp.tool()
async def get_orders(
    limit: int = 10,
    offset: int = 0,
    status: Optional[str] = None,
    customer_id: Optional[str] = None,
) -> list:
    '''
    Fetch orders from the Olist dataset.
    Args:
        limit: Max rows to return (1-1000). Default 10.
        offset: Pagination offset. Default 0.
        status: Filter by order_status (delivered, shipped, canceled, etc.).
        customer_id: Filter by customer UUID.
    Returns: List of order dicts.
    '''
    async with AsyncSessionLocal() as db:
        return await services.fetch_orders(db, limit, offset, status, customer_id)


@mcp.tool()
async def get_customers(
    limit: int = 10,
    offset: int = 0,
    city: Optional[str] = None,
    state: Optional[str] = None,
) -> list:
    '''
    Fetch customers from the Olist dataset.
    Args:
        limit: Max rows to return (1-1000). Default 10.
        offset: Pagination offset. Default 0.
        city: Filter by city name (partial match).
        state: Filter by 2-letter state code (SP, RJ, MG, etc.).
    Returns: List of customer dicts.
    '''
    async with AsyncSessionLocal() as db:
        return await services.fetch_customers(db, limit, offset, city, state)


@mcp.tool()
async def get_order_details(
    limit: int = 10,
    offset: int = 0,
    order_id: Optional[str] = None,
    seller_id: Optional[str] = None,
) -> list:
    '''
    Fetch order line items from the Olist dataset.
    Args:
        limit: Max rows to return (1-1000). Default 10.
        offset: Pagination offset. Default 0.
        order_id: Return all items for a specific order.
        seller_id: Filter by seller UUID.
    Returns: List of order detail dicts.
    '''
    async with AsyncSessionLocal() as db:
        return await services.fetch_order_details(db, limit, offset, order_id, seller_id)


if __name__ == '__main__':
    mcp.run(transport='sse', host=settings.MCP_HOST, port=settings.MCP_PORT)
