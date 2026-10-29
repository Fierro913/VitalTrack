from enum import Enum


class IdType(str, Enum):
    CEDULA = "CEDULA"
    PASAPORTE = "PASAPORTE"
    TARJETA_DE_ID= "TARJETA_DE_ID"
    EXTRAJERIA = "EXTRAJERIA"