from fastapi import FastAPI, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from database import get_db
import services

app = FastAPI(
    title='Olist Data API',
    description='REST access to the Olist PostgreSQL dataset',
    version='2.0.0',
)

@app.get('/health')
async def health(): return {'status': 'ok'}


@app.get('/orders', response_model=List[dict])
async def get_orders(
    limit: int = Query(10, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    status: Optional[str] = Query(None),
    customer_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    '''Return paginated orders, optionally filtered by status or customer.'''
    return await services.fetch_orders(db, limit, offset, status, customer_id)


@app.get('/customers', response_model=List[dict])
async def get_customers(
    limit: int = Query(10, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    city: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    '''Return paginated customers, optionally filtered by city or state.'''
    return await services.fetch_customers(db, limit, offset, city, state)


@app.get('/order_details', response_model=List[dict])
async def get_order_details(
    limit: int = Query(10, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    order_id: Optional[str] = Query(None),
    seller_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    '''Return paginated order detail line items.'''
    return await services.fetch_order_details(db, limit, offset, order_id, seller_id)
