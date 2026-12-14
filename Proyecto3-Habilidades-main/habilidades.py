import shlex


class Habilidad:
    '''Abstracción del concepto de habilidad en un asistente.'''

    def __init__(self, nombre, descripcion=None):
        self.nombre = nombre
        self.descripcion = descripcion or self.__doc__

    def invocar(self):
        print(f'Se ha invocado a la habilidad {self.nombre}')

    def ayuda(self):
        texto = self.invocar.__doc__ or self.descripcion
        print(texto)


class Divisas(Habilidad):
    '''Conversión de divisas'''

    def __init__(self, *args, tasa=0.85, **kwargs):
        super().__init__(*args, **kwargs)
        self.tasa = tasa

    def invocar(self, cantidad):
        '''Convertir una cantidad la divisa original a la divisa objetivo'''
        return round(float(cantidad) * self.tasa, 2)


class Menu:
    '''Menú interactivo de gestión de habilidades.'''

    def __init__(self, habilidades):
        # habilidades es una LISTA
        # self.habilidades es un diccionario de nombre -> habilidad
        self.habilidades = {}
        for h in habilidades:
            self.habilidades[h.nombre] = h

    def ayuda(self, habilidad=None):
        '''
        Muestra ayuda del uso del menú. Si no se especifica una habilidad,
        se muestra la ayuda general. Esta ayuda general muestra la lista
        de habilidades, una por línea, y la descripción de cada habilidad.

        Si se especifica una habilidad, se muestra su ayuda específica.
        '''
        if not habilidad:
            print('Habilidades disponibles:')
            for hab in self.habilidades.values():
                print(f'\t{hab.nombre}:\t{hab.descripcion}')
            return
        if habilidad not in self.habilidades:
            print(f'Habilidad no encontrada: {habilidad}')
            return
        self.habilidades[habilidad].ayuda()

    def lanzar(self):
        '''Recibe instrucciones del usuario en bucle.'''
        while True:
            linea = input('> ')
            if self.ejecutar(linea):
                break

    def convertir_linea(self, linea):
        if not linea.strip():
            return '', []
        comando, *args = shlex.split(linea)
        return comando, args

    def ejecutar(self, linea):
        '''
        Recibe una línea del usuario y ejecuta la acción requerida

        Devuelve True cuando se desea parar la ejecución.
        '''
        comando, args = self.convertir_linea(linea)
        match comando:
            case "salir":
                return True

            case "ayuda":
                if args:
                    self.ayuda(args[0])
                else:
                    self.ayuda()

            case _:
                if comando in self.habilidades:
                    resultado = self.habilidades[comando].invocar(*args)
                    if resultado is not None:
                        print(resultado)
                else:
                    print(f'Habilidad no encontrada: {comando}')

    def emular(self, linea):
        '''Ejecuta una línea, mostrando por pantalla el comando'''
        print('>', linea)
        self.ejecutar(linea)


class MenuComas(Menu):
        def convertir_linea(self, linea):
            comando, *args = [p.strip() for p in linea.split(',')]
            return comando, args

class MenuPrompt(Menu):
    def __init__(self, habilidades, prompt='>'):
        super().__init__(habilidades)
        self.prompt = prompt

    def lanzar(self):
        while True:
            linea = input(self.prompt)
            if self.ejecutar(linea):
                break


class MenuPreguntas(Menu):
    def lanzar(self):
        while True:
            comando = input('> ')
            args = []
            i = 0

            while True:
                arg = input(f'Argumento {i}: ')
                
                if arg == '':
                    break

                args.append(arg)
                i += 1

            linea = f'{comando} ' + ' '.join(f'"{a}"' for a in args)
            if self.ejecutar(linea):
                break

def prueba_menu_simple():
    habilidades = [
        Divisas('bitcoin2euro', tasa=49929.38,
                descripcion='Conversión de bitcoins a euros'),
        Divisas('euro2bitcoin', tasa=1/49929.38,
                descripcion='Conversión de euros a bitcoins'),
    ]
    m = Menu(habilidades)
    m.emular('ayuda')
    m.emular('bitcoin2euro 100')
    m.emular('euro2bitcoin 100')
    m.emular('ayuda noexiste')
    m.emular('ayuda bitcoin2euro')


# class ListaDeLaCompra(Habilidad):
#     """Gestión muy simple de lista de la compra"""

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.productos = []

#     def invocar(self, subcomando, *args):
#         match subcomando:
#             case 'insertar':
#                 self.productos.append(args[0])
#             case 'borrar':
#                 self.productos.pop(int(args[0]))
#             case 'listar':
#                 for ix, producto in enumerate(self.productos):
#                     print(f'{ix}: {producto}')
#             case 'cantidad':
#                 return len(self.productos)
#             case _:
#                 print(f'Subcomando no encontrado: {subcomando}')

    # def ayuda(self):
    #     print("Acepta las acciones: insertar, borrar, listar y cantidad")

# Descomentar para desarrollar el apartado de Subcomandos
class HabilidadSubcomandos(Habilidad):
    '''Un tipo de habilidad que permite invocar varios sub-comandos'''

    def subcomandos(self):
        '''
        Devuelve un diccionario de subcomandos a funciones.

        p.e.:
            {
            'insertar': self.insertar_producto,
            'borrar': self.borrar_producto,
            }
        '''
        return {}

    def invocar(self, subcomando, *args):
        subs = self.subcomandos()
        if subcomando in subs:
            return subs[subcomando](*args)
        else:
            print(f'Subcomando no encontrado: {subcomando}')

    def ayuda(self):
        print('Comando:\t', self.nombre)
        print('Descripción:\t', self.descripcion)
        print('Subcomandos:')
        # Muestra información de cada uno de los subcomandos
        for nombre, funcion in self.subcomandos().items():
            print(f'\t{nombre}:\t{funcion.__doc__}')

# Descomentar para desarrollar el apartado de subcomandos
class ListaDeLaCompra(HabilidadSubcomandos):
  '''Gestión muy simple de lista de la compra'''

  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    self.productos = []

  def subcomandos(self):
    return {
      'insertar': self.insertar,
      'borrar': self.borrar,
      'listar': self.listar,
      'cantidad': self.cantidad,
      }

  def insertar(self, producto, precio=0.0, categoria="", etiquetas="", prioridad="1"):
    '''Insertar un producto nuevo'''
    if precio == 0.0 and categoria == "" and etiquetas == "" and prioridad == "1":
      self.productos.append(producto)
    else:
      self.productos.append((producto, float(precio), categoria, etiquetas.split(','), int(prioridad)))

  def listar(self):
    '''Mostrar el listado de productos'''
    for ix, producto in enumerate(self.productos):
      print(f'{ix}: {producto}')

  def borrar(self, numero):
    '''Borrar un producto'''
    self.productos.pop(int(numero))

  def cantidad(self):
    '''Mostrar el número de productos en la lista'''
    return len(self.productos)


def prueba_menu_subcomandos():
    habilidades = [
        Divisas('bitcoin2euro', tasa=49929.38),
        Divisas('euro2bitcoin', tasa=1/49929.38),
        ListaDeLaCompra('listadelacompra', 'Gestión de la lista de la compra')
    ]
    m = Menu(habilidades)
    m.emular('ayuda')
    m.emular('ayuda listadelacompra')
    m.emular(
        'listadelacompra insertar "plátanos canarios" 5.25 Alimentación "frutas,postre"')
    m.emular('listadelacompra insertar Pimientos 1.50 Alimentación')
    m.emular('listadelacompra listar')
    m.emular('listadelacompra borrar 0')
    m.emular('listadelacompra listar')

class Contador(Habilidad):
    def invocar(self, *palabras):
        texto = ' '.join(palabras)
        total_vocales = 0
        for l in texto.lower():
            if l in ('a', 'e', 'i', 'o', 'u', 'á', 'é', 'í', 'ó', 'ú'):
                total_vocales += 1
        return total_vocales

class DetectorPalindromo(Habilidad):
    def invocar(self, *palabras):
        texto = ''.join(palabras).replace(" ", "").lower()
        return texto == texto[::-1]

class Producto:
    def __init__(self, nombre: str, precio: float, categoria: str,
                 etiquetas: set | None = None, prioridad: int = 3):
        self.nombre = nombre
        self.precio = float(precio)
        self.categoria = categoria
        self.etiquetas = etiquetas if etiquetas is not None else set()
        self.prioridad = int(prioridad)
        self.comprado = False

class ListaCompraCompleta(HabilidadSubcomandos):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.productos: list[Producto] = []

    def subcomandos(self):
        return {
            'insertar': self.insertar,
            'borrar': self.borrar,
            'listar': self.mostrar_productos,
            'actualizar': self.act_precio,
            'comprado': self.cambiar_estado,
            'cantidad': self.cantidad,
            'ordenar': self.ordenar,
        }

    def insertar(self, nombre: str, precio: str, categoria: str, etiquetas: str = "", prioridad: str = 3):
            c_etiquetas = {e.strip() for e in etiquetas.split(",") if e.strip()} if etiquetas else set()
            pdto = Producto(nombre, float(precio), categoria, c_etiquetas, int(prioridad))
            self.productos.append(pdto)

    def borrar(self, indice: str):
        self.productos.pop(int(indice))

    def act_precio(self, indice:str, precio:str):
        self.productos[int(indice)].precio = float(precio)

    def cambiar_estado(self, indice:str):
        id_pdto = int(indice)
        self.productos[id_pdto].comprado = not self.productos[id_pdto].comprado

    def va_antes(self, a: Producto, b: Producto) -> bool:
        if not a.comprado and b.comprado:
            return True
        elif a.comprado == b.comprado and a.prioridad > b.prioridad:
            return True
        return False

    def ordenar(self):
        for i in range(1,len(self.productos)):
            actual = self.productos[i]
            j = i - 1
            while j >= 0 and self.va_antes(actual, self.productos[j]):
                self.productos[j + 1] = self.productos[j]
                j -= 1
            self.productos[j + 1] = actual

    def mostrar_productos(self, comprados: str = "True", etiquetas: str = "", categorias: str = ""):
        ver_comprados = str(comprados).lower() not in ("false", "0", "no")
        lista_etiquetas = [e.strip() for e in etiquetas.split(",") if e.strip()] if etiquetas else []
        lista_categorias = [c.strip() for c in categorias.split(",") if c.strip()] if categorias else []

        for ix, p in enumerate(self.productos):
            checkbox = "[x]" if p.comprado else "[ ]"
            if not ver_comprados and p.comprado:
                continue
            if lista_categorias and p.categoria not in lista_categorias:
                continue
            if lista_etiquetas and len(set(lista_etiquetas) - p.etiquetas) != 0:
                continue
            txt_etiquetas = " ".join(f"#{et}" for et in p.etiquetas)
            print(f"{ix}: {checkbox} {p.categoria} - {p.nombre} - {'*' * p.prioridad} - {p.precio} € - {txt_etiquetas}")

    def cantidad(self) -> int:
        return len(self.productos)


if __name__ == '__main__':
    print('#' * 10, 'Prueba menú simple')
    prueba_menu_simple()
    # Descomentar para probar el apartado de subcomandos
    print('#' * 10, 'Prueba menú con subcomandos')
    prueba_menu_subcomandos()
