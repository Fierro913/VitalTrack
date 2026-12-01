from typing import Optional
from pydantic import NaiveDatetime
from sqlmodel import SQLModel, Field
from enums.day_moment import Moment


class RegisterBase(SQLModel):
    user_id: int = Field(foreign_key="users.id")
    date: NaiveDatetime
    glucose_mg_dl: float = Field(gt=0, le=1000)
    moment: Moment
    comida_id: Optional[int] = Field(default=None, foreign_key="foods.id")
    notes: str


class CreateRegister(RegisterBase):
    pass


class UpdateRegister(RegisterBase):
    pass


class Register(RegisterBase, table=True):
    __tablename__ = "glucose_registers"
    id: Optional[int] = Field(default=None, primary_key=True)
    status: str = "active"