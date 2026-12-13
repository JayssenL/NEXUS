class Trasfondo:
    def __init__(self, historia, habilidades):
        self.historia = historia
        self.habilidades = habilidades

    def convertir_diccionario(self):
        return {
            "historia": self.historia,
            "habilidades": self.habilidades
        }
