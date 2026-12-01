import os
from dotenv import load_dotenv
from sqlmodel import SQLModel, Session, create_engine

load_dotenv()

# Si no hay DATABASE_URL en el .env se usa SQLite local (solo para desarrollo).
# Para Postgres: DATABASE_URL=postgresql://usuario:clave@host/basedatos?sslmode=require
DATABASE_URL = os.getenv("DATABASE_URL") or "sqlite:///vitaltrack.db"

# psycopg 3 necesita el prefijo postgresql+psycopg://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    # pool_pre_ping: Neon duerme la base cuando no se usa; así se reconecta solo
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)


def create_db_tables():
    # Se importan los modelos para que SQLModel conozca las tablas
    import models.user
    import models.food
    import models.glucose_register
    SQLModel.metadata.create_all(engine)


def drop_db_tables():
    import models.user
    import models.food
    import models.glucose_register
    SQLModel.metadata.drop_all(engine)


def get_session():
    with Session(engine) as session:
        yield session