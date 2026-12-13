
class Personaje:
    def __init__(self, identificador, nombre, apellido):
        self.id = identificador
        self.nombre = nombre
        self.apellido = apellido

    def mostrar(self):
        print("\n--------------------------")
        print(f"ID: {self.id}")
        print(f"Nombre: {self.nombre}")
        print(f"Apellido: {self.apellido}")
        print("--------------------------")
    def convertir_diccionario(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "apellido": self.apellido
        }
