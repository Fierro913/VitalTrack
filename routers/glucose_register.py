from fastapi import APIRouter, Depends, Form, Request, status, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlmodel import Session
from data.db.db_connection import get_session
from data.db.operations.register_operations_db import (
    create_register_db, read_all_registers_db, read_one_register_db, read_registers_by_user_db,
    update_register_db, delete_register_db
)
from data.db.operations.user_operations_db import read_all_users_db, read_one_user_db
from data.db.operations.food_operations_db import read_all_foods_db, read_one_food_db
from models.glucose_register import Register, CreateRegister, UpdateRegister
from templating import templates, wants_html, form_errors

router = APIRouter()


def register_reference_errors(session: Session, data) -> dict:
    '''
    The user must exist and be active. If a food is given, it must exist,
    be active and belong to the same user.
    '''
    errors = {}
    if read_one_user_db(session, data.user_id) is None:
        errors["user_id"] = "Usuario no encontrado"
    elif data.comida_id is not None:
        food = read_one_food_db(session, data.comida_id)
        if food is None or food.user_id != data.user_id:
            errors["comida_id"] = "La comida no existe o no pertenece a este usuario"
    return errors


def check_references(session: Session, data):
    errors = register_reference_errors(session, data)
    if "user_id" in errors:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if "comida_id" in errors:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food not found for this user")


def register_form_page(request: Request, session: Session, title: str, action: str, values: dict,
                       errors: dict, is_edit: bool = False, status_code: int = 200):
    users = read_all_users_db(session)
    owners = {u.id: u for u in users}
    foods = [f for f in read_all_foods_db(session) if f.user_id in owners]
    return templates.TemplateResponse(
        request, "glucose/form.html",
        {"title": title, "action": action, "values": values, "errors": errors, "is_edit": is_edit,
         "users": users, "owners": owners, "foods": foods},
        status_code=status_code
    )


def clean_form_values(user_id, date, glucose_mg_dl, moment, comida_id, notes) -> dict:
    return {"user_id": user_id, "date": date, "glucose_mg_dl": glucose_mg_dl, "moment": moment,
            "comida_id": comida_id or None, "notes": notes.strip()}


# ---------- HTML: forms (these routes go before /{user_id}) ----------

@router.get("/new", include_in_schema=False)
def new_register_form(request: Request, session: Session = Depends(get_session)):
    values = {"user_id": request.query_params.get("user_id")}
    return register_form_page(request, session, "Nueva medición", "/glucose/new", values, {})


@router.post("/new", include_in_schema=False)
def create_register_form(request: Request,
                         user_id: str = Form(""),
                         date: str = Form(""),
                         glucose_mg_dl: str = Form(""),
                         moment: str = Form(""),
                         comida_id: str = Form(""),
                         notes: str = Form(""),
                         session: Session = Depends(get_session)):
    values = clean_form_values(user_id, date, glucose_mg_dl, moment, comida_id, notes)
    errors = {}
    new_register = None
    try:
        new_register = CreateRegister(**values)
    except ValidationError as e:
        errors = form_errors(e)
    if new_register is not None:
        errors = register_reference_errors(session, new_register)
    if errors:
        return register_form_page(request, session, "Nueva medición", "/glucose/new", values, errors, False, 422)
    create_register_db(session, new_register)
    return RedirectResponse("/glucose/?msg=created", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/{register_id}/edit", include_in_schema=False)
def edit_register_form(request: Request, register_id: int, session: Session = Depends(get_session)):
    register = read_one_register_db(session, register_id)
    if register is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Register not found")
    values = {"user_id": register.user_id, "date": register.date.strftime("%Y-%m-%dT%H:%M"),
              "glucose_mg_dl": register.glucose_mg_dl, "moment": register.moment.value,
              "comida_id": register.comida_id, "notes": register.notes}
    return register_form_page(request, session, "Editar medición", f"/glucose/{register_id}/edit",
                              values, {}, True)


@router.post("/{register_id}/edit", include_in_schema=False)
def update_register_form(request: Request, register_id: int,
                         user_id: str = Form(""),
                         date: str = Form(""),
                         glucose_mg_dl: str = Form(""),
                         moment: str = Form(""),
                         comida_id: str = Form(""),
                         notes: str = Form(""),
                         session: Session = Depends(get_session)):
    if read_one_register_db(session, register_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Register not found")
    action = f"/glucose/{register_id}/edit"
    values = clean_form_values(user_id, date, glucose_mg_dl, moment, comida_id, notes)
    errors = {}
    data = None
    try:
        data = UpdateRegister(**values)
    except ValidationError as e:
        errors = form_errors(e)
    if data is not None:
        errors = register_reference_errors(session, data)
    if errors:
        return register_form_page(request, session, "Editar medición", action, values, errors, True, 422)
    update_register_db(session, register_id, data)
    return RedirectResponse("/glucose/?msg=updated", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/{register_id}/delete", include_in_schema=False)
def delete_register_form(register_id: int, session: Session = Depends(get_session)):
    if not delete_register_db(session, register_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Register not found")
    return RedirectResponse("/glucose/?msg=deleted", status_code=status.HTTP_303_SEE_OTHER)


# ---------- API (JSON) and pages (HTML) on the same URLs ----------

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=Register)
def create_register(new_register: CreateRegister, session: Session = Depends(get_session)):
    '''
    Create a glucose measurement (the food is optional)
    '''
    check_references(session, new_register)
    return create_register_db(session, new_register)


@router.get("/", status_code=status.HTTP_200_OK, response_model=list[Register])
def show_all_registers(request: Request, session: Session = Depends(get_session)):
    '''
    Show all active glucose measurements (HTML for browsers, JSON for API clients)
    '''
    registers = read_all_registers_db(session)
    if wants_html(request):
        recent = sorted(registers, key=lambda r: r.date, reverse=True)[:50]
        owners = {u.id: u for u in read_all_users_db(session)}
        foods_by_id = {f.id: f for f in read_all_foods_db(session)}
        return templates.TemplateResponse(request, "glucose/list.html",
                                          {"title": "Mediciones", "registers": recent,
                                           "owners": owners, "foods_by_id": foods_by_id})
    if not registers:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No registers found")
    return registers


@router.get("/{user_id}", status_code=status.HTTP_200_OK, response_model=list[Register])
def show_registers_by_user(user_id: int, session: Session = Depends(get_session)):
    '''
    Show all active glucose measurements of a user
    '''
    if read_one_user_db(session, user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    registers = read_registers_by_user_db(session, user_id)
    if not registers:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No registers found for this user")
    return registers


@router.patch("/{register_id}", status_code=status.HTTP_200_OK, response_model=Register)
def update_register(register_id: int, new_register: UpdateRegister, session: Session = Depends(get_session)):
    '''
    Update an active glucose measurement
    '''
    check_references(session, new_register)
    register = update_register_db(session, register_id, new_register)
    if register is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Register not found")
    return register


@router.delete("/{register_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_register(register_id: int, session: Session = Depends(get_session)):
    '''
    Deactivate a glucose measurement (logical delete)
    '''
    if not delete_register_db(session, register_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Register not found")