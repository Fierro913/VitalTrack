from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlmodel import Session
from data.db.db_connection import get_session
from data.db.operations.food_operations_db import (
    create_food_db, read_all_foods_db, read_one_food_db, read_foods_by_user_db,
    update_food_db, delete_food_db
)
from data.db.operations.user_operations_db import read_all_users_db, read_one_user_db
from data.image_storage import save_image
from models.food import Food, CreateFood, UpdateFood
from templating import templates, wants_html, form_errors

router = APIRouter()


def food_form_page(request: Request, session: Session, title: str, action: str, values: dict,
                   errors: dict, is_edit: bool = False, status_code: int = 200, image_url: str | None = None):
    users = read_all_users_db(session)
    return templates.TemplateResponse(
        request, "foods/form.html",
        {"title": title, "action": action, "values": values, "errors": errors,
         "is_edit": is_edit, "users": users, "image_url": image_url},
        status_code=status_code
    )


def has_file(image: UploadFile | None) -> bool:
    return image is not None and bool(image.filename)


# ---------- HTML: forms (these routes go before /{user_id}) ----------

@router.get("/new", include_in_schema=False)
def new_food_form(request: Request, session: Session = Depends(get_session)):
    values = {"user_id": request.query_params.get("user_id")}
    return food_form_page(request, session, "Nueva comida", "/foods/new", values, {})


@router.post("/new", include_in_schema=False)
def create_food_form(request: Request,
                     user_id: str = Form(""),
                     name: str = Form(""),
                     carbs_g: str = Form(""),
                     image: UploadFile | None = File(None),
                     session: Session = Depends(get_session)):
    values = {"user_id": user_id, "name": name.strip(), "carbs_g": carbs_g}
    errors = {}
    new_food = None
    try:
        new_food = CreateFood(**values)
    except ValidationError as e:
        errors = form_errors(e)
    if new_food is not None and read_one_user_db(session, new_food.user_id) is None:
        errors["user_id"] = "Usuario no encontrado"
    if not has_file(image):
        errors["image"] = "Selecciona una foto de la comida"
    if not errors:
        try:
            new_food.image_url = save_image(image, "foods")
        except HTTPException as e:
            errors["image"] = e.detail
    if errors:
        return food_form_page(request, session, "Nueva comida", "/foods/new", values, errors, False, 422)
    create_food_db(session, new_food)
    return RedirectResponse("/foods/?msg=created", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/{food_id}/edit", include_in_schema=False)
def edit_food_form(request: Request, food_id: int, session: Session = Depends(get_session)):
    food = read_one_food_db(session, food_id)
    if food is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food not found")
    values = {"user_id": food.user_id, "name": food.name, "carbs_g": food.carbs_g}
    return food_form_page(request, session, "Editar comida", f"/foods/{food_id}/edit", values, {}, True,
                          image_url=food.image_url)


@router.post("/{food_id}/edit", include_in_schema=False)
def update_food_form(request: Request, food_id: int,
                     user_id: str = Form(""),
                     name: str = Form(""),
                     carbs_g: str = Form(""),
                     image: UploadFile | None = File(None),
                     session: Session = Depends(get_session)):
    current = read_one_food_db(session, food_id)
    if current is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food not found")
    action = f"/foods/{food_id}/edit"
    values = {"user_id": user_id, "name": name.strip(), "carbs_g": carbs_g}
    errors = {}
    data = None
    try:
        data = UpdateFood(**values)
    except ValidationError as e:
        errors = form_errors(e)
    if data is not None and read_one_user_db(session, data.user_id) is None:
        errors["user_id"] = "Usuario no encontrado"
    if not errors and has_file(image):
        try:
            data.image_url = save_image(image, "foods")
        except HTTPException as e:
            errors["image"] = e.detail
    if errors:
        return food_form_page(request, session, "Editar comida", action, values, errors, True, 422,
                              image_url=current.image_url)
    update_food_db(session, food_id, data)
    return RedirectResponse("/foods/?msg=updated", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/{food_id}/delete", include_in_schema=False)
def delete_food_form(food_id: int, session: Session = Depends(get_session)):
    if not delete_food_db(session, food_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food not found")
    return RedirectResponse("/foods/?msg=deleted", status_code=status.HTTP_303_SEE_OTHER)


# ---------- API (JSON) and pages (HTML) on the same URLs ----------

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=Food)
def create_food(new_food: CreateFood, session: Session = Depends(get_session)):
    '''
    Create a food for an active user
    '''
    if read_one_user_db(session, new_food.user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return create_food_db(session, new_food)


@router.get("/", status_code=status.HTTP_200_OK, response_model=list[Food])
def show_all_foods(request: Request, session: Session = Depends(get_session)):
    '''
    Show all active foods (HTML for browsers, JSON for API clients)
    '''
    foods = read_all_foods_db(session)
    if wants_html(request):
        owners = {u.id: u for u in read_all_users_db(session)}
        return templates.TemplateResponse(request, "foods/list.html",
                                          {"title": "Comidas", "foods": foods, "owners": owners})
    if not foods:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No foods found")
    return foods


@router.get("/{user_id}", status_code=status.HTTP_200_OK, response_model=list[Food])
def show_foods_by_user(user_id: int, session: Session = Depends(get_session)):
    '''
    Show all active foods of a user
    '''
    if read_one_user_db(session, user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    foods = read_foods_by_user_db(session, user_id)
    if not foods:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No foods found for this user")
    return foods


@router.patch("/{food_id}", status_code=status.HTTP_200_OK, response_model=Food)
def update_food(food_id: int, new_food: UpdateFood, session: Session = Depends(get_session)):
    '''
    Update an active food (if image_url is not sent, the current photo is kept)
    '''
    if read_one_user_db(session, new_food.user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    food = update_food_db(session, food_id, new_food)
    if food is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food not found")
    return food


@router.delete("/{food_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_food(food_id: int, session: Session = Depends(get_session)):
    '''
    Deactivate a food (logical delete)
    '''
    if not delete_food_db(session, food_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food not found")