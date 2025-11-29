from symbol import Symbol
from type import Type
from traductor.base_scope import BaseScope


class ClaseSymbol(Symbol, BaseScope, Type):
    """
    Representa una Clase (ej: class Auto).
    Es un Símbolo (porque es un Tipo) y es un Scope (porque tiene atributos).
    """

    def __init__(self, name, enclosing_scope):
        Symbol.__init__(self, name)  # Init de Symbol
        BaseScope.__init__(self, enclosing_scope)  # Init de BaseScope (Scope)

    def get_scope_name(self):
        return f"class {self.name}"

    def get_name(self):
        return self.name

    # Sobreescribimos resolve para manejar la búsqueda de miembros
    # (Hereda la lógica de BaseScope, así que funciona igual)

    def resolve_member(self, name):
        """Busca solo dentro de la clase (para acceso con punto: obj.miembro)"""
        return self.members.get(name)