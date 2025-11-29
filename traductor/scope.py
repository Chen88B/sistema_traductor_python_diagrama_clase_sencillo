from abc import ABC, abstractmethod

class Scope(ABC):
    @abstractmethod
    def get_scope_name(self): pass

    @abstractmethod
    def get_enclosing_scope(self): pass

    @abstractmethod
    def define(self, sym): pass

    @abstractmethod
    def resolve(self, name): pass