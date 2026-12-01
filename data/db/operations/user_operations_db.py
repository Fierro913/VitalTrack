from sqlmodel import Session, select
from enums.Diabetes_type import DiabetesType
from models.user import User, CreateUser, UpdateUser


def create_user_db(session: Session, new_user: CreateUser) -> User:
    user = User.model_validate(new_user)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def read_all_users_db(session: Session) -> list[User]:
    return session.exec(select(User).where(User.status == "active")).all()


def read_one_user_db(session: Session, user_id: int) -> User | None:
    user = session.get(User, user_id)
    if user is None or user.status != "active":
        return None
    return user


def read_user_by_id_number_db(session: Session, id_number: str) -> User | None:
    # Busca en todos los usuarios (activos e inactivos) porque id_number es único
    return session.exec(select(User).where(User.id_number == id_number)).first()


def read_users_by_diabetes_type_db(session: Session, diabetes_type: DiabetesType) -> list[User]:
    return session.exec(
        select(User).where(User.status == "active", User.diabetes_type == diabetes_type)
    ).all()


def update_user_db(session: Session, user_id: int, data: UpdateUser) -> User | None:
    user = read_one_user_db(session, user_id)
    if user is None:
        return None
    user.id_type = data.id_type
    user.id_number = data.id_number
    user.name = data.name
    user.email = data.email
    user.diabetes_type = data.diabetes_type
    user.image_url = data.image_url
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def delete_user_db(session: Session, user_id: int) -> bool:
    user = read_one_user_db(session, user_id)
    if user is None:
        return False
    user.status = "inactive"
    session.add(user)
    session.commit()
    return True