class Ticket:
    def __init__(self, titulo: str, codigo_equipo: str, categoria: str = "General", etiquetas: tuple = (), urgencia: int = 3) -> None:
        self.titulo: str = titulo
        self.codigo_equipo: str = codigo_equipo
        self.categoria: str = categoria
        self.etiquetas: tuple[str, ...] = etiquetas
        self.urgencia: int = urgencia
        self.resuelto: bool = False
        self.es_critico: bool = urgencia == 5

        if not self.es_critico:
            for i in titulo.lower().split():
                if i == "caida" or i == "error":
                    self.es_critico = True
                    break

    def cambiar_estado(self) -> None:
        self.resuelto = not self.resuelto

class SistemaSoporte:
    def __init__(self) -> None:
        self.tickets: list[Ticket] = []

    def registrar_ticket(self, ticket: Ticket) -> None:
        self.tickets.append(ticket)

    def borrar_ticket(self, indice: int) -> bool:
        if 0 <= indice < len(self.tickets):
            self.tickets.pop(indice)
            return True
        return False

    def filtrar_urgentes(self, umbral: int = 4) -> list[Ticket]:
        lista_urgentes = []
        for t in self.tickets:
            if not t.resuelto and t.urgencia >= umbral:
                lista_urgentes.append(t)

        return lista_urgentes

    def ordenar_por_urgencia(self) -> None:
        for i in range(1, len(self.tickets)):
            actual = self.tickets[i]
            j = i - 1

            while j >= 0 and actual.urgencia > self.tickets[j].urgencia:
                self.tickets[j+1] = self.tickets[j] 
                j -= 1

            self.tickets[j+1] = actual

    def resumen_etiquetas(self) -> dict[str, int]:
        resumen: dict[str, int] = {}
        
        for t in self.tickets:
            for e in t.etiquetas:
                if e in resumen:
                    resumen[e] += 1
                else:
                    resumen[e] = 1

        return resumen

    def mostrar_tickets(self) -> None:
        if self.tickets:
            for i, t in enumerate(self.tickets):
                estado = "[PENDIENTE]" if not t.resuelto else "[LISTO]"
                etiquetas = " ".join(f"{et}" for et in t.etiquetas)
                print(f"{i}: {estado} {t.titulo} (Equipo: {t.codigo_equipo}) - Urgencia: {t.urgencia} | {etiquetas}")
        else:
            print("No hay tickets registrados")

if __name__ == "__main__":
    sistema: SistemaSoporte = SistemaSoporte()

    while True:
        print("\n--- MENÚ HELPDESK ---")
        print("1 -> Nuevo ticket")
        print("2 -> Listar tickets")
        print("3 -> Filtrar urgentes")
        print("4 -> Ordenar por urgencia")
        print("5 -> Resolver ticket")
        print("6 -> Salir")

        opcion: str = input("Elige una opción: ").strip() 

        match opcion: 
            case "1":
                print("\nRellene los siguientes campos:")
                
                titulo: str = input("* Título: ").strip()
                equipo: str = input("* Código del equipo: ").strip()

                cat_in: str = input("Categoría (Enter para 'General'): ").strip()
                categoria: str = cat_in if cat_in else "General"

                etiq_in: str = input("Etiquetas separadas por comas (Enter para ninguna): ").strip()
                etiquetas: tuple[str, ...] = tuple(e.strip() for e in etiq_in.split(",")) if etiq_in else ()

                urg_in: str = input("Urgencia 1-5 (Enter para 3): ").strip()
                urgencia: int = int(urg_in) if urg_in else 3

                nuevo: Ticket = Ticket(titulo, equipo, categoria, etiquetas, urgencia)
                sistema.registrar_ticket(nuevo)

            case "2":
                sistema.mostrar_tickets()
                
            case "3":
                umbral: int = input("Ingrese el umbral de urgencia: (Por defecto 4) ")
                sistema.filtrar_urgentes(umbral)

            case "4":
                sistema.ordenar_por_urgencia
                print("\n Tickets ordenados:")
                sistema.mostrar_tickets()

            case "5":
                id_ticket: int = int(input("Ingrese el ID del ticket a resolver: "))
                sistema.
            
            case "6":
                print("Saliendo...")
                break
            
            case _:
                print("Opción invalida")