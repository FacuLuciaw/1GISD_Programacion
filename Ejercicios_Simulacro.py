"""
CUADERNO DE EJERCICIOS - AMPLIACIÓN DE PROYECTOS (P1 - P4)
Cada ejercicio implementa una funcionalidad completa sobre los modelos base
con anotaciones de tipos (type hints) estrictas y pruebas en __main__.
"""

from datetime import datetime
from enum import Enum
import csv
import json
import os
import shlex
import shutil
from typing import Any


# ==============================================================================
# EJERCICIO 1 (UTILIDADES - P1): CIFRADO CÉSAR Y ANÁLISIS DE FRECUENCIAS
# ==============================================================================
def cifrar_cesar(texto: str, desplazamiento: int = 3) -> str:
    """Desplaza cada letra del alfabeto español/inglés manteniendo mayúsculas."""
    alfabeto: str = "abcdefghijklmnopqrstuvwxyz"
    resultado: list[str] = []

    for caracter in texto:
        es_mayus: bool = caracter.isupper()
        letra: str = caracter.lower()
        if letra in alfabeto:
            indice_nuevo: int = (alfabeto.index(letra) + desplazamiento) % len(alfabeto)
            transformada: str = alfabeto[indice_nuevo]
            resultado.append(transformada.upper() if es_mayus else transformada)
        else:
            resultado.append(caracter)

    return "".join(resultado)


def umbral_temperaturas(
    lecturas: dict[str, float], limite: float = 25.0
) -> tuple[str | None, list[str]]:
    """Devuelve la fecha de temperatura máxima y las fechas que superan el límite."""
    if not lecturas:
        return None, []
    fecha_max: str = max(lecturas, key=lambda k: lecturas[k])
    superan: list[str] = [fecha for fecha, temp in lecturas.items() if temp > limite]
    return fecha_max, superan


# ==============================================================================
# EJERCICIO 2 (LISTA DE COMPRA - P2): FILTRADO MULTI-CRITERIO Y ORDENACIÓN
# ==============================================================================
class Prioridad(Enum):
    BAJA = 1
    MEDIA = 2
    ALTA = 3


class Articulo:
    def __init__(
        self,
        nombre: str,
        precio: float,
        categoria: str = "General",
        etiquetas: set[str] | None = None,
        prioridad: Prioridad = Prioridad.MEDIA,
    ) -> None:
        if not nombre.strip() or precio < 0:
            raise ValueError("Datos de artículo inválidos")
        self.nombre: str = nombre.strip()
        self.precio: float = float(precio)
        self.categoria: str = categoria
        self.etiquetas: set[str] = etiquetas if etiquetas is not None else set()
        self.prioridad: Prioridad = prioridad
        self.comprado: bool = False

    def __repr__(self) -> str:
        marca: str = "x" if self.comprado else " "
        return f"[{marca}] {self.nombre} ({self.precio:.2f}€) [{self.prioridad.name}]"


class GestorListaAvanzada:
    def __init__(self) -> None:
        self.articulos: list[Articulo] = []

    def insertar(self, articulo: Articulo) -> None:
        self.articulos.append(articulo)

    def buscar_por_nombre(self, nombre: str) -> Articulo:
        """Localiza un artículo por nombre (insensible a mayúsculas)."""
        objetivo: str = nombre.strip().lower()
        for art in self.articulos:
            if art.nombre.lower() == objetivo:
                return art
        raise KeyError(f"Artículo '{nombre}' no encontrado")

    def borrar_por_nombre(self, nombre: str) -> Articulo:
        art: Articulo = self.buscar_por_nombre(nombre)
        self.articulos.remove(art)
        return art

    def filtrar(
        self,
        solo_pendientes: bool = False,
        categoria: str | None = None,
        etiquetas_req: set[str] | None = None,
        precio_max: float | None = None,
    ) -> list[Articulo]:
        """Filtra artículos combinando múltiples condiciones opcionales."""
        resultado: list[Articulo] = []
        for art in self.articulos:
            if solo_pendientes and art.comprado:
                continue
            if categoria is not None and art.categoria.lower() != categoria.lower():
                continue
            if etiquetas_req is not None and not (etiquetas_req <= art.etiquetas):
                continue
            if precio_max is not None and art.precio > precio_max:
                continue
            resultado.append(art)
        return resultado

    def ordenar_por_prioridad_y_precio(self) -> None:
        """Insertion Sort in-place: mayor prioridad primero; a igualdad, menor precio."""
        for i in range(1, len(self.articulos)):
            actual: Articulo = self.articulos[i]
            j: int = i - 1
            while j >= 0 and (
                (self.articulos[j].prioridad.value < actual.prioridad.value)
                or (
                    self.articulos[j].prioridad.value == actual.prioridad.value
                    and self.articulos[j].precio > actual.precio
                )
            ):
                self.articulos[j + 1] = self.articulos[j]
                j -= 1
            self.articulos[j + 1] = actual

    def coste_pendiente(self) -> float:
        return round(sum(a.precio for a in self.articulos if not a.comprado), 2)


# ==============================================================================
# EJERCICIO 3 (HABILIDADES Y MENÚS - P3): GESTIÓN DINÁMICA Y VARIANTES DE MENÚ
# ==============================================================================
class HabilidadBase:
    def __init__(self, nombre: str, descripcion: str | None = None) -> None:
        self.nombre: str = nombre
        self.descripcion: str = descripcion or self.__doc__ or ""

    def invocar(self, *args: Any, **kwargs: Any) -> Any:
        raise NotImplementedError


class HabilidadCompuesta(HabilidadBase):
    def subcomandos(self) -> dict[str, Any]:
        return {}

    def invocar(self, subcomando: str = "", *args: Any) -> Any:
        acciones: dict[str, Any] = self.subcomandos()
        if subcomando not in acciones:
            raise ValueError(f"Subcomando '{subcomando}' inválido")
        return acciones[subcomando](*args)


class MenuExtensible:
    """Menú capaz de añadir, deshabilitar y listar habilidades en caliente."""

    def __init__(self, habilidades: list[HabilidadBase] | None = None) -> None:
        lista: list[HabilidadBase] = habilidades if habilidades is not None else []
        self.habilidades: dict[str, HabilidadBase] = {h.nombre: h for h in lista}

    def anadir_habilidad(
        self, clase_habilidad: type[HabilidadBase], nombre: str, *args: Any, **kwargs: Any
    ) -> None:
        """Instancia y registra dinámicamente una nueva habilidad."""
        nueva: HabilidadBase = clase_habilidad(nombre, *args, **kwargs)
        self.habilidades[nombre] = nueva

    def deshabilitar_habilidad(self, nombre: str) -> None:
        """Elimina una habilidad activa del menú."""
        if nombre not in self.habilidades:
            raise KeyError(f"La habilidad '{nombre}' no está activa")
        del self.habilidades[nombre]

    def convertir_linea(self, linea: str) -> tuple[str, list[str]]:
        partes: list[str] = shlex.split(linea)
        if not partes:
            return "", []
        return partes[0], partes[1:]

    def ejecutar(self, linea: str) -> Any:
        comando, args = self.convertir_linea(linea)
        if not comando:
            return None
        if comando not in self.habilidades:
            raise KeyError(f"Comando desconocido: {comando}")
        return self.habilidades[comando].invocar(*args)


class MenuPuntoYComa(MenuExtensible):
    """Variante de menú que separa comando y argumentos por punto y coma (;)."""

    def convertir_linea(self, linea: str) -> tuple[str, list[str]]:
        trozos: list[str] = [t.strip() for t in linea.split(";") if t.strip()]
        if not trozos:
            return "", []
        return trozos[0], trozos[1:]


# ==============================================================================
# EJERCICIO 4 (PERSISTENCIA - P4): ALMACÉN CSV HISTÓRICO Y SINCRONIZACIÓN
# ==============================================================================
class AlmacenBase:
    def guardar(self, estado: Any) -> None:
        raise NotImplementedError

    def leer(self, defecto: Any = None) -> Any:
        raise NotImplementedError


class AlmacenJSONSeguro(AlmacenBase):
    """Almacén JSON con respaldo automático previo a cada escritura."""

    def __init__(self, fichero: str, crear_backup: bool = True) -> None:
        self.fichero: str = fichero
        self.crear_backup: bool = crear_backup
        self.copias: list[str] = []

    def guardar(self, estado: Any) -> None:
        if self.crear_backup and os.path.exists(self.fichero):
            marca: str = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            destino: str = f"{self.fichero}_copia_{marca}"
            shutil.copy(self.fichero, destino)
            self.copias.append(destino)

        with open(self.fichero, mode="w", encoding="utf-8") as f:
            json.dump(estado, f, indent=2, ensure_ascii=False)

    def leer(self, defecto: Any = None) -> Any:
        if not os.path.exists(self.fichero):
            return defecto
        with open(self.fichero, mode="r", encoding="utf-8") as f:
            return json.load(f)


class AlmacenCSVColumnasDinamicas(AlmacenBase):
    """Guarda estados como filas de un CSV adaptando columnas si aparecen claves nuevas."""

    def __init__(self, fichero: str) -> None:
        self.fichero: str = fichero

    def guardar(self, estado: dict[str, Any]) -> None:
        serializada: dict[str, str] = {k: json.dumps(v) for k, v in estado.items()}
        filas_previas: list[dict[str, str]] = []
        cabeceras: list[str] = list(serializada.keys())

        if os.path.exists(self.fichero):
            with open(self.fichero, mode="r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f, restval=json.dumps(None))
                if reader.fieldnames:
                    cabeceras = list(reader.fieldnames)
                    for clave in serializada:
                        if clave not in cabeceras:
                            cabeceras.append(clave)
                filas_previas = list(reader)

        with open(self.fichero, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=cabeceras, restval=json.dumps(None))
            writer.writeheader()
            writer.writerows(filas_previas)
            writer.writerow(serializada)

    def leer(self, defecto: Any = None) -> Any:
        if not os.path.exists(self.fichero):
            return defecto
        with open(self.fichero, mode="r", encoding="utf-8", newline="") as f:
            ultima: dict[str, str] | None = None
            for fila in csv.DictReader(f, restval=json.dumps(None)):
                if fila:
                    ultima = fila
            if ultima is None:
                return defecto
            return {k: json.loads(v) for k, v in ultima.items()}


class GestorPersistente(GestorListaAvanzada):
    """Combina la lógica de gestión en memoria con sincronización en disco."""

    def __init__(self, almacen: AlmacenBase) -> None:
        super().__init__()
        self.almacen: AlmacenBase = almacen
        datos_guardados: list[dict[str, Any]] = self.almacen.leer(defecto=[])
        for item in datos_guardados:
            art = Articulo(
                nombre=item["nombre"],
                precio=item["precio"],
                categoria=item.get("categoria", "General"),
                etiquetas=set(item.get("etiquetas", [])),
                prioridad=Prioridad[item.get("prioridad", "MEDIA")],
            )
            art.comprado = item.get("comprado", False)
            self.articulos.append(art)

    def _sincronizar(self) -> None:
        serializado: list[dict[str, Any]] = [
            {
                "nombre": a.nombre,
                "precio": a.precio,
                "categoria": a.categoria,
                "etiquetas": list(a.etiquetas),
                "prioridad": a.prioridad.name,
                "comprado": a.comprado,
            }
            for a in self.articulos
        ]
        self.almacen.guardar(serializado)

    def insertar(self, articulo: Articulo) -> None:
        super().insertar(articulo)
        self._sincronizar()

    def borrar_por_nombre(self, nombre: str) -> Articulo:
        eliminado: Articulo = super().borrar_por_nombre(nombre)
        self._sincronizar()
        return eliminado


# ==============================================================================
# BLOQUE DE VERIFICACIÓN Y LIMPIEZA AUTOMÁTICA
# ==============================================================================
if __name__ == "__main__":
    # 1. Prueba Ejercicio 1
    cifrado: str = cifrar_cesar("Examen Python 2026!", 3)
    f_max, alertas = umbral_temperaturas({"2026-05-01": 22.0, "2026-05-02": 28.5}, 25.0)
    print(f"Ej1 -> Cifrado: {cifrado} | Máx: {f_max} | Alertas: {alertas}")

    # 2. Prueba Ejercicio 2 y 4 integrados
    ruta_json: str = "_temp_ejercicios.json"
    ruta_csv: str = "_temp_ejercicios.csv"
    almacen_j = AlmacenJSONSeguro(ruta_json)

    gestor = GestorPersistente(almacen_j)
    gestor.insertar(Articulo("Aceite", 8.90, "Despensa", {"bio", "cocina"}, Prioridad.ALTA))
    gestor.insertar(Articulo("Pan", 1.10, "Panadería", {"desayuno"}, Prioridad.ALTA))
    gestor.ordenar_por_prioridad_y_precio()
    print("Ej2 -> Ordenados:", gestor.articulos, "| Coste:", gestor.coste_pendiente())

    # Recarga desde disco en una nueva instancia
    gestor_recargado = GestorPersistente(almacen_j)
    print("Ej4 -> Recuperados desde disco:", len(gestor_recargado.articulos))

    # Prueba CSV con columnas dinámicas
    almacen_c = AlmacenCSVColumnasDinamicas(ruta_csv)
    almacen_c.guardar({"usuario": "Ana", "puntos": 10})
    almacen_c.guardar({"usuario": "Ana", "puntos": 25, "nivel": 2})
    print("Ej4 -> CSV dinámico:", almacen_c.leer())

    # 3. Prueba Ejercicio 3
    class HabilidadTexto(HabilidadBase):
        def invocar(self, palabra: str) -> str:
            return palabra.upper()

    menu = MenuPuntoYComa()
    menu.anadir_habilidad(HabilidadTexto, "mayus")
    print("Ej3 -> Menú ';':", menu.ejecutar("mayus; hola mundo"))

    # Limpieza de archivos temporales
    for temp in [ruta_json, ruta_csv, *almacen_j.copias]:
        if os.path.exists(temp):
            os.remove(temp)