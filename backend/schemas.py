from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator

class QuoteCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    text: str = Field(min_length=3, max_length=1200)
    author: str = Field(default='Unknown', min_length=1, max_length=120)
    category: str = Field(default='General', min_length=1, max_length=80)
class QuoteUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    text: str | None = Field(default=None,min_length=3,max_length=1200)
    author: str | None = Field(default=None,min_length=1,max_length=120)
    category: str | None = Field(default=None,min_length=1,max_length=80)
    @field_validator('text','author','category')
    @classmethod
    def not_null(cls, v):
        if v is None: raise ValueError('Explicit null is not allowed')
        return v
class QuoteResponse(QuoteCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    likes: int
    created_at: datetime | None
