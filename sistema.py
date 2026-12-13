import json

from trasfondo import Trasfondo
import uuid

from personajes import Personaje
from categoria import Categoria


class SistemaPersonajes:

    def __init__(self, ruta_archivo="nexus_datos.json"):
        self.personajes = {}
        self.categorias = {}
        self.ruta_archivo = ruta_archivo

        # Recuperar los datos al iniciar el sistema
        self.cargar_datos()

    # CREAR PERSONAJE
    def crear_personaje(self, nombre, apellido):
        identificador = str(uuid.uuid4())

        personaje = Personaje(identificador, nombre, apellido)

        self.personajes[identificador] = personaje

        self.guardar_datos()

        return personaje

    # CREAR CATEGORIA
    def crear_categoria(self, nombre):
        identificador = str(uuid.uuid4())

        categoria = Categoria(identificador, nombre)

        self.categorias[identificador] = categoria

        self.guardar_datos()

        return categoria

    # ASIGNAR PERSONAJE A CATEGORIA
    def asignar_personaje(self, id_personaje, id_categoria,
                      historia="", habilidades=""):

        personaje = self.personajes.get(id_personaje)
        categoria = self.categorias.get(id_categoria)

        # Comprobar que ambos existen
        if personaje is None or categoria is None:
            return False

        # Evitar asignaciones duplicadas
        if id_personaje in categoria.perfiles:
            return False

        # Crear la asignacion
        categoria.anadir_personaje(
            id_personaje,
            historia,
            habilidades
        )

        # Guardar automaticamente
        self.guardar_datos()

        return True



    # BUSCAR PERSONAJE
    def buscar_personaje(self, identificador):

        return self.personajes.get(identificador)

    # OBTENER PERSONAJES DE UNA CATEGORIA
    def obtener_personajes_categoria(self, id_categoria):

        categoria = self.categorias.get(id_categoria)

        if categoria is None:
            return []

        resultado = []

        for identificador in categoria.perfiles:

            personaje = self.personajes.get(identificador)

            if personaje is not None:
                resultado.append(personaje)

        return resultado

    # OBTENER TRASFONDO SEGUN CATEGORIA
    def obtener_trasfondo(self, id_personaje, id_categoria):

        categoria = self.categorias.get(id_categoria)

        if categoria is None:
            return None

        return categoria.obtener_trasfondo(id_personaje)

    # MODIFICAR TRASFONDO SEGUN CATEGORIA
    def modificar_trasfondo(self, id_personaje, id_categoria,
                        historia=None, habilidades=None):

        categoria = self.categorias.get(id_categoria)

        if categoria is None:
            return False

        resultado = categoria.modificar_trasfondo(
            id_personaje,
            historia,
            habilidades
        )

        if resultado:
            self.guardar_datos()

        return resultado
    def quitar_personaje_categoria(self, id_personaje, id_categoria):

        categoria = self.categorias.get(id_categoria)

        if categoria is None:
            return False

        resultado = categoria.eliminar_personaje(id_personaje)

        if resultado:
            self.guardar_datos()

        return resultado

    def eliminar_categoria(self, id_categoria):

        if id_categoria not in self.categorias:
            return False

        del self.categorias[id_categoria]

        self.guardar_datos()

        return True

    def eliminar_personaje(self, identificador):

        if identificador not in self.personajes:
            return False

        # Eliminar el personaje del sistema
        del self.personajes[identificador]

        # Eliminar sus perfiles de todas las categorias
        for categoria in self.categorias.values():
            categoria.eliminar_personaje(identificador)

        self.guardar_datos()

        return True


     # GUARDAR INFORMACION EN JSON
    def guardar_datos(self):

        datos = {
            "personajes": {},
            "categorias": {}
        }

        # Guardar personajes
        for identificador, personaje in self.personajes.items():

            datos["personajes"][identificador] = (
                personaje.convertir_diccionario()
            )

        # Guardar categorias y sus perfiles
        for identificador, categoria in self.categorias.items():

            datos["categorias"][identificador] = {
                "id": categoria.id,
                "nombre": categoria.nombre,
                "perfiles": {}
            }

            for id_personaje, trasfondo in categoria.perfiles.items():

                datos["categorias"][identificador]["perfiles"][id_personaje] = (
                    trasfondo.convertir_diccionario()
                )

        # Escribir el archivo JSON
        with open(self.ruta_archivo, "w", encoding="utf-8") as archivo:

            json.dump(
                datos,
                archivo,
                indent=4,
                ensure_ascii=False
            )

        return True
# CARGAR INFORMACION DESDE JSON
    def cargar_datos(self):

        try:
            with open(self.ruta_archivo, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)

        except FileNotFoundError:
            return False

        # Limpiar los datos actuales
        self.personajes = {}
        self.categorias = {}

        # Recuperar personajes
        for identificador, informacion in datos["personajes"].items():

            personaje = Personaje(
                identificador,
                informacion["nombre"],
                informacion["apellido"]
            )

            self.personajes[identificador] = personaje

        # Recuperar categorias
        for identificador, informacion in datos["categorias"].items():

            categoria = Categoria(
                identificador,
                informacion["nombre"]
            )

            # Recuperar perfiles de cada categoria
            for id_personaje, perfil in informacion["perfiles"].items():

                trasfondo = Trasfondo(
                    perfil["historia"],
                    perfil["habilidades"]
                )

                categoria.perfiles[id_personaje] = trasfondo

            self.categorias[identificador] = categoria

        return True
