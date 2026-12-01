from fastapi import APIRouter, Depends, Form, Request, status, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlmodel import Session
from data.db.db_connection import get_session
from data.db.operations.user_operations_db import (
    create_user_db, read_all_users_db, read_one_user_db, read_user_by_id_number_db,
    read_users_by_diabetes_type_db, update_user_db, delete_user_db
)
from data.db.operations.food_operations_db import read_foods_by_user_db
from data.db.operations.register_operations_db import read_registers_by_user_db
from enums.Diabetes_type import DiabetesType
from models.user import User, CreateUser, UpdateUser
from templating import templates, wants_html, form_errors

router = APIRouter()


def user_form_page(request: Request, title: str, action: str, values: dict, errors: dict,
                   is_edit: bool = False, status_code: int = 200):
    return templates.TemplateResponse(
        request, "users/form.html",
        {"title": title, "action": action, "values": values, "errors": errors, "is_edit": is_edit},
        status_code=status_code
    )


# ---------- HTML: forms (these routes go before /{user_id}) ----------

@router.get("/new", include_in_schema=False)
def new_user_form(request: Request):
    return user_form_page(request, "Nuevo usuario", "/users/new", {}, {})


@router.post("/new", include_in_schema=False)
def create_user_form(request: Request,
                     id_type: str = Form(""),
                     id_number: str = Form(""),
                     name: str = Form(""),
                     email: str = Form(""),
                     diabetes_type: str = Form(""),
                     session: Session = Depends(get_session)):
    values = {"id_type": id_type, "id_number": id_number.strip(), "name": name.strip(),
              "email": email.strip(), "diabetes_type": diabetes_type}
    try:
        new_user = CreateUser(**values)
    except ValidationError as e:
        return user_form_page(request, "Nuevo usuario", "/users/new", values, form_errors(e), status_code=422)
    if read_user_by_id_number_db(session, new_user.id_number) is not None:
        errors = {"id_number": "Ya existe un usuario con este número de documento"}
        return user_form_page(request, "Nuevo usuario", "/users/new", values, errors, status_code=409)
    create_user_db(session, new_user)
    return RedirectResponse("/users/?msg=created", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/{user_id}/edit", include_in_schema=False)
def edit_user_form(request: Request, user_id: int, session: Session = Depends(get_session)):
    user = read_one_user_db(session, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    values = {"id_type": user.id_type.value, "id_number": user.id_number, "name": user.name,
              "email": user.email, "diabetes_type": user.diabetes_type.value}
    return user_form_page(request, "Editar usuario", f"/users/{user_id}/edit", values, {}, is_edit=True)


@router.post("/{user_id}/edit", include_in_schema=False)
def update_user_form(request: Request, user_id: int,
                     id_type: str = Form(""),
                     id_number: str = Form(""),
                     name: str = Form(""),
                     email: str = Form(""),
                     diabetes_type: str = Form(""),
                     session: Session = Depends(get_session)):
    if read_one_user_db(session, user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    action = f"/users/{user_id}/edit"
    values = {"id_type": id_type, "id_number": id_number.strip(), "name": name.strip(),
              "email": email.strip(), "diabetes_type": diabetes_type}
    try:
        data = UpdateUser(**values)
    except ValidationError as e:
        return user_form_page(request, "Editar usuario", action, values, form_errors(e), True, 422)
    existing = read_user_by_id_number_db(session, data.id_number)
    if existing is not None and existing.id != user_id:
        errors = {"id_number": "Ya existe un usuario con este número de documento"}
        return user_form_page(request, "Editar usuario", action, values, errors, True, 409)
    update_user_db(session, user_id, data)
    return RedirectResponse(f"/users/{user_id}?msg=updated", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/{user_id}/delete", include_in_schema=False)
def delete_user_form(user_id: int, session: Session = Depends(get_session)):
    if not delete_user_db(session, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return RedirectResponse("/users/?msg=deleted", status_code=status.HTTP_303_SEE_OTHER)


# ---------- API (JSON) and pages (HTML) on the same URLs ----------

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=User)
def create_user(new_user: CreateUser, session: Session = Depends(get_session)):
    '''
    Create a new user in the platform
    '''
    if read_user_by_id_number_db(session, new_user.id_number) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")
    return create_user_db(session, new_user)


@router.get("/", status_code=status.HTTP_200_OK, response_model=list[User])
def show_all_users(request: Request, session: Session = Depends(get_session)):
    '''
    Show all active users in the platform (HTML for browsers, JSON for API clients)
    '''
    users = read_all_users_db(session)
    if wants_html(request):
        return templates.TemplateResponse(request, "users/list.html",
                                          {"title": "Usuarios", "users": users, "current_filter": None})
    if not users:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No users found")
    return users


@router.get("/diabetes/{diabetes_type}", status_code=status.HTTP_200_OK, response_model=list[User])
def show_users_by_diabetes_type(request: Request, diabetes_type: DiabetesType,
                                session: Session = Depends(get_session)):
    '''
    Show all active users with a diabetes type (HTML for browsers, JSON for API clients)
    '''
    users = read_users_by_diabetes_type_db(session, diabetes_type)
    if wants_html(request):
        return templates.TemplateResponse(request, "users/list.html",
                                          {"title": "Usuarios", "users": users, "current_filter": diabetes_type.value})
    if not users:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No users found for this diabetes type")
    return users


@router.get("/{user_id}", status_code=status.HTTP_200_OK, response_model=User)
def show_one_user(request: Request, user_id: int, session: Session = Depends(get_session)):
    '''
    Show one active user in the platform (HTML for browsers, JSON for API clients)
    '''
    user = read_one_user_db(session, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if wants_html(request):
        foods = read_foods_by_user_db(session, user_id)
        registers = read_registers_by_user_db(session, user_id)
        values = [r.glucose_mg_dl for r in registers]
        stats = {"total": len(values), "average": None, "in_range": None}
        if values:
            stats["average"] = round(sum(values) / len(values), 1)
            stats["in_range"] = round(100 * len([v for v in values if 70 <= v <= 180]) / len(values))
        recent = sorted(registers, key=lambda r: r.date, reverse=True)[:10]
        return templates.TemplateResponse(request, "users/detail.html",
                                          {"title": user.name, "user": user, "foods": foods,
                                           "recent": recent, "stats": stats})
    return user


@router.patch("/{user_id}", status_code=status.HTTP_200_OK, response_model=User)
def update_user(user_id: int, new_user: UpdateUser, session: Session = Depends(get_session)):
    '''
    Update an active user in the platform
    '''
    if read_one_user_db(session, user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    existing = read_user_by_id_number_db(session, new_user.id_number)
    if existing is not None and existing.id != user_id:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")
    return update_user_db(session, user_id, new_user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, session: Session = Depends(get_session)):
    '''
    Deactivate a user in the platform (logical delete)
    '''
    if not delete_user_db(session, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")