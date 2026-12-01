from sqlmodel import Session, select
from models.food import Food, CreateFood, UpdateFood


def create_food_db(session: Session, new_food: CreateFood) -> Food:
    food = Food.model_validate(new_food)
    session.add(food)
    session.commit()
    session.refresh(food)
    return food


def read_all_foods_db(session: Session) -> list[Food]:
    return session.exec(select(Food).where(Food.status == "active")).all()


def read_one_food_db(session: Session, food_id: int) -> Food | None:
    food = session.get(Food, food_id)
    if food is None or food.status != "active":
        return None
    return food


def read_foods_by_user_db(session: Session, user_id: int) -> list[Food]:
    return session.exec(
        select(Food).where(Food.status == "active", Food.user_id == user_id)
    ).all()


def update_food_db(session: Session, food_id: int, data: UpdateFood) -> Food | None:
    food = read_one_food_db(session, food_id)
    if food is None:
        return None
    food.user_id = data.user_id
    food.name = data.name
    food.carbs_g = data.carbs_g
    if data.image_url is not None:
        food.image_url = data.image_url
    session.add(food)
    session.commit()
    session.refresh(food)
    return food


def delete_food_db(session: Session, food_id: int) -> bool:
    food = read_one_food_db(session, food_id)
    if food is None:
        return False
    food.status = "inactive"
    session.add(food)
    session.commit()
    return True