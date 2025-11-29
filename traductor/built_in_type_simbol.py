from symbol import Symbol
from type import Type
class BuiltInTypeSymbol(Symbol, Type):
    """Tipos nativos: int, str, void, float"""
    def __init__(self, name):
        super().__init__(name)

    def get_name(self):
        return self.name