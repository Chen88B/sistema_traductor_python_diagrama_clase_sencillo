from traductor.symbol import Symbol
class VariableSymbol(Symbol):
    """Representa una variable (x, y, self.propiedad)"""
    def __init__(self, name, tipo):
        super().__init__(name, tipo)