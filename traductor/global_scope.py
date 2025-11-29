from traductor.base_scope import BaseScope
class GlobalScope(BaseScope):
    def __init__(self):
        super().__init__(None) # Global no tiene padre

    def get_scope_name(self):
        return "global"