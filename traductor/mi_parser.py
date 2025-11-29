from traductor.tipo_token import TipoToken
from traductor.syntax_exception import SyntaxException
from traductor.global_scope import GlobalScope
from traductor.built_in_type_simbol import BuiltInTypeSymbol
from traductor.variable_simbolo import VariableSymbol
from traductor.clase_symbol import ClaseSymbol
from traductor.method_symbol import MethodSymbol

class Parser:
    """
    Parser Híbrido:
    1. Analiza la sintaxis.
    2. Construye la estructura para el Diagrama UML (Clases y Relaciones).
    3. Construye la Tabla de Símbolos Semántica (Scopes y Tipos).
    """

    def __init__(self, tokens):
        self.tokens = tokens
        self.indice = 0
        self.ex = None

        # --- ESTRUCTURAS PARA EL GENERADOR UML ---
        self.clases = []  # Lista de nombres de clases
        self.atributos = {}  # Diccionario {Clase: [atributos_visuales]}
        self.metodos = {}  # Diccionario {Clase: [nombres_metodos]}
        self.relaciones = []  # Lista de tuplas (Origen, Destino, Tipo)

        self.params_actuales = []  # Auxiliar para detectar Agregación

        # --- ESTRUCTURAS PARA LA TABLA DE SÍMBOLOS ---
        self.global_scope = GlobalScope()

        # Definir tipos primitivos base
        self.global_scope.define(BuiltInTypeSymbol("int"))
        self.global_scope.define(BuiltInTypeSymbol("str"))
        self.global_scope.define(BuiltInTypeSymbol("float"))
        self.global_scope.define(BuiltInTypeSymbol("bool"))
        self.global_scope.define(BuiltInTypeSymbol("void"))
        self.global_scope.define(BuiltInTypeSymbol("Any"))

        # Puntero al ámbito actual (inicia en Global)
        self.current_scope = self.global_scope

    def analizar(self):
        """Metodo principal"""
        # Reiniciar todas las estructuras
        self.clases = []
        self.atributos = {}
        self.metodos = {}
        self.relaciones = []
        self.current_scope = self.global_scope
        self.indice = 0

        while self.indice < len(self.tokens):
            # Ignorar líneas vacías globales
            if self.current(TipoToken.NUEVA_LINEA):
                self.indice += 1
                continue

            # Buscar clases
            if self.Clase():
                continue

            # Si hay tokens sueltos (imports, etc), avanzar
            self.indice += 1

        print(f"Análisis completado. Clases detectadas: {self.clases}")
        return True


    #  ANÁLISIS DE CLASES (Detecta Herencia)
    def Clase(self):
        inicio = self.indice

        # Si encontramos 'class', nos comprometemos a analizar una clase
        if self.match(TipoToken.CLASS):
            try:
                # 1. Tiene que haber un nombre
                nombre = self.match_id()
            except SyntaxException:
                # Si hay 'class' pero no hay nombre, es un error fatal
                raise SyntaxException("Se esperaba un nombre de clase después de 'class'")

            self.clases.append(nombre)
            self.atributos[nombre] = []
            self.metodos[nombre] = []

            # (Detectar herencia aquí...)
            if self.current(TipoToken.PAREN_IZQ):
                self.match(TipoToken.PAREN_IZQ)
                if self.current(TipoToken.IDENTIFICADOR):
                    padre = self.match_id()
                    self.relaciones.append((nombre, padre, "Herencia"))
                self.match(TipoToken.PAREN_DER)

            # --- TABLA DE SÍMBOLOS ---
            clase_sym = ClaseSymbol(nombre, self.current_scope)
            self.current_scope.define(clase_sym)
            scope_anterior = self.current_scope
            self.current_scope = clase_sym

            # Antes hacíamos: if not match: revert return False.
            # AHORA: Si falta el ':', lanzamos error.
            if not self.match(TipoToken.DOS_PUNTOS):
                # NO hacemos revert. El usuario ya escribió 'class Nombre', TIENE que poner ':'
                raise SyntaxException(f"Error de sintaxis en clase '{nombre}': Se esperaban dos puntos ':' al final de la declaración.")

            if self.current(TipoToken.NUEVA_LINEA): self.indice += 1

            self.CuerpoClase(nombre)

            self.current_scope = scope_anterior
            return True

        # Si no empieza con 'class', entonces sí retornamos False suavemente
        self.revert(inicio)
        return False

    def CuerpoClase(self, clase):
        while self.indice < len(self.tokens):
            if self.current(TipoToken.CLASS): break  # Fin de clase
            if self.current(TipoToken.NUEVA_LINEA):
                self.indice += 1;
                continue

            if self.Metodo(clase): continue
            if self.Statement(): continue

            # Avanzar si no se reconoce (para robustez)
            break

    #  ANÁLISIS DE MÉTODOS (Detecta Asociación)
    def Metodo(self, clase):
        inicio = self.indice

        # 1. Chequeo suave: Si no es DEF, nos vamos sin hacer ruido
        if not self.match(TipoToken.DEF):
            return False

        # 2. Nombre del metodo
        try:
            nombre_metodo = self.match_id()
        except SyntaxException:
            raise SyntaxException("Se esperaba un nombre de identificador después de 'def'.")

        self.metodos[clase].append(nombre_metodo)

        # --- TABLA DE SÍMBOLOS ---
        metodo_sym = MethodSymbol(nombre_metodo, self.current_scope)
        self.current_scope.define(metodo_sym)
        scope_anterior = self.current_scope
        self.current_scope = metodo_sym
        self.params_actuales = []

        # 3. Paréntesis de apertura
        if not self.match(TipoToken.PAREN_IZQ):
            raise SyntaxException(f"En método '{nombre_metodo}': Se esperaba '(' después del nombre.")

        # --- LECTURA DE PARÁMETROS ---
        while self.indice < len(self.tokens):
            # Salida exitosa del bucle
            if self.current(TipoToken.PAREN_DER):
                break

            # Error fatal: Fin de línea o archivo sin cerrar paréntesis
            if self.current(TipoToken.NUEVA_LINEA) or self.current(TipoToken.EOF):
                raise SyntaxException(f"En método '{nombre_metodo}': Falta el paréntesis de cierre ')'.")

            if self.current(TipoToken.IDENTIFICADOR) or self.current(TipoToken.SELF):
                nombre_param = self.tokens[self.indice].lexema
                self.indice += 1

                if nombre_param != "self":
                    self.params_actuales.append(nombre_param)
                    tipo_param = "Any"

                    # Detección estricta de asociación
                    if self.match(TipoToken.DOS_PUNTOS):
                        if self.current(TipoToken.IDENTIFICADOR):
                            tipo_param = self.tokens[self.indice].lexema
                            self.indice += 1
                            if tipo_param not in ["int", "str", "float", "bool", "list", "Any"]:
                                self.relaciones.append((clase, tipo_param, "Asociacion"))
                        else:
                            # Si puso ':' debe poner un tipo
                            raise SyntaxException(
                                f"En método '{nombre_metodo}', parámetro '{nombre_param}': Se esperaba un tipo después de ':'.")

                    tipo_sym = self.current_scope.resolve(tipo_param)
                    if not tipo_sym: tipo_sym = BuiltInTypeSymbol(tipo_param)
                    self.current_scope.define(VariableSymbol(nombre_param, tipo_sym))

            if self.match(TipoToken.COMA):
                continue

            # Si hay algo que no es coma ni paréntesis de cierre, es basura
            if not self.current(TipoToken.PAREN_DER):
                raise SyntaxException(
                    f"En método '{nombre_metodo}': Símbolo inesperado '{self.tokens[self.indice].lexema}' en los parámetros.")

        # 4. Paréntesis de cierre
        if not self.match(TipoToken.PAREN_DER):
            raise SyntaxException(f"En método '{nombre_metodo}': Se esperaba ')' al final de los parámetros.")

        # 5. Dos puntos finales
        if not self.match(TipoToken.DOS_PUNTOS):
            raise SyntaxException(f"En método '{nombre_metodo}': Se esperaba ':' al final de la definición.")

        if self.current(TipoToken.NUEVA_LINEA): self.indice += 1

        self.CuerpoMetodo(clase, nombre_metodo)

        self.current_scope = scope_anterior
        return True

    def CuerpoMetodo(self, clase, metodo):
        while self.indice < len(self.tokens):
            if self.current(TipoToken.DEF) or self.current(TipoToken.CLASS): break
            if self.current(TipoToken.NUEVA_LINEA):
                self.indice += 1;
                continue

            if self.Atributo(clase): continue
            if self.Statement(): continue
            self.indice += 1


    #  ANÁLISIS DE ATRIBUTOS (Detecta Composición y Agregación)
    def Atributo(self, clase):
        inicio = self.indice

        # Chequeo suave inicial
        if not (self.match(TipoToken.SELF) and self.match(TipoToken.PUNTO)):
            self.revert(inicio)
            return False

        # Si llegamos aquí, vimos "self.", así que esperamos un ID
        try:
            nombre_attr = self.match_id()
        except SyntaxException:
            raise SyntaxException("Se esperaba un identificador de atributo después de 'self.'.")

        # 3. Asignación obligatoria para detectar tipo
        if self.match(TipoToken.ASIGNACION):

            tipo_inferido = "Any"

            # --- LÓGICA UML (RECUPERADA) ---

            # A) COMPOSICIÓN: self.motor = Motor()
            if self.current(TipoToken.IDENTIFICADOR):
                posible_clase = self.tokens[self.indice].lexema
                siguiente = self.indice + 1

                # Lookahead para ver si hay paréntesis de constructor
                if siguiente < len(self.tokens) and self.tokens[siguiente].tipo.nombre == TipoToken.PAREN_IZQ:
                    tipo_inferido = posible_clase
                    self.relaciones.append((clase, posible_clase, "Composicion"))

                    # Consumir hasta cerrar paréntesis del constructor
                    self.indice += 2  # ID y (
                    while self.indice < len(self.tokens) and not self.match(TipoToken.PAREN_DER):
                        self.indice += 1

                    self._registrar_atributo(clase, nombre_attr, tipo_inferido)
                    return True

            # B) AGREGACIÓN: self.rueda = parametro_externo
            if self.current(TipoToken.IDENTIFICADOR):
                valor = self.tokens[self.indice].lexema
                if valor in self.params_actuales:
                    tipo_inferido = valor.capitalize()
                    self.relaciones.append((clase, tipo_inferido, "Agregacion"))

                    self.indice += 1
                    self._registrar_atributo(clase, nombre_attr, tipo_inferido)
                    return True

            # C) Tipos Básicos
            if self.current(TipoToken.NUMERO):
                tipo_inferido = "int" if "." not in self.tokens[self.indice].lexema else "float"
                self.indice += 1
            elif self.current(TipoToken.CADENA):
                tipo_inferido = "str"
                self.indice += 1
            elif self.current(TipoToken.IDENTIFICADOR):
                self.indice += 1  # Variable local simple

            # Guardar atributo
            self._registrar_atributo(clase, nombre_attr, tipo_inferido)

            # Consumir resto de la línea
            while self.indice < len(self.tokens):
                if self.current(TipoToken.NUEVA_LINEA): break
                self.indice += 1
            return True

        # Si vimos "self.algo" pero no "=", asumimos que no es definición de atributo
        self.revert(inicio)
        return False

    def _registrar_atributo(self, clase, nombre, tipo):
        """Helper para guardar en Tabla y en Lista Visual"""
        # 1. Tabla de Símbolos
        tipo_sym = self.current_scope.resolve(tipo)
        if not tipo_sym: tipo_sym = BuiltInTypeSymbol(tipo)
        var_sym = VariableSymbol(f"self.{nombre}", tipo_sym)
        self.current_scope.define(var_sym)

        # 2. Lista Visual (UML)
        attr_str = f"{nombre} : {tipo}"
        if attr_str not in self.atributos[clase]:
            self.atributos[clase].append(attr_str)


    #  CONTROL FLOW (Statements)
    def Statement(self):
        if self.IF_statement(): return True
        if self.match(TipoToken.ELSE): return True
        if self.match(TipoToken.ELIF): return True
        if self.While_statement(): return True
        if self.For_statement(): return True
        return False

    def IF_statement(self):
        inicio = self.indice
        # Chequeo suave
        if not self.match(TipoToken.IF): return False


        self.ExpresionSimple()

        if not self.match(TipoToken.DOS_PUNTOS):
            raise SyntaxException("Error de sintaxis en 'if': Se esperaban dos puntos ':' al final de la condición.")
        return True

    def While_statement(self):
        inicio = self.indice
        if not self.match(TipoToken.WHILE): return False

        self.ExpresionSimple()

        if not self.match(TipoToken.DOS_PUNTOS):
            raise SyntaxException("Error de sintaxis en 'while': Se esperaban dos puntos ':' al final de la condición.")
        return True

    def For_statement(self):
        inicio = self.indice
        if not self.match(TipoToken.FOR): return False

        if not self.current(TipoToken.IDENTIFICADOR):
            raise SyntaxException("Error en 'for': Se esperaba un nombre de variable después de 'for'.")
        self.indice += 1

        # Validar estructura "for x IN y" o asignación
        es_in = False
        if self.current(TipoToken.IN):
            self.indice += 1
            es_in = True
        elif self.match(TipoToken.ASIGNACION):
            es_in = False
        else:
            raise SyntaxException("Error en 'for': Se esperaba 'in' o '='.")

        # Consumir expresión hasta :
        while self.indice < len(self.tokens) and not self.match(TipoToken.DOS_PUNTOS):
            # Seguridad: si llegamos a nueva línea sin ver ':', es error
            if self.current(TipoToken.NUEVA_LINEA):
                raise SyntaxException("Error en 'for': Se esperaban dos puntos ':' antes del salto de línea.")
            self.indice += 1

        return True

    def ExpresionSimple(self):
        while self.indice < len(self.tokens):
            if self.current(TipoToken.DOS_PUNTOS) or self.current(TipoToken.NUEVA_LINEA): break
            self.indice += 1

    # --- UTILIDADES ---
    def match(self, nombre_tipo):
        if self.current(nombre_tipo):
            self.indice += 1;
            return True
        return False

    def match_id(self):
        if self.current(TipoToken.IDENTIFICADOR):
            lex = self.tokens[self.indice].lexema
            self.indice += 1;
            return lex
        raise SyntaxException("Se esperaba un identificador")

    def current(self, nombre_tipo):
        if self.indice >= len(self.tokens): return False
        return self.tokens[self.indice].tipo.nombre == nombre_tipo

    def revert(self, pos):
        self.indice = pos
        self.ex = None