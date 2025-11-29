class LexicalException(Exception):
    """ Clase que representa un error en la analisis lexico"""
    def __init__(self, mensaje):
        super().__init__(f"El token '{mensaje}' es inválido")