# VitalTrack

VitalTrack es una aplicación web hecha con **FastAPI** para llevar el seguimiento de personas con diabetes: permite registrar usuarios, sus comidas (con fotografía) y sus mediciones de glucosa, y consultar estadísticas en un dashboard.

- **Aplicación desplegada:** https://vitaltrack-kal2.onrender.com
- **Documentación de la API (Swagger):** https://vitaltrack-kal2.onrender.com/docs
- **Repositorio:** https://github.com/Fierro913/VitalTrack

> Todos los datos del sistema son ficticios y se usan con fines académicos. La aplicación no ofrece recomendaciones médicas.
> En el plan gratuito de Render la aplicación se duerme tras un tiempo sin uso; la primera visita puede tardar unos segundos.

## Objetivo

Desarrollar una aplicación web que facilite el registro y seguimiento de la glucosa y la alimentación, integrando una API REST y una interfaz HTML con base de datos remota y almacenamiento externo de imágenes.

## Tecnologías

| Tecnología | Uso |
|---|---|
| Python y FastAPI | Framework principal y API |
| Pydantic | Validación de datos |
| SQLModel / SQLAlchemy | Modelos y acceso a la base de datos |
| PostgreSQL en Neon | Base de datos remota |
| Supabase Storage | Almacenamiento de fotografías |
| Jinja2 | Plantillas HTML |
| Bulma y Font Awesome | Estilos de la interfaz |
| Chart.js | Gráficas del dashboard |
| Render | Despliegue |

## Arquitectura

La aplicación está organizada por capas. Los routers reciben las peticiones, las operaciones de base de datos contienen el CRUD y los modelos definen las reglas de validación.

```mermaid
flowchart TD
    B["Navegador / cliente de API"] --> R["routers/<br/>user.py, food.py, glucose_register.py, web.py"]
    R --> T["templates/ (Jinja2 + Bulma)<br/>respuestas HTML"]
    R --> O["data/db/operations/<br/>CRUD y consultas"]
    R --> I["data/image_storage.py<br/>fotos"]
    R --> M["models/<br/>Pydantic + SQLModel"]
    O --> M
    O --> D[("Neon PostgreSQL")]
    I --> S[("Supabase Storage")]
```

Una misma ruta responde según el cliente: a un navegador (cabecera `Accept: text/html`) le devuelve una página HTML y a Swagger, `curl` u otra aplicación le devuelve JSON.

## Diagrama de despliegue

```mermaid
flowchart LR
    U["Navegador del usuario<br/>(PC o celular)"]
    subgraph Render["Render (servicio web)"]
        A["FastAPI + Uvicorn<br/>Jinja2 + Bulma"]
    end
    N[("Neon<br/>PostgreSQL")]
    S[("Supabase Storage<br/>bucket vitaltrack-images")]
    C["CDN: Bulma, Font Awesome, Chart.js"]
    G["GitHub<br/>Fierro913/VitalTrack"]

    U -- "HTTPS: HTML / JSON" --> A
    A -- "SQLModel + psycopg (SSL)" --> N
    A -- "sube la foto (API)" --> S
    U -- "descarga la foto (URL publica)" --> S
    U -- "estilos y graficas" --> C
    G -. "despliegue desde el repositorio" .-> Render
```

## Modelo de datos

Un usuario tiene muchas comidas y muchas mediciones; una medición puede estar asociada a una comida.

```mermaid
erDiagram
    USERS ||--o{ FOODS : "registra"
    USERS ||--o{ GLUCOSE_REGISTERS : "tiene"
    FOODS |o--o{ GLUCOSE_REGISTERS : "acompana"
    USERS {
        int id PK
        string id_type
        string id_number UK
        string name
        string email
        string diabetes_type
        string status
    }
    FOODS {
        int id PK
        int user_id FK
        string name
        float carbs_g
        string image_url
        string status
    }
    GLUCOSE_REGISTERS {
        int id PK
        int user_id FK
        int comida_id FK
        datetime date
        float glucose_mg_dl
        string moment
        string notes
        string status
    }
```

## Diagrama de clases

```mermaid
classDiagram
    direction LR
    class User {
        +int id
        +IdType id_type
        +str id_number
        +str name
        +EmailStr email
        +DiabetesType diabetes_type
        +str status
    }
    class Food {
        +int id
        +int user_id
        +str name
        +float carbs_g
        +str image_url
        +str status
    }
    class Register {
        +int id
        +int user_id
        +int comida_id
        +datetime date
        +float glucose_mg_dl
        +Moment moment
        +str notes
        +str status
    }
    class IdType {
        <<enumeration>>
        CEDULA
        PASAPORTE
        TARJETA_DE_ID
        EXTRAJERIA
    }
    class DiabetesType {
        <<enumeration>>
        tipo_1
        tipo_2
        gestacional
        otro
    }
    class Moment {
        <<enumeration>>
        ayunas
        antes_comida
        despues_comida
        antes_dormir
        otro
    }
    User "1" --> "0..*" Food : registra
    User "1" --> "0..*" Register : tiene
    Food "0..1" <-- "0..*" Register : acompana
    User ..> IdType
    User ..> DiabetesType
    Register ..> Moment
```

## Diagramas de actividades

### Registrar una comida con foto

```mermaid
flowchart TD
    A([Inicio]) --> B["El usuario abre /foods/new"]
    B --> C["Completa nombre, carbohidratos y foto"]
    C --> D{"Validacion HTML5<br/>en el navegador"}
    D -- "Datos invalidos" --> C
    D -- "Datos validos" --> E["POST /foods/new"]
    E --> F{"Validacion Pydantic<br/>y usuario existente"}
    F -- "Error" --> X["Se muestra el formulario<br/>con el mensaje de error"]
    F -- "Correcto" --> G{"Foto valida:<br/>formato y maximo 5 MB"}
    G -- "No" --> X
    G -- "Si" --> H["Subir la foto a Supabase Storage"]
    H --> I["Guardar la comida y la URL<br/>de la foto en Neon"]
    I --> J["Redireccion 303 a /foods/<br/>con mensaje de exito"]
    J --> K([Fin])
    X --> C
```

### Registrar una medición de glucosa

```mermaid
flowchart TD
    A([Inicio]) --> B["Abrir /glucose/new"]
    B --> C["Elegir usuario, fecha, glucosa,<br/>momento y comida opcional"]
    C --> D{"Validacion HTML5"}
    D -- "Invalido" --> C
    D -- "Valido" --> E["POST /glucose/new"]
    E --> F{"Glucosa entre 0 y 1000<br/>y fecha valida"}
    F -- "No" --> X["Formulario con errores"]
    F -- "Si" --> G{"Usuario activo existe"}
    G -- "No" --> X
    G -- "Si" --> H{"Hay comida asociada"}
    H -- "No" --> J["Guardar la medicion"]
    H -- "Si" --> I{"La comida existe y es<br/>del mismo usuario"}
    I -- "No" --> X
    I -- "Si" --> J
    J --> K["Redireccion a /glucose/<br/>con mensaje de exito"]
    K --> L([Fin])
    X --> C
```

## Modelos

### User

| Campo | Tipo | Descripción |
|---|---|---|
| id | int | Identificador generado por la base de datos |
| id_type | enum | `CEDULA`, `PASAPORTE`, `TARJETA_DE_ID`, `EXTRAJERIA` |
| id_number | str | Número de documento, único y obligatorio |
| name | str | Nombre completo |
| email | EmailStr | Correo con formato válido |
| diabetes_type | enum | `tipo_1`, `tipo_2`, `gestacional`, `otro` |
| status | str | `active` o `inactive` |

### Food

| Campo | Tipo | Descripción |
|---|---|---|
| id | int | Identificador |
| user_id | int | Usuario dueño de la comida (clave foránea) |
| name | str | Nombre de la comida |
| carbs_g | float | Carbohidratos en gramos, entre 0 y 500 |
| image_url | str | URL pública de la foto en Supabase |
| status | str | `active` o `inactive` |

### Register (medición de glucosa)

| Campo | Tipo | Descripción |
|---|---|---|
| id | int | Identificador |
| user_id | int | Usuario al que pertenece (clave foránea) |
| comida_id | int | Comida asociada, opcional (clave foránea) |
| date | datetime | Fecha y hora de la medición |
| glucose_mg_dl | float | Glucosa en mg/dL, mayor que 0 y máximo 1000 |
| moment | enum | `ayunas`, `antes_comida`, `despues_comida`, `antes_dormir`, `otro` |
| notes | str | Observaciones |
| status | str | `active` o `inactive` |

## Funcionalidades

- CRUD completo de usuarios, comidas y mediciones, con borrado lógico.
- Carga de fotografías de las comidas a Supabase Storage y visualización en las listas.
- Interfaz HTML estilizada con Bulma, responsiva, con formularios y mensajes de error junto a cada campo.
- Buscador en el menú superior (usuarios por nombre, documento o correo; comidas por nombre) y filtro de usuarios por tipo de diabetes.
- Dashboard con gráficas: glucosa promedio por usuario, mediciones por nivel, promedio por momento del día, evolución de un usuario y relación entre carbohidratos y glucosa después de comer.

## Endpoints de la API

La documentación interactiva está en `/docs`.

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/users/` | Crear usuario |
| GET | `/users/` | Listar usuarios activos |
| GET | `/users/{user_id}` | Consultar un usuario |
| GET | `/users/diabetes/{diabetes_type}` | Filtrar por tipo de diabetes |
| PATCH | `/users/{user_id}` | Actualizar usuario |
| DELETE | `/users/{user_id}` | Desactivar usuario |
| POST | `/foods/` | Crear comida |
| GET | `/foods/` | Listar comidas activas |
| GET | `/foods/{user_id}` | Comidas de un usuario |
| PATCH | `/foods/{food_id}` | Actualizar comida |
| DELETE | `/foods/{food_id}` | Desactivar comida |
| POST | `/glucose/` | Crear medición |
| GET | `/glucose/` | Listar mediciones activas |
| GET | `/glucose/{user_id}` | Mediciones de un usuario |
| PATCH | `/glucose/{register_id}` | Actualizar medición |
| DELETE | `/glucose/{register_id}` | Desactivar medición |

## Páginas de la interfaz web

| Ruta | Función |
|---|---|
| `/` | Inicio con contadores |
| `/users/`, `/users/new`, `/users/{id}`, `/users/{id}/edit` | Listado, alta, detalle y edición de usuarios |
| `/foods/`, `/foods/new`, `/foods/{id}/edit` | Listado, alta y edición de comidas |
| `/glucose/`, `/glucose/new`, `/glucose/{id}/edit` | Listado, alta y edición de mediciones |
| `/search` | Resultados del buscador |
| `/dashboard` | Estadísticas y gráficas |

## Reglas de negocio y validaciones

| Regla | Dónde se valida |
|---|---|
| El número de documento no se repite entre usuarios | Servidor |
| El correo debe tener formato válido | Navegador y servidor |
| Carbohidratos entre 0 y 500 g | Navegador y servidor |
| Glucosa mayor que 0 y máximo 1000 mg/dL | Navegador y servidor |
| La comida y la medición pertenecen a un usuario existente y activo | Servidor |
| Si una medición lleva comida, esta debe ser del mismo usuario | Servidor |
| La glucosa se clasifica como baja (menos de 70), en rango (de 70 a 180) o alta (más de 180) | Servidor (referencia general, no médica) |
| La foto es JPG, PNG o WEBP, es realmente una imagen y pesa menos de 5 MB | Navegador y servidor |
| Eliminar desactiva el registro (borrado lógico) | Servidor |

## Instalación y ejecución local

Requisitos: Python 3.10 o superior (desarrollado con Python 3.13).

1. Clonar el repositorio y crear el entorno virtual:

```bash
git clone https://github.com/Fierro913/VitalTrack.git
cd VitalTrack
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux o macOS
pip install -r requirements.txt
```

2. Crear un archivo `.env` en la raíz (no se sube a GitHub):

```env
DATABASE_URL=postgresql://USUARIO:CONTRASEÑA@HOST/BASE_DE_DATOS?sslmode=require
STORAGE_BACKEND=supabase
SUPABASE_URL=https://TU_PROYECTO.supabase.co
SUPABASE_SERVICE_KEY=TU_CLAVE_SECRETA
SUPABASE_BUCKET=vitaltrack-images
```

Para desarrollar sin servicios externos, deja `DATABASE_URL` vacío (usa SQLite local) y pon `STORAGE_BACKEND=local`.

3. Ejecutar:

```bash
uvicorn main:app --reload
```

La aplicación queda en `http://127.0.0.1:8000` y la documentación en `http://127.0.0.1:8000/docs`. Las tablas se crean automáticamente al iniciar.

## Despliegue

La aplicación está desplegada como servicio web en Render, conectada a Neon (base de datos) y a Supabase Storage (fotos).

| Configuración | Valor |
|---|---|
| Comando de instalación | `pip install -r requirements.txt` |
| Comando de inicio | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| Variables de entorno | `DATABASE_URL`, `STORAGE_BACKEND=supabase`, `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `SUPABASE_BUCKET` |

Las variables de entorno se configuran en el panel de Render y nunca se suben al repositorio. El despliegue se actualiza desde el repositorio de GitHub.

## Datos de prueba

El script `seed.py` carga usuarios, comidas y mediciones ficticias y coherentes:

```bash
python seed.py            # carga los datos
python seed.py --reset    # borra las tablas y vuelve a cargar
```

`--reset` elimina todos los datos antes de volver a generarlos.

## Estructura del proyecto

```text
VitalTrack/
├── main.py
├── templating.py
├── seed.py
├── requirements.txt
├── README.md
├── data/
│   ├── image_storage.py
│   └── db/
│       ├── db_connection.py
│       └── operations/
├── enums/
├── models/
├── routers/
│   ├── user.py
│   ├── food.py
│   ├── glucose_register.py
│   └── web.py
├── templates/
│   ├── users/
│   ├── foods/
│   ├── glucose/
│   ├── partial/
│   ├── dashboard.html
│   └── index.html
└── static/
    ├── css/
    └── js/
```

## Autor

**Amir Santiago Ferro Moreno** · Proyecto Integrador de Desarrollo de Software · Universidad Católica de Colombia.