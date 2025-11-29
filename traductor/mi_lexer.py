from traductor.lexical_exception import LexicalException
import re
from tipo_token import TipoToken
from mi_token import Token

class Lexer:
    """Clase que actua como traductor de nuestro traductor"""
    def __init__(self):
        self.tipos = [
            # Palabras clave
            TipoToken(TipoToken.CLASS, r"class\b"),
            TipoToken(TipoToken.DEF, r"def\b"),
            TipoToken(TipoToken.SELF, r"self\b"),
            TipoToken(TipoToken.IF, r"if\b"),
            TipoToken(TipoToken.ELSE, r"else\b"),
            TipoToken(TipoToken.WHILE, r"while\b"),
            TipoToken(TipoToken.FOR, r"for\b"),
            TipoToken(TipoToken.IN, r"in\b"),

            # Identificadores y Literales
            TipoToken(TipoToken.IDENTIFICADOR, r"[A-Za-z_][A-Za-z0-9_]*"),
            TipoToken(TipoToken.NUMERO, r"\d+"),
            TipoToken(TipoToken.CADENA, r"\".*?\"|\'.*?\'"),

            # Operadores Relacionales (Comparación): >, <, >=, <=, ==, !=
            TipoToken(TipoToken.OP_RELACIONAL, r"==|!=|<=|>=|<|>"),
            # Operadores Aritméticos: +, -, *, /
            TipoToken(TipoToken.OP_ARITMETICO, r"[+\-*/]"),

            # Símbolos
            TipoToken(TipoToken.ASIGNACION, r"="),
            TipoToken(TipoToken.DOS_PUNTOS, r":"),
            TipoToken(TipoToken.PUNTO, r"\."),
            TipoToken(TipoToken.COMA, r","),
            TipoToken(TipoToken.PAREN_IZQ, r"\("),
            TipoToken(TipoToken.PAREN_DER, r"\)"),

            # Ignorables
            TipoToken(TipoToken.NUEVA_LINEA, r"\n"),
            TipoToken(TipoToken.ESPACIO, r"[ \t]+"),

            # CATCH-ALL: Cualquier cosa que no sea lo anterior es un error
            TipoToken(TipoToken.ERROR, r".")
        ]

    def analizar(self, codigo):
        tokens = []
        # Construimos la expresión regular combinada
        patron_general = "|".join([f"(?P<{t.nombre}>{t.patron})" for t in self.tipos])
        regex = re.compile(patron_general)

        pos = 0
        while pos < len(codigo):
            match = regex.match(codigo, pos)

            if match:
                nombre_tipo = match.lastgroup
                lexema = match.group(nombre_tipo)

                # Si el regex coincidió con el grupo "ERROR", lanzamos la excepción
                if nombre_tipo == "ERROR":
                    raise LexicalException(lexema)

                # Ignoramos espacios, pero guardamostodo lo demás (incluido NUEVA_LINEA)
                if nombre_tipo != "ESPACIO":
                    # Buscamos el objeto TipoToken correspondiente
                    tipo_obj = next(t for t in self.tipos if t.nombre == nombre_tipo)
                    tokens.append(Token(lexema, tipo_obj))

                pos = match.end()
            else:
                # Si por alguna razón el regex no coincide con nada (ni siquiera con el punto)
                # Avanzamos manual y lanzamos error
                char_invalido = codigo[pos]
                raise LexicalException(char_invalido)

        # Agregamos EOF al final para facilitar al parser
        eof_tipo = TipoToken("EOF", "")
        tokens.append(Token("", eof_tipo))

        return tokens
