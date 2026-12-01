from typing import Optional
from pydantic import EmailStr
from sqlmodel import SQLModel, Field
from enums.id_type import IdType
from enums.Diabetes_type import DiabetesType


class UserBase(SQLModel):
    id_type: IdType
    id_number: str = Field(min_length=1, unique=True)
    name: str = Field(min_length=1)
    email: EmailStr
    diabetes_type: DiabetesType


class CreateUser(UserBase):
    pass


class UpdateUser(UserBase):
    pass


class User(UserBase, table=True):
    __tablename__ = "users"
    id: Optional[int] = Field(default=None, primary_key=True)
    status: str = "active"