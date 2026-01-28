from __future__ import annotations
from typing import List, Tuple
from pydantic import BaseModel, Field, field_validator

class UsageItem(BaseModel):
    app_name: str = Field(..., min_length=1)
    duration: str = Field(..., description="e.g., '1h 23m' or '45m'")
    rank: int = Field(..., ge=1)

    @field_validator("app_name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        return v.strip()

class UsageList(BaseModel):
    items: List[UsageItem]

    @field_validator("items")
    @classmethod
    def unique_ranks(cls, v: List[UsageItem]) -> List[UsageItem]:
        ranks = [x.rank for x in v]
        if len(ranks) != len(set(ranks)):
            raise ValueError("Duplicate ranks detected in usage items.")
        return v

class PlacementItem(BaseModel):
    app_name: str = Field(..., min_length=1)
    row: int = Field(..., ge=0)
    col: int = Field(..., ge=0)

class PlacementList(BaseModel):
    items: List[PlacementItem]
