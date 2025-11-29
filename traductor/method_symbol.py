from symbol import Symbol
from traductor.base_scope import BaseScope

class MethodSymbol(Symbol, BaseScope):
    def __init__(self, name, enclosing_scope):
        Symbol.__init__(self, name)
        BaseScope.__init__(self, enclosing_scope)

    def get_scope_name(self):
        return f"method {self.name}"

    def definir_argumento(self, symbol):
        self.define(symbol)