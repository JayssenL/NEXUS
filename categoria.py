from trasfondo import Trasfondo


class Categoria:

    def __init__(self, identificador, nombre):
        self.id = identificador
        self.nombre = nombre
        self.perfiles = {}

    def anadir_personaje(self, identificador, historia, habilidades):
        nuevo_trasfondo = Trasfondo(historia, habilidades)
        self.perfiles[identificador] = nuevo_trasfondo

    def obtener_trasfondo(self, identificador):
        return self.perfiles.get(identificador)

    def modificar_trasfondo(self, identificador, historia=None,
                             habilidades=None):

        trasfondo = self.obtener_trasfondo(identificador)

        if trasfondo is None:
            return False

        if historia is not None:
            trasfondo.historia = historia

        if habilidades is not None:
            trasfondo.habilidades = habilidades

        return True

    def eliminar_personaje(self, identificador):
        return self.perfiles.pop(identificador, None) is not None
