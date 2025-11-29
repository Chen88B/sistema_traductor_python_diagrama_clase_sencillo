class TipoToken:
    """
    Clase que representa un tipo de token con su nombre y su patrón (regex).
    Sirve para el analizador léxico del proyecto traductor Python → UML.
    """
    # Palabras clave
    CLASS = "CLASS"
    DEF = "DEF"
    SELF = "SELF"
    IF = "IF"
    ELSE = "ELSE"
    ELIF = "ELIF"
    WHILE = "WHILE"
    FOR = "FOR"
    IN = "IN"  # Necesario para 'for x in y'

    # Identificadores y Tipos
    IDENTIFICADOR = "IDENTIFICADOR"

    # OPERADORES
    OP_ARITMETICO = "OP_ARITMETICO"  # +, -, *, /
    OP_RELACIONAL = "OP_RELACIONAL"  # >, <, ==, !=

    # Símbolos
    ASIGNACION = "ASIGNACION"  # =
    DOS_PUNTOS = "DOS_PUNTOS"  # :
    PUNTO = "PUNTO"  # .
    COMA = "COMA"  # ,
    PAREN_IZQ = "PAREN_IZQ"  # (
    PAREN_DER = "PAREN_DER"  # )

    # Especiales
    CADENA = "CADENA"
    NUMERO = "NUMERO"
    ESPACIO = "ESPACIO"
    NUEVA_LINEA = "NUEVA_LINEA"
    ERROR = "ERROR"
    EOF = "EOF"  # Fin de archivo

    def __init__(self, nombre, patron):
        self.nombre = nombre
        self.patron = patron