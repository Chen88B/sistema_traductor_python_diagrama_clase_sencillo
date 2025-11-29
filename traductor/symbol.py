class Symbol:
    def __init__(self, name, tipo=None):
        self.name = name
        self.type = tipo  # Instancia de Type
        self.scope = None # Scope donde está definido

    def get_name(self):
        return self.name

    def __str__(self):
        if self.type:
            return f"<{self.name}:{self.type.get_name()}>"
        return self.name

    def __repr__(self):
        return self.__str__()