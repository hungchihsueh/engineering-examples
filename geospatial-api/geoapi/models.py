from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

DEMO_BOUNDS = (120.0, 22.0, 123.0, 26.0)
MAX_SPAN = 0.5
MAX_ID = 2**63 - 1


class PageParams(BaseModel):
    model_config = ConfigDict(extra="forbid")
    after_id: int = Field(0, ge=0, le=MAX_ID)
    limit: int = Field(20, ge=1, le=100)


class OverlapParams(PageParams):
    west: float = Field(ge=DEMO_BOUNDS[0], le=DEMO_BOUNDS[2], allow_inf_nan=False)
    south: float = Field(ge=DEMO_BOUNDS[1], le=DEMO_BOUNDS[3], allow_inf_nan=False)
    east: float = Field(ge=DEMO_BOUNDS[0], le=DEMO_BOUNDS[2], allow_inf_nan=False)
    north: float = Field(ge=DEMO_BOUNDS[1], le=DEMO_BOUNDS[3], allow_inf_nan=False)

    @model_validator(mode="after")
    def validate_box(self) -> Self:
        if not (0 < self.east - self.west <= MAX_SPAN and 0 < self.north - self.south <= MAX_SPAN):
            raise ValueError("Use west < east, south < north and a span at most 0.5° per axis")
        return self


class Zone(BaseModel):
    id: int
    name: str


class Overlap(Zone):
    overlap_m2: float = Field(ge=0)


class Page[T: Zone](BaseModel):
    items: list[T]
    next_after_id: int | None = None


def page_of[T: Zone](items: list[T], limit: int) -> Page[T]:
    visible = items[:limit]
    return Page[T](items=visible, next_after_id=visible[-1].id if len(items) > limit else None)
