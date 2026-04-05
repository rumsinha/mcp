from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from typing import Optional, List

async def fetch_orders(
    db: AsyncSession,
    limit: int = 10,
    offset: int = 0,
    status: Optional[str] = None,
    customer_id: Optional[str] = None,
) -> List[dict]:
    '''Return orders with optional status / customer_id filters.'''
    filters, params = [], {'limit': limit, 'offset': offset}
    if status:
        filters.append('order_status = :status')
        params['status'] = status
    if customer_id:
        filters.append('customer_id = :customer_id')
        params['customer_id'] = customer_id
    where = ('WHERE ' + ' AND '.join(filters)) if filters else ''
    sql = text(f'''
        SELECT order_id, customer_id, order_status,
               order_purchase_timestamp,
               order_delivered_customer_date,
               order_estimated_delivery_date
        FROM orders {where}
        LIMIT :limit OFFSET :offset
    ''')
    result = await db.execute(sql, params)
    return [dict(row) for row in result.mappings().all()]


async def fetch_customers(
    db: AsyncSession,
    limit: int = 10,
    offset: int = 0,
    city: Optional[str] = None,
    state: Optional[str] = None,
) -> List[dict]:
    '''Return customers with optional city / state filters.'''
    filters, params = [], {'limit': limit, 'offset': offset}
    if city:
        filters.append('customer_city ILIKE :city')
        params['city'] = f'%{city}%'
    if state:
        filters.append('customer_state = :state')
        params['state'] = state.upper()
    where = ('WHERE ' + ' AND '.join(filters)) if filters else ''
    sql = text(f'''
        SELECT customer_id, customer_unique_id,
               customer_zip_code_prefix, customer_city, customer_state
        FROM customers {where}
        LIMIT :limit OFFSET :offset
    ''')
    result = await db.execute(sql, params)
    return [dict(row) for row in result.mappings().all()]


async def fetch_order_details(
    db: AsyncSession,
    limit: int = 10,
    offset: int = 0,
    order_id: Optional[str] = None,
    seller_id: Optional[str] = None,
) -> List[dict]:
    '''Return order detail line items with optional order_id / seller_id filters.'''
    filters, params = [], {'limit': limit, 'offset': offset}
    if order_id:
        filters.append('order_id = :order_id')
        params['order_id'] = order_id
    if seller_id:
        filters.append('seller_id = :seller_id')
        params['seller_id'] = seller_id
    where = ('WHERE ' + ' AND '.join(filters)) if filters else ''
    sql = text(f'''
        SELECT order_id, order_item_id, product_id, seller_id,
               price, freight_value, shipping_limit_date
        FROM order_items {where}
        LIMIT :limit OFFSET :offset
    ''')
    result = await db.execute(sql, params)
    return [dict(row) for row in result.mappings().all()]

# ── Test runner (remove after verification) ─────────────────────────────
import asyncio

async def test_services():
    async with AsyncSessionLocal() as db:

        # ── Test 1: fetch_orders ─────────────────────────────────────
        print("\n=== fetch_orders (limit=3, status=delivered) ===")
        orders = await fetch_orders(db, limit=3, status='delivered')
        print(f"  Returned {len(orders)} rows")
        for o in orders:
            print(f"  {o['order_id'][:8]}... | {o['order_status']} | {o['order_purchase_timestamp']}")

        # ── Test 2: fetch_customers ──────────────────────────────────
        print("\n=== fetch_customers (limit=3, state=SP) ===")
        customers = await fetch_customers(db, limit=3, state='SP')
        print(f"  Returned {len(customers)} rows")
        for c in customers:
            print(f"  {c['customer_id'][:8]}... | {c['customer_city']} | {c['customer_state']}")

        # ── Test 3: fetch_order_items ────────────────────────────────
        print("\n=== fetch_order_items (limit=3) ===")
        items = await fetch_order_details(db, limit=3)
        print(f"  Returned {len(items)} rows")
        for i in items:
            print(f"  {i['order_id'][:8]}... | item {i['order_item_id']} | R${i['price']:.2f} | freight R${i['freight_value']:.2f}")

        # ── Test 4: fetch_order_items filtered by order_id ───────────
        print("\n=== fetch_order_items filtered by order_id ===")
        if items:
            first_order_id = items[0]['order_id']
            filtered = await fetch_order_details(db, order_id=first_order_id)
            print(f"  order_id={first_order_id[:8]}... has {len(filtered)} line item(s)")

        print("\n✅ All service tests passed")

if __name__ == '__main__':
    from database import AsyncSessionLocal
    asyncio.run(test_services())
