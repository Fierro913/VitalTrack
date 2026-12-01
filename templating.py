from pathlib import Path
from fastapi import Request
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from enums.Diabetes_type import DiabetesType
from enums.day_moment import Moment
from enums.id_type import IdType

BASE_DIR = Path(__file__).resolve().parent

templates = Jinja2Templates(directory=BASE_DIR / "templates")

# Textos en español para mostrar los valores de los enums
LABELS = {
    "CEDULA": "Cédula",
    "PASAPORTE": "Pasaporte",
    "TARJETA_DE_ID": "Tarjeta de identidad",
    "EXTRAJERIA": "Cédula de extranjería",
    "tipo_1": "Tipo 1",
    "tipo_2": "Tipo 2",
    "gestacional": "Gestacional",
    "otro": "Otro",
    "ayunas": "En ayunas",
    "antes_comida": "Antes de comer",
    "despues_comida": "Después de comer",
    "antes_dormir": "Antes de dormir",
}


def label(value) -> str:
    value = getattr(value, "value", value)
    return LABELS.get(value, str(value))


def glucose_level(value: float):
    '''
    Reference ranges (mg/dL): below 70 low, 70 to 180 in range, above 180 high
    '''
    if value < 70:
        return "Baja", "is-info"
    if value > 180:
        return "Alta", "is-danger"
    return "En rango", "is-success"


def wants_html(request: Request) -> bool:
    '''
    Browsers ask for text/html. Swagger, curl and other clients get JSON.
    '''
    return "text/html" in request.headers.get("accept", "")


def form_errors(error: ValidationError) -> dict:
    '''
    Converts a pydantic ValidationError into {field: message in Spanish}
    '''
    errors = {}
    for item in error.errors():
        field = str(item["loc"][0]) if item["loc"] else "form"
        if field in errors:
            continue
        kind = item["type"]
        ctx = item.get("ctx", {})
        if kind == "missing":
            message = "Este campo es obligatorio"
        elif kind == "string_too_short":
            message = "Este campo no puede estar vacío"
        elif kind == "greater_than":
            message = f"Debe ser mayor que {ctx.get('gt')}"
        elif kind == "greater_than_equal":
            message = f"Debe ser mayor o igual a {ctx.get('ge')}"
        elif kind == "less_than_equal":
            message = f"Debe ser menor o igual a {ctx.get('le')}"
        elif kind in ("int_parsing", "int_type"):
            message = "Selecciona una opción válida" if field.endswith("_id") else "Debe ser un número entero"
        elif kind in ("float_parsing", "float_type"):
            message = "Debe ser un número"
        elif kind == "enum":
            message = "Selecciona una opción válida"
        elif kind.startswith("datetime"):
            message = "Fecha y hora no válidas"
        elif field == "email":
            message = "Correo electrónico no válido"
        else:
            message = "Valor no válido"
        errors[field] = message
    return errors


templates.env.globals["app_name"] = "VitalTrack"
templates.env.globals.update({
    "IdType": IdType,
    "DiabetesType": DiabetesType,
    "Moment": Moment,
    "glucose_level": glucose_level,
})
templates.env.filters["label"] = label