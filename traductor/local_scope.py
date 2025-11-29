from traductor.base_scope import BaseScope
class LocalScope(BaseScope):
    """Para bloques como IF, WHILE, FOR"""
    def __init__(self, parent_scope):
        super().__init__(parent_scope)

    def get_scope_name(self):
        return "local"