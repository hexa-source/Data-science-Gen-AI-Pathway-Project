


from pydantic import BaseModel, Field
from typing import Literal


class feature(BaseModel):
    clean_feedback: str = Field(...)


class outlet(BaseModel):
    course_code: str
    season: Literal["Spring", "Summer", "Fall"]
    rating: int = Field(..., ge=1, le=5)
    clean_feedback: str = Field(...)