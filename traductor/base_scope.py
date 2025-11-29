from scope import Scope
class BaseScope(Scope):
    def __init__(self, enclosing_scope):
        self.enclosing_scope = enclosing_scope  # El ámbito padre
        self.members = {}  # Diccionario de símbolos {nombre: Simbolo}

    def get_enclosing_scope(self):
        return self.enclosing_scope

    def define(self, sym):
        # Guardamos el símbolo en este ámbito
        self.members[sym.name] = sym
        sym.scope = self  # Referencia cruzada

    def resolve(self, name):
        # 1. Buscar en el ámbito actual
        symbol = self.members.get(name)
        if symbol:
            return symbol

        # 2. Si no está, buscar en el ámbito padre (recursividad)
        if self.enclosing_scope:
            return self.enclosing_scope.resolve(name)

        return None

    def __str__(self):
        return f"{self.get_scope_name()}: {list(self.members.keys())}"