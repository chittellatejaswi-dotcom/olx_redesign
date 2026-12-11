from decimal import Decimal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)


class AdSuggestion(BaseModel):
    id: str
    title: str
    price: Decimal
    price_label: str
    city: str


class ChatResponse(BaseModel):
    reply: str
    ads: list[AdSuggestion] = []
