from dataclasses import dataclass


@dataclass
class Product:
    id: str
    name: str
    category: str
    price: float
    cpu: str
    cpu_level: int
    ram: int
    storage: int
