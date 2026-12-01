from sqlmodel import Session, select
from models.glucose_register import Register, CreateRegister, UpdateRegister


def create_register_db(session: Session, new_register: CreateRegister) -> Register:
    register = Register.model_validate(new_register)
    session.add(register)
    session.commit()
    session.refresh(register)
    return register


def read_all_registers_db(session: Session) -> list[Register]:
    return session.exec(select(Register).where(Register.status == "active")).all()


def read_one_register_db(session: Session, register_id: int) -> Register | None:
    register = session.get(Register, register_id)
    if register is None or register.status != "active":
        return None
    return register


def read_registers_by_user_db(session: Session, user_id: int) -> list[Register]:
    return session.exec(
        select(Register).where(Register.status == "active", Register.user_id == user_id)
    ).all()


def update_register_db(session: Session, register_id: int, data: UpdateRegister) -> Register | None:
    register = read_one_register_db(session, register_id)
    if register is None:
        return None
    register.user_id = data.user_id
    register.date = data.date
    register.glucose_mg_dl = data.glucose_mg_dl
    register.moment = data.moment
    register.comida_id = data.comida_id
    register.notes = data.notes
    session.add(register)
    session.commit()
    session.refresh(register)
    return register


def delete_register_db(session: Session, register_id: int) -> bool:
    register = read_one_register_db(session, register_id)
    if register is None:
        return False
    register.status = "inactive"
    session.add(register)
    session.commit()
    return True