# VitalTrack

![VitalTrack](static/images/vitaltrack_logo.png)

**VitalTrack** es una aplicación web desarrollada con **FastAPI** para llevar el seguimiento de personas con diabetes. Permite registrar usuarios, comidas con fotografías y mediciones de glucosa, además de consultar estadísticas mediante un dashboard interactivo.

**Aplicación desplegada:** https://vitaltrack-kal2.onrender.com

**Documentación de la API (Swagger):** https://vitaltrack-kal2.onrender.com/docs

**Repositorio:** https://github.com/Fierro913/VitalTrack

> Todos los datos del sistema son ficticios y se utilizan con fines académicos. La aplicación no ofrece recomendaciones médicas.
>
> En el plan gratuito de Render, el servicio puede suspenderse después de un periodo de inactividad. La primera visita posterior puede tardar unos segundos.

## Objetivo

Desarrollar una aplicación web que facilite el registro y seguimiento de la glucosa y la alimentación, integrando una API REST, una interfaz HTML, una base de datos remota y almacenamiento externo de imágenes.

## Tecnologías

| Tecnología | Uso |
|---|---|
| Python y FastAPI | Framework principal y API REST |
| Pydantic | Validación de datos |
| SQLModel / SQLAlchemy | Modelos y acceso a la base de datos |
| PostgreSQL en Neon | Base de datos remota |
| Supabase Storage | Almacenamiento de fotografías |
| Jinja2 | Plantillas HTML |
| Bulma y Font Awesome | Diseño de la interfaz |
| Chart.js | Gráficas del dashboard |
| Render | Despliegue de la aplicación |
| Git y GitHub | Control de versiones y repositorio |

## Arquitectura

La aplicación está organizada por capas. Los routers reciben las peticiones, las operaciones de base de datos contienen el CRUD y los modelos definen la estructura y validación de los datos.

```mermaid
flowchart TD
    B["Navegador / cliente de API"] --> R["routers/<br/>user.py, food.py, glucose_register.py, web.py"]
    R --> T["templates/ (Jinja2 + Bulma)<br/>respuestas HTML"]
    R --> O["data/db/operations/<br/>CRUD y consultas"]
    R --> I["data/image_storage.py<br/>gestión de fotografías"]
    R --> M["models/<br/>Pydantic + SQLModel"]
    O --> M
    O --> D[("Neon PostgreSQL")]
    I --> S[("Supabase Storage")]
```

Una misma ruta puede responder según el cliente: al navegador le devuelve una página HTML y a Swagger u otra aplicación le devuelve JSON.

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
    A -- "Subida de fotografías" --> S
    U -- "Descarga de fotografías" --> S
    U -- "Estilos y gráficas" --> C
    G -. "Despliegue desde el repositorio" .-> Render
```

## Modelo de datos

Un usuario puede tener muchas comidas y muchas mediciones. Una medición puede estar asociada opcionalmente a una comida.

```mermaid
erDiagram
    USERS ||--o{ FOODS : "registra"
    USERS ||--o{ GLUCOSE_REGISTERS : "tiene"
    FOODS |o--o{ GLUCOSE_REGISTERS : "acompaña"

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
        NIT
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
    Food "0..1" <-- "0..*" Register : acompaña
    User ..> IdType
    User ..> DiabetesType
    Register ..> Moment
```

## Funcionalidades

- Registro, consulta, actualización y desactivación de usuarios.
- Registro, consulta, actualización y desactivación de comidas.
- Registro, consulta, actualización y desactivación de mediciones de glucosa.
- Carga y visualización de fotografías de comidas mediante Supabase Storage.
- Dashboard con estadísticas y gráficas interactivas.
- Buscador de usuarios y comidas.
- Filtro de usuarios por tipo de diabetes.
- Formularios HTML con validaciones y mensajes de error.
- Interfaz adaptable a diferentes tamaños de pantalla.
- Identidad visual propia de VitalTrack, con favicon y una imagen principal en la página de inicio.

## Identidad visual

La aplicación utiliza un logo propio para identificar VitalTrack en la pestaña del navegador y en el proyecto.

La página principal incorpora una ilustración relacionada con el seguimiento de la diabetes y la alimentación.

Los recursos gráficos se encuentran en:

```text
static/
└── images/
    ├── vitaltrack_logo.png
    └── vitaltrack_home_illustration.png
```

## Endpoints de la API

La documentación interactiva está disponible en `/docs`.

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/users/` | Crear usuario |
| GET | `/users/` | Listar usuarios activos |
| GET | `/users/{user_id}` | Consultar usuario |
| GET | `/users/diabetes/{diabetes_type}` | Filtrar por tipo de diabetes |
| PATCH | `/users/{user_id}` | Actualizar usuario |
| DELETE | `/users/{user_id}` | Desactivar usuario |
| POST | `/foods/` | Crear comida |
| GET | `/foods/` | Listar comidas activas |
| GET | `/foods/{user_id}` | Consultar comidas de un usuario |
| PATCH | `/foods/{food_id}` | Actualizar comida |
| DELETE | `/foods/{food_id}` | Desactivar comida |
| POST | `/glucose/` | Crear medición |
| GET | `/glucose/` | Listar mediciones activas |
| GET | `/glucose/{user_id}` | Consultar mediciones de un usuario |
| PATCH | `/glucose/{register_id}` | Actualizar medición |
| DELETE | `/glucose/{register_id}` | Desactivar medición |

## Páginas de la interfaz web

| Ruta | Función |
|---|---|
| `/` | Página principal con contadores |
| `/users/` | Listado de usuarios |
| `/users/new` | Registro de usuarios |
| `/users/{id}` | Detalle de usuario |
| `/users/{id}/edit` | Edición de usuario |
| `/foods/` | Listado de comidas |
| `/foods/new` | Registro de comidas |
| `/foods/{id}/edit` | Edición de comidas |
| `/glucose/` | Listado de mediciones |
| `/glucose/new` | Registro de mediciones |
| `/glucose/{id}/edit` | Edición de mediciones |
| `/search` | Resultados del buscador |
| `/dashboard` | Estadísticas y gráficas |

## Reglas de negocio y validaciones

| Regla | Validación |
|---|---|
| El número de documento no se repite entre usuarios | Servidor |
| El correo debe tener formato válido | Navegador y servidor |
| Los carbohidratos deben ser mayores o iguales a cero | Servidor |
| El formulario de comidas establece un máximo de 500 g | Navegador |
| La glucosa debe ser mayor que 0 y no superar 1000 mg/dL | Navegador y servidor |
| La comida y la medición deben pertenecer a un usuario existente y activo | Servidor |
| Una comida asociada a una medición debe pertenecer al mismo usuario | Servidor |
| La glucosa se clasifica como baja, en rango o alta según los límites configurados | Servidor |
| Las fotografías deben cumplir los formatos y el tamaño permitido | Navegador y servidor |
| Eliminar un registro lo desactiva mediante borrado lógico | Servidor |

**Nota:** las clasificaciones de glucosa son referencias generales utilizadas por el sistema con fines académicos; no constituyen recomendaciones médicas.

## Instalación y ejecución local

Requisitos: Python 3.10 o superior.

### 1. Clonar el repositorio

```bash
git clone https://github.com/Fierro913/VitalTrack.git
cd VitalTrack
```

### 2. Crear y activar el entorno virtual

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Linux o macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar las variables de entorno

Crear un archivo `.env` en la raíz del proyecto:

```env
DATABASE_URL=postgresql://USUARIO:CONTRASEÑA@HOST/BASE_DE_DATOS?sslmode=require
STORAGE_BACKEND=supabase
SUPABASE_URL=https://TU_PROYECTO.supabase.co
SUPABASE_SERVICE_KEY=TU_CLAVE_SECRETA
SUPABASE_BUCKET=vitaltrack-images
```

El archivo `.env` contiene información privada y no debe subirse a GitHub.

### 5. Ejecutar la aplicación

```bash
uvicorn main:app --reload
```

La aplicación estará disponible en:

- Aplicación: http://127.0.0.1:8000
- Documentación: http://127.0.0.1:8000/docs

Las tablas se crean automáticamente al iniciar la aplicación.

## Despliegue

VitalTrack está desplegado en Render y utiliza Neon como base de datos PostgreSQL y Supabase Storage para las fotografías.

**URL pública:** https://vitaltrack-kal2.onrender.com

**Configuración de Render:**

| Configuración | Valor |
|---|---|
| Runtime | Python |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |

Variables de entorno configuradas en Render:

- `DATABASE_URL`
- `STORAGE_BACKEND`
- `SUPABASE_URL`
- `SUPABASE_SERVICE_KEY`
- `SUPABASE_BUCKET`

El despliegue se actualiza desde el repositorio de GitHub. Las credenciales se configuran directamente en Render y no se incluyen en el repositorio.

## Datos de prueba

El proyecto cuenta con un script `seed.py` para cargar usuarios, comidas y mediciones ficticias.

Para cargar los datos:

```bash
python seed.py
```

Para reiniciar las tablas y volver a cargar los datos:

```bash
python seed.py --reset
```

**Importante:** el comando `--reset` elimina los datos existentes antes de volver a generar los datos de prueba. No debe ejecutarse en producción.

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
│   ├── index.html
│   └── base.html
└── static/
    ├── css/
    ├── js/
    └── images/
        ├── vitaltrack_logo.png
        └── vitaltrack_home_illustration.png
```

## Autor

**Amir Santiago Ferro Moreno**

Proyecto Integrador de Desarrollo de Software  
Universidad Católica de Colombia.
