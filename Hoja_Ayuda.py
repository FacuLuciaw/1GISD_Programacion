"""
REFERENCIA DE TEMAS Y SINTAXIS DE PYTHON (TEMAS 1 - 9)
Ejemplos puros y genéricos para consulta rápida en examen.
"""

from datetime import datetime
from enum import Enum
import csv
import json
import os
import pickle
import shutil
from typing import Any


# ==============================================================================
# 1. TIPOS PRIMITIVOS, ANOTACIONES (TYPE HINTS) Y OPERADORES
# ==============================================================================
entero: int = 10
decimal: float = 3.14
texto: str = "Hola Mundo"
booleano: bool = True
nulo: None = None
union_tipos: int | float | None = None

# Operador ternario: <valor_si_true> if <condicion> else <valor_si_false>
resultado_ternario: str = "Mayor" if entero >= 18 else "Menor"

# Comparaciones encadenadas
en_rango: bool = 0 <= entero <= 100


# ==============================================================================
# 2. CADENAS DE TEXTO (STR) Y SLICING
# ==============================================================================
s: str = "  Python 3.12  "
s_limpio: str = s.strip()                  # "Python 3.12"
s_minus: str = s_limpio.lower()            # "python 3.12"
s_reemplazo: str = s_limpio.replace("3.12", "3.14")
trozos: list[str] = "a,b,c".split(",")     # ['a', 'b', 'c']
unido: str = "-".join(trozos)              # "a-b-c"
indice_sub: int = s_limpio.find("3")       # 7 (-1 si no existe)

# Slicing: secuencia[inicio : fin_excluido : paso]
subcadena: str = s_limpio[0:6]             # "Python"
ultimo_char: str = s_limpio[-1]            # "2"
invertido: str = s_limpio[::-1]            # "21.3 nohtyP"


# ==============================================================================
# 3. COLECCIONES: LISTAS, TUPLAS, CONJUNTOS Y DICCIONARIOS
# ==============================================================================

# --- A) LISTAS (list): ordenadas, mutables, admiten duplicados ---
lista_vacia: list[int] = []
lista: list[int] = [30, 10, 20]
lista.append(40)              # Añade al final -> [30, 10, 20, 40]
lista.insert(1, 15)           # Inserta en índice 1 -> [30, 15, 10, 20, 40]
extraido: int = lista.pop(0)  # Elimina y devuelve índice 0 (sin arg: el último)
lista.remove(20)              # Elimina la primera aparición del valor 20
lista.sort()                  # Ordena in-place (modifica la lista original)
nueva_ordenada: list[int] = sorted(lista, reverse=True)  # Devuelve lista nueva

# --- B) TUPLAS (tuple): ordenadas e INMUTABLES ---
tupla_vacia: tuple[()] = ()
tupla_un_elem: tuple[int] = (5,)           # Coma obligatoria para 1 elemento
tupla_fija: tuple[str, int] = ("clave", 99)
tupla_variable: tuple[str, ...] = ("x", "y", "z")
clave_t, valor_t = tupla_fija              # Desempaquetado (unpacking)

# --- C) CONJUNTOS (set): desordenados, elementos ÚNICOS (sin duplicados) ---
conjunto_vacio: set[str] = set()           # ¡Ojo! {} crea dict, nunca set
conj_a: set[int] = {1, 2, 3, 3}            # Queda {1, 2, 3}
conj_b: set[int] = {3, 4, 5}
conj_a.add(6)                              # Añade elemento
conj_a.discard(99)                         # Elimina sin error si no existe
union: set[int] = conj_a | conj_b          # {1, 2, 3, 4, 5, 6}
interseccion: set[int] = conj_a & conj_b   # {3}
diferencia: set[int] = conj_a - conj_b     # {1, 2, 6}
es_subconjunto: bool = {1, 2} <= conj_a    # True

# --- D) DICCIONARIOS (dict): pares clave: valor ---
dicc_vacio: dict[str, int] = {}
dicc: dict[str, int] = {"uno": 1, "dos": 2}
dicc["tres"] = 3                           # Inserta o sobrescribir clave
val_seguro: int = dicc.get("cuatro", 0)    # Devuelve 0 si no existe (evita KeyError)
eliminado: int = dicc.pop("uno")           # Elimina clave y devuelve su valor
existe_clave: bool = "dos" in dicc         # True
# Iteración: dicc.keys(), dicc.values(), dicc.items()


# ==============================================================================
# 4. ESTRUCTURAS DE CONTROL, BUCLES Y COMPRENSIONES (COMPREHENSIONS)
# ==============================================================================
def demo_control(datos: list[int]) -> None:
    # Condicionales
    x: int = 5
    if x < 0:
        pass
    elif x == 0:
        pass
    else:
        pass

    # Bucle for con índice y valor
    for indice, valor in enumerate(datos):
        if valor < 0:
            continue
        if valor == 999:
            break

    # Comprehensions (bucles en 1 línea)
    cuadrados: list[int] = [n**2 for n in datos if n > 0]
    unicos: set[int] = {abs(n) for n in datos}
    mapa: dict[int, int] = {n: n * 2 for n in datos}


# ==============================================================================
# 5. FUNCIONES: PARÁMETROS OPCIONALES, *ARGS, **KWARGS Y RETORNO MÚLTIPLE
# ==============================================================================
def funcion_flexible(
    obligatorio: str,
    opcional: int = 10,
    *args: Any,
    **kwargs: Any,
) -> tuple[str, int]:
    """
    - obligatorio: posicional o por nombre.
    - opcional: tiene valor por defecto (siempre después de obligatorios).
    - *args: empaqueta argumentos posicionales extra en una TUPLA.
    - **kwargs: empaqueta argumentos con nombre extra en un DICCIONARIO.
    """
    return obligatorio, opcional + len(args) + len(kwargs)


# ==============================================================================
# 6. EXCEPCIONES (TRY / EXCEPT / ELSE / FINALLY Y RAISE)
# ==============================================================================
def dividir_seguro(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("El divisor no puede ser cero")
    return a / b


def capturar_errores(texto_num: str) -> float:
    try:
        num: float = float(texto_num)
        res: float = dividir_seguro(100.0, num)
    except ValueError as e:
        print(f"Error de valor: {e}")
        return 0.0
    except IndexError:
        return -1.0
    else:
        return res
    finally:
        pass  # Se ejecuta siempre (haya o no excepción)


# ==============================================================================
# 7. ENUMERADOS (ENUM), CLASES, HERENCIA Y POLIMORFISMO
# ==============================================================================
class Estado(Enum):
    INACTIVO = 0
    ACTIVO = 1
    ERROR = 2


class ClaseBase:
    """Clase padre que define atributos y métodos comunes."""

    def __init__(self, identificador: str, activo: bool = True) -> None:
        self.identificador: str = identificador
        self.activo: bool = activo
        self.estado: Estado = Estado.ACTIVO if activo else Estado.INACTIVO
        self.historial: list[str] = []

    def procesar(self, dato: str) -> str:
        self.historial.append(dato)
        return f"Base({self.identificador}): {dato}"


class SubClase(ClaseBase):
    """Clase hija que hereda de ClaseBase y extiende su comportamiento."""

    def __init__(self, *args: Any, factor: int = 2, **kwargs: Any) -> None:
        # Delega la inicialización de los atributos del padre con super()
        super().__init__(*args, **kwargs)
        self.factor: int = factor

    def procesar(self, dato: str) -> str:
        # Sobrescritura (polimorfismo) reutilizando el método del padre
        base_res: str = super().procesar(dato)
        return f"{base_res} x{self.factor}"


# Composición / Agregación (Clase contenedora)
class Contenedor:
    def __init__(self) -> None:
        self.elementos: list[ClaseBase] = []

    def agregar(self, elem: ClaseBase) -> None:
        self.elementos.append(elem)


# ==============================================================================
# 8. MANEJO DE FICHEROS Y PERSISTENCIA (TXT, JSON, PICKLE, CSV Y RUTAS)
# ==============================================================================

# --- A) Texto plano (TXT) ---
def txt_guardar_leer(ruta: str, contenido: str) -> str:
    with open(ruta, mode="w", encoding="utf-8") as f:
        f.write(contenido)

    if not os.path.exists(ruta):
        return ""
    with open(ruta, mode="r", encoding="utf-8") as f:
        return f.read()


# --- B) JSON (texto legible, solo tipos básicos: dict, list, str, int, float, bool, None) ---
def json_guardar_leer(ruta: str, datos: Any, defecto: Any = None) -> Any:
    with open(ruta, mode="w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)

    if not os.path.exists(ruta):
        return defecto
    with open(ruta, mode="r", encoding="utf-8") as f:
        return json.load(f)


# --- C) PICKLE (binario 'wb'/'rb', serializa cualquier objeto/clase de Python) ---
def pickle_guardar_leer(ruta: str, objeto: Any, defecto: Any = None) -> Any:
    with open(ruta, mode="wb") as f:
        pickle.dump(objeto, f)

    if not os.path.exists(ruta):
        return defecto
    with open(ruta, mode="rb") as f:
        return pickle.load(f)


# --- D) CSV con listas (csv.writer / csv.reader) ---
def csv_listas_guardar_leer(ruta: str, filas: list[list[Any]]) -> list[list[str]]:
    with open(ruta, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=",")
        writer.writerows(filas)

    with open(ruta, mode="r", encoding="utf-8", newline="") as f:
        return [fila for fila in csv.reader(f) if fila]


# --- E) CSV con diccionarios (csv.DictWriter / csv.DictReader) ---
def csv_dicc_guardar_leer(
    ruta: str, columnas: list[str], registros: list[dict[str, Any]]
) -> list[dict[str, str]]:
    with open(ruta, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columnas, restval="")
        writer.writeheader()
        writer.writerows(registros)

    with open(ruta, mode="r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# --- F) Utilidades del sistema de archivos (os y shutil) ---
def utilidades_ficheros(ruta_origen: str) -> None:
    if os.path.exists(ruta_origen):
        marca: str = datetime.now().strftime("%Y%m%d_%H%M%S")
        ruta_copia: str = f"{ruta_origen}_{marca}.bak"
        shutil.copy(ruta_origen, ruta_copia)  # Copia el archivo en disco
        os.remove(ruta_copia)                 # Elimina el archivo


# ==============================================================================
# 9. PUNTO DE ENTRADA DEL PROGRAMA
# ==============================================================================
if __name__ == "__main__":
    # El código aquí dentro solo se ejecuta si lanzas este fichero directamente,
    # no cuando otro módulo (como test.py) lo importa.
    obj: SubClase = SubClase("A1", factor=3)
    print(obj.procesar("test"))