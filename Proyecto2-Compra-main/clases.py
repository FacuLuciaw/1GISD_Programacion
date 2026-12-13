class Producto:

    def __init__(self, nombre: str, precio: float | int, categoria: str,  etiquetas: set = None, prioridad: int = 3):
        self.nombre = nombre
        self.precio = precio
        self.categoria = categoria
        self.etiquetas = set(etiquetas) if not None else set()
        self.prioridad = prioridad
        self.comprado = False


class ListaCompra:
    def __init__(self, productos: list[Producto] = None):
        self.productos = productos if productos is not None else []

    def insertar(self, nombre: str, precio: float | int, categoria: str, etiquetas: list[str] = [], prioridad: int = 3):
        '''Añade un producto nuevo a la lista con los parámetros dados'''
        pdto = Producto(nombre, precio, categoria, etiquetas, prioridad)
        self.productos.append(pdto)

    def borrar(self, indice: int):
        '''Borra de la lista el producto que se encuentra en la posición indicada'''
        self.productos.pop(indice)

    def actualizar_precio(self, indice: int, precio: float):
        '''Actualiza el precio del producto con el índice dado'''
        self.productos[indice].precio = precio

    def cambiar_estado(self, indice: int):
        '''Cambia el estado del producto con el índice dado entre comprado o no'''
        estado = self.productos[indice].comprado
        self.productos[indice].comprado = not estado

    def va_antes(self, a: Producto, b: Producto) -> bool:
        if (not a.comprado and b.comprado):
            return True
        elif (a.comprado == b.comprado and a.prioridad > b.prioridad):
            return True

        return False

    def ordenar(self):
        '''Ordena la lista de productos en función de su prioridad, y de si han sido ya comprados o no.'''
        for i in range(1, len(self.productos)):
            actual = self.productos[i]
            j = i - 1

            while j >= 0 and self.va_antes(actual, self.productos[j]):
                self.productos[j+1] = self.productos[j]
                j -= 1

            self.productos[j + 1] = actual

    def mostrar_productos(self, comprados: bool = True, etiquetas: list[str] = [], categorias: list[str] = []):
        '''
        Muestra por pantalla todos los productos con su información. Si un producto ya ha sido comprado, se marca con una x al comienzo.
        La prioridad se indicará mediante el uso de asteriscos (*), es decir, un artículo con prioridad 5 se representará mediante cinco asteriscos (*****).
        Si comprados es False, no se muestran los productos ya comprados.
        etiquetas es una tupla o lista con etiquetas o aclaraciones.
        Si está vacía, se muestran todos los productos. Si contiene alguna etiqueta, sólo se muestran los productos que tengan todas las etiquetas proporcionadas.
        Categorias es una lista con las categorías que se quieren obtener. Si está vacía, se muestran todos los productos. Si contiene alguna categoría, solo se muestran los productos cuya categoría esté contenida en la lista.

        Ejemplo en que sólo un producto ha sido comprado:
        >>> mostrar_productos()
        [x] Alimentación - Arroz integral - *** - 0.72 € - #risotto #arroz a la cubana
        [ ] Alimentación - Huevos - * - 1.20 € - #arroz a la cubana #tortilla 
        [ ] Cosméticos - Desmaquillante - ***** - 4.50 € - #fiesta #teatro

        >>> mostrar_productos(etiquetas=('arroz a la cubana'))
        [x] Alimentación - Arroz integral - *** - 0.72 € - #risotto #arroz a la cubana
        [ ] Alimentación - Huevos - * - 1.20 € - #arroz a la cubana #tortilla
        '''
        for p in self.productos:
            checkbox = "[X]" if p.comprado else "[ ]"
            
            if comprados is False and p.comprado is True:
                continue

            if categorias and p.categoria not in categorias:
                continue

            if etiquetas and len(set(etiquetas) - p.etiquetas) != 0:
                continue
            
            txt_etiquetas = "#".join(f"{et}" for et in p.etiquetas)
            print(f"{checkbox} {p.categoria} - {p.nombre} - {'*' * p.prioridad} - {p.precio} € - {txt_etiquetas}")