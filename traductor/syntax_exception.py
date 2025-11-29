class SyntaxException(Exception):
    def __init__(self, esperado=None, encontrado=None):
        """
        Clase que sirve para mostra la error:
        Si recibe solo un mensaje, lo muestra directo.
        Si recibe 'esperado' y 'encontrado', genera el mensaje estilo Java.
        """
        if encontrado is None:
            super().__init__(esperado)
        else:
            mensaje = f"Se esperaba un token '{esperado}' y se encontró '{encontrado}'"
            super().__init__(mensaje)