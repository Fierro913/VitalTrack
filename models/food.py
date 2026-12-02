from typing import Optional
from sqlmodel import SQLModel, Field


class FoodBase(SQLModel):
    user_id: int = Field(foreign_key="users.id")
    name: str = Field(min_length=1, max_length=500)
    carbs_g: float = Field(ge=0)
    image_url: Optional[str] = None


class CreateFood(FoodBase):
    pass


class UpdateFood(FoodBase):
    pass


class Food(FoodBase, table=True):
    __tablename__ = "foods"
    id: Optional[int] = Field(default=None, primary_key=True)
    status: str = "active"