class Token:
    """ Clase que representa un token definido por su nombre y tipo de token, se utiliza como la datos que sirve
        comunicar con todos"""
    def __init__(self, lexema, tipo):
        self.lexema = lexema
        self.tipo = tipo # Instancia de TipoToken

    def __str__(self):
        return f"[{self.tipo.nombre}: '{self.lexema}']"
