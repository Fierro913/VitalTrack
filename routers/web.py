from statistics import mean
from fastapi import APIRouter, Depends, Request
from sqlmodel import Session
from data.db.db_connection import get_session
from data.db.operations.user_operations_db import read_all_users_db
from data.db.operations.food_operations_db import read_all_foods_db
from data.db.operations.register_operations_db import read_all_registers_db
from enums.day_moment import Moment
from templating import templates, glucose_level, label

router = APIRouter()


@router.get("/", include_in_schema=False)
def index(request: Request, session: Session = Depends(get_session)):
    return templates.TemplateResponse(request, "index.html", {
        "title": "Inicio",
        "users_count": len(read_all_users_db(session)),
        "foods_count": len(read_all_foods_db(session)),
        "registers_count": len(read_all_registers_db(session)),
    })


@router.get("/search", include_in_schema=False)
def search(request: Request, q: str = "", session: Session = Depends(get_session)):
    q = q.strip()
    users = []
    foods = []
    owners = {u.id: u for u in read_all_users_db(session)}
    if q:
        term = q.lower()
        for u in owners.values():
            if term in u.name.lower() or term in u.id_number.lower() or term in u.email.lower():
                users.append(u)
        for f in read_all_foods_db(session):
            if term in f.name.lower():
                foods.append(f)
    return templates.TemplateResponse(request, "search.html", {
        "title": "Búsqueda", "q": q, "users": users, "foods": foods, "owners": owners,
    })


def pearson(xs: list, ys: list):
    '''
    Correlation coefficient between two lists (from -1 to 1). None if it can't be calculated.
    '''
    if len(xs) < 3:
        return None
    mx = mean(xs)
    my = mean(ys)
    sx = sum((x - mx) ** 2 for x in xs)
    sy = sum((y - my) ** 2 for y in ys)
    if sx == 0 or sy == 0:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy) ** 0.5


def build_dashboard(session: Session, user_id: int | None) -> dict:
    users = {u.id: u for u in read_all_users_db(session)}
    foods = {f.id: f for f in read_all_foods_db(session)}
    # Only measurements of active users
    registers = [r for r in read_all_registers_db(session) if r.user_id in users]
    values = [r.glucose_mg_dl for r in registers]

    # 1. General summary and distribution by level (low / in range / high)
    levels = {"Baja": 0, "En rango": 0, "Alta": 0}
    for value in values:
        levels[glucose_level(value)[0]] += 1
    summary = {"users": len(users), "registers": len(registers), "average": None, "in_range": None}
    if values:
        summary["average"] = round(mean(values), 1)
        summary["in_range"] = round(100 * levels["En rango"] / len(values))

    # 2. Average glucose per user
    by_user = {}
    for r in registers:
        by_user.setdefault(r.user_id, []).append(r.glucose_mg_dl)
    users_avg = sorted(((users[uid].name, round(mean(v), 1)) for uid, v in by_user.items()),
                       key=lambda item: item[1], reverse=True)

    # 3. Average glucose per moment of the day
    moments = []
    for moment in Moment:
        moment_values = [r.glucose_mg_dl for r in registers if r.moment == moment]
        if moment_values:
            moments.append((label(moment), round(mean(moment_values), 1)))

    # 4. Evolution of one user (the selected one, or the first with measurements)
    selected = user_id if user_id in by_user else next(iter(by_user), None)
    timeline = sorted([r for r in registers if r.user_id == selected], key=lambda r: r.date)[-30:]

    # 5. Finding: glucose after eating vs carbohydrates of the associated food
    after = [(foods[r.comida_id], r.glucose_mg_dl) for r in registers
             if r.moment == Moment.DESPUES_COMIDA and r.comida_id in foods]
    carbs = [f.carbs_g for f, _ in after]
    glucose = [g for _, g in after]
    r_value = pearson(carbs, glucose)
    finding = None
    if r_value is not None:
        strength = "fuerte" if abs(r_value) >= 0.6 else "moderada" if abs(r_value) >= 0.3 else "débil"
        finding = {"r": round(r_value, 2), "strength": strength,
                   "direction": "positiva" if r_value >= 0 else "negativa", "n": len(after)}
    by_food = {}
    for food, value in after:
        by_food.setdefault(food.name, []).append((food.carbs_g, value))
    top_foods = sorted(
        [{"name": name, "carbs": round(mean(c for c, _ in pairs), 1),
          "average": round(mean(g for _, g in pairs), 1), "count": len(pairs)}
         for name, pairs in by_food.items()],
        key=lambda item: item["average"], reverse=True)[:8]

    charts = {
        "users": {"labels": [name for name, _ in users_avg], "values": [avg for _, avg in users_avg]},
        "levels": {"labels": list(levels.keys()), "values": list(levels.values())},
        "moments": {"labels": [name for name, _ in moments], "values": [avg for _, avg in moments]},
        "timeline": {"labels": [r.date.strftime("%d/%m %H:%M") for r in timeline],
                     "values": [r.glucose_mg_dl for r in timeline]},
        "scatter": [{"x": c, "y": g} for c, g in zip(carbs, glucose)],
    }
    return {
        "summary": summary, "charts": charts, "finding": finding, "top_foods": top_foods,
        "users": list(users.values()), "selected_user": users.get(selected),
    }


@router.get("/dashboard", include_in_schema=False)
def dashboard(request: Request, user_id: int | None = None, session: Session = Depends(get_session)):
    context = build_dashboard(session, user_id)
    context["title"] = "Dashboard"
    return templates.TemplateResponse(request, "dashboard.html", context)