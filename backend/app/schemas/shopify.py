from pydantic import BaseModel
from typing import List, Optional


class LineItem(BaseModel):
    sku: Optional[str]
    variant_id: Optional[int]
    quantity: Optional[int]


class Customer(BaseModel):
    first_name: Optional[str]


class ShopifyOrderWebhook(BaseModel):
    id: int
    email: Optional[str]
    phone: Optional[str]
    financial_status: Optional[str]
    gateway: Optional[str]
    payment_gateway_names: Optional[List[str]]
    cancelled_at: Optional[str] = None

    customer: Optional[Customer]
    line_items: List[LineItem]