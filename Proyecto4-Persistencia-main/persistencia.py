import pickle
import os
import csv
import json
import shutil

from datetime import datetime

from habilidades import HabilidadSubcomandos

FICHERO_PICKLE = "estado.pickle"
FICHERO_JSON = "estado.json"


def leer_estado_pickle(fichero=FICHERO_PICKLE):
    if not os.path.exists(fichero):
        return {}

    with open(fichero, "rb") as f:
        return pickle.load(f)


def guardar_estado_pickle(estado, fichero=FICHERO_PICKLE):
    with open(fichero, "wb") as f:
        pickle.dump(estado, f)


def leer_estado_json(fichero=FICHERO_JSON):
    """Recupera el estado desde un JSON"""
    if not os.path.exists(fichero):
        return {}

    with open(fichero, "r", encoding="utf8") as f:
        return json.load(f)


def guardar_estado_json(estado, fichero=FICHERO_JSON):
    """Guarda el estado proporcionado en un JSON"""
    with open(fichero, "w", encoding="utf8") as f:
        json.dump(estado, f)


class Almacen:
    """Clase genérica para los almacenes de estado"""

    def guardar(self, estado):
        """Guarda el valor del estado."""
        raise NotImplementedError

    def leer(self, defecto=None):
        """Devuelve el valor guardado del estado"""
        raise NotImplementedError


class EnMemoria(Almacen):
    """Guarda valores en memoria (sin persistencia en disco)"""

    def __init__(self):
        self.estado = {}

    def guardar(self, estado):
        self.estado = estado.copy()

    def leer(self, defecto=None):
        return self.estado or defecto


class AlmacenFichero(Almacen):
    """Clase para heredar en los almacenes que usen un fichero"""

    def __init__(self, fichero):
        self.fichero = fichero


class AlmacenPickle(Almacen):
    def __init__(self, fichero):
        self.fichero = fichero

    def guardar(self, estado):
        guardar_estado_pickle(estado, self.fichero)

    def leer(self, defecto=None):
        if not os.path.exists(self.fichero):
            return defecto
        
        return leer_estado_pickle(self.fichero)


class AlmacenJSON(Almacen):
    def __init__(self, fichero):
        self.fichero = fichero

    def guardar(self, estado):
        guardar_estado_json(estado, self.fichero)

    def leer(self, defecto={}):
        if not os.path.exists(self.fichero):
            return defecto
        
        return leer_estado_json(self.fichero)


class MultiAlmacen(Almacen):
    def __init__(self, almacenes):
        self.almacenes = almacenes

    def guardar(self, estado):
        for a in self.almacenes:
            a.guardar(estado)

    def leer(self, *args, **kwargs):
        return self.almacenes[0].leer(*args, **kwargs)


class ListaDeLaCompra(HabilidadSubcomandos):
    """Gestión de lista de la compra que incluye excepciones"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.productos = []

    def subcomandos(self):
        return {
            "insertar": self.insertar,
            "borrar": self.borrar,
            "listar": self.listar,
            "cantidad": self.cantidad,
        }

    def insertar(self, producto):
        """Insertar un producto nuevo, lanzando una excepción si el producto es nulo o contiene un string vacío"""
        if not producto or not str(producto).strip():
            raise ValueError("El producto no puede estar vacio")
        self.productos.append(producto)

    def listar(self):
        """Mostrar el listado de productos"""
        for ix, producto in enumerate(self.productos):
            print(f"{ix}: {producto}")

    def borrar(self, numero):
        """Borrar un producto, lanzando una excepción si el número de producto recibido no existe"""
        if 0 <= int(numero) < len(self.productos):
            self.productos.pop(int(numero))
        else:
            raise IndexError("El producto no existe")

    def cantidad(self):
        """Mostrar el número de productos en la lista"""
        return len(self.productos)


class ListaDeLaCompraAlmacenada(ListaDeLaCompra):
    def __init__(self, *args, almacen=EnMemoria, **kwargs):
        super().__init__(*args, **kwargs)
        self.almacen = almacen() if almacen is EnMemoria else almacen
        self.productos = self.almacen.leer(defecto=[]) or []

    def insertar(self, producto):
        super().insertar(producto)
        self.almacen.guardar(self.productos)

    def borrar(self, numero):
        super().borrar(numero)
        self.almacen.guardar(self.productos)

class AlmacenBackup(Almacen):
    def __init__(self, almacen):
        self.almacen = almacen
        self.copias = []

    def leer(self, *args, **kwargs):
        return self.almacen.leer(*args, **kwargs)

    def guardar(self, estado):
        if os.path.exists(self.almacen.fichero):
            marca = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            destino = f"{self.almacen.fichero}_copia_{marca}.bak"
            shutil.copy(self.almacen.fichero, destino)
            self.copias.append(destino)
        self.almacen.guardar(estado)

class ListaContactos(HabilidadSubcomandos):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.contactos = {}

    def subcomandos(self):
        return {
            "insertar": self.insertar,
            "borrar": self.borrar,
            "listar": self.listar,
            "buscar": self.buscar,
            "cantidad": self.cantidad,
        }

    def insertar(self, nombre, telefono, correo=""):
        if not nombre or not str(nombre).strip():
            raise ValueError("El nombre de contacto no puede estar vacio")
        self.contactos[nombre] = {"telefono": telefono, "correo":correo}

    def borrar(self, nombre):
        if nombre not in self.contactos:
            raise KeyError("El contacto no existe")
        del self.contactos[nombre]

    def listar(self):
        for nombre, datos in self.contactos.items():
           print(f"{nombre}: {datos['telefono']} ({datos['correo']})")

    def buscar(self, nombre):
        if nombre in self.contactos:
            print(self.contactos[nombre])
        else:
            raise KeyError("No se encontro el contacto")

    def cantidad(self):
        return len(self.contactos)

class AlmacenCSV(AlmacenFichero):
    def __init__(self, fichero):
        self.fichero = fichero

    def guardar(self, estado):
        with open(self.fichero, mode='w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f, delimiter=',')
            for c, v in estado.items():
                writer.writerow([c, json.dumps(v)])

    def leer(self, defecto=None):
        if not os.path.exists(self.fichero):
            return defecto

        with open(self.fichero, mode='r', newline='', encoding='utf-8') as f:
            resultado = {}
            reader = csv.reader(f)
            for fila in reader:
                if not fila:
                    continue
                clave, valor = fila
                resultado[clave] = json.loads(valor)
            
            return resultado

class AlmacenCSVAvanzado(AlmacenFichero):
    def __init__(self, fichero):
        self.fichero = fichero

    def guardar(self, estado):
        with open(self.fichero, mode='w', encoding='utf-8', newline='') as f:
            serializada = {c: json.dumps(v) for c, v in estado.items()}
            writer = csv.DictWriter(f, fieldnames=list(serializada.keys()))
            writer.writeheader()
            writer.writerow(serializada)

    def leer(self, defecto=None):
        if not os.path.exists(self.fichero):
            return defecto

        with open(self.fichero, mode='r', encoding='utf-8', newline='') as f:
            reader = csv.DictReader(f)
            fila = next(reader, None) 

            if fila is None:
                return defecto
            return {c: json.loads(v) for c, v in fila.items()}

class AlmacenCSVBackup(AlmacenCSV):
    def guardar(self, estado):
        with open(self.fichero, mode="a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter=",")
            marca = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([marca, json.dumps(estado)])

    def leer(self, defecto=None):
        if not os.path.exists(self.fichero):
            return defecto

        with open(self.fichero, mode="r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            ultima_fila = None
            for fila in reader:
                if fila:
                    ultima_fila = fila

            if ultima_fila is None:
                return defecto
            return json.loads(ultima_fila[1])

class AlmacenCSVBackupAvanzado(AlmacenCSVAvanzado):
    def guardar(self, estado):
        serializada = {c: json.dumps(v) for c, v in estado.items()}
        filas_previas = []
        cabeceras = list(serializada.keys())

        if os.path.exists(self.fichero):
            with open(self.fichero, mode="r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f, restval=json.dumps(None))
                if reader.fieldnames:
                    cabeceras = list(reader.fieldnames)
                    for clave in serializada:
                        if clave not in cabeceras:
                            cabeceras.append(clave)
                for fila in reader:
                    filas_previas.append(fila)

        with open(self.fichero, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=cabeceras, restval=json.dumps(None)
            )
            writer.writeheader()
            writer.writerows(filas_previas)
            writer.writerow(serializada)

    def leer(self, defecto=None):
        if not os.path.exists(self.fichero):
            return defecto

        with open(self.fichero, mode="r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f, restval=json.dumps(None))
            ultima_fila = None
            for fila in reader:
                if fila:
                    ultima_fila = fila

            if ultima_fila is None:
                return defecto
            return {c: json.loads(v) for c, v in ultima_fila.items()}