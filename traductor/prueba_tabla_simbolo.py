import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from traductor.global_scope import GlobalScope
from traductor.built_in_type_simbol import BuiltInTypeSymbol
from variable_simbolo import VariableSymbol
from traductor.clase_symbol import ClaseSymbol
from traductor.method_symbol import MethodSymbol


def main():
    print("==== INICIO DE LA SIMULACIÓN (Versión Python) ====")

    # 1. Ámbito Global
    current_scope = GlobalScope()
    print(f"-> Entrando a GlobalScope. current_scope es: {current_scope.get_scope_name()}")

    # Definir tipos básicos
    t_int = BuiltInTypeSymbol("int")
    t_void = BuiltInTypeSymbol("void")
    current_scope.define(t_int)
    current_scope.define(t_void)
    print("   - Definidos TIPO: int, void")

    # 2. Definición de 'class A'
    # La clase se define en el scope actual (Global)
    clase_A = ClaseSymbol("A", current_scope)
    current_scope.define(clase_A)

    # Entramos a A
    current_scope = clase_A
    print(f"  -> Entrando a Class A. current_scope es: {current_scope.get_scope_name()}")

    # int x;
    current_scope.define(VariableSymbol("x", t_int))
    print("     - Definiendo miembro 'x' en Class A")

    # 3. Definición de 'class B' (anidada en A)
    clase_B = ClaseSymbol("B", current_scope)
    current_scope.define(clase_B)  # B es miembro de A

    current_scope = clase_B  # Entrar a B
    print(f"    -> Entrando a Class B. current_scope es: {current_scope.get_scope_name()}")

    # int y;
    current_scope.define(VariableSymbol("y", t_int))
    print("       - Definiendo miembro 'y' en Class B")

    # Salir de B -> Volver a A
    current_scope = current_scope.get_enclosing_scope()
    print(f"    <- Saliendo de B. current_scope es: {current_scope.get_scope_name()}")

    # Variable b de tipo B dentro de A
    current_scope.define(VariableSymbol("b", clase_B))
    print("     - Definiendo variable 'b' de tipo B en Class A")

    # Salir de A -> Volver a Global
    current_scope = current_scope.get_enclosing_scope()
    print(f"  <- Saliendo de A. current_scope es: {current_scope.get_scope_name()}")

    # Variable 'a' de tipo A en Global
    current_scope.define(VariableSymbol("a", clase_A))
    print("   - Definiendo variable 'a' de tipo A en Global")

    # 5. Definición de método 'void f()'
    metodo_f = MethodSymbol("f", current_scope)
    current_scope.define(metodo_f)

    current_scope = metodo_f  # Entrar a f
    print(f"  -> Entrando a Method f. current_scope es: {current_scope.get_scope_name()}")

    # class D local a f
    clase_D = ClaseSymbol("D", current_scope)
    current_scope.define(clase_D)

    current_scope = clase_D  # Entrar a D
    print(f"    -> Entrando a Class D. current_scope es: {current_scope.get_scope_name()}")
    current_scope.define(VariableSymbol("i", t_int))

    current_scope = current_scope.get_enclosing_scope()  # Salir de D -> f

    # Variable d de tipo D en f
    current_scope.define(VariableSymbol("d", clase_D))
    print("     - Definiendo variable 'd' de tipo D en Method f")

    # --- 7. SIMULACIÓN: d.i = a.b.y ---
    print("\n--- Simulación de 'd.i = a.b.y' ---")

    # Lado Izquierdo: d.i
    print("Resolviendo 'd'...")
    var_d = current_scope.resolve("d")  # Busca en f, luego en Global

    if var_d:
        # var_d.type es clase_D
        clase_d_simbolo = var_d.type
        print(f"Encontrado 'd' de tipo {clase_d_simbolo.get_name()}. Buscando miembro 'i'...")

        var_i = clase_d_simbolo.resolve_member("i")  # Busca SOLO en D
        if var_i:
            print(f"✅ Lado Izquierdo OK: d.i encontrado (tipo {var_i.type.get_name()})")
        else:
            print("❌ Error: 'i' no existe en D")
    else:
        print("❌ Error: 'd' no existe")

    # Lado Derecho: a.b.y
    print("\nResolviendo 'a'...")
    var_a = current_scope.resolve("a")  # Busca en f (no), Global (sí)

    if var_a:
        print(f"Encontrado 'a' de tipo {var_a.type.get_name()}. Buscando 'b'...")
        clase_a_simbolo = var_a.type

        var_b = clase_a_simbolo.resolve_member("b")
        if var_b:
            print(f"Encontrado 'b' de tipo {var_b.type.get_name()}. Buscando 'y'...")
            clase_b_simbolo = var_b.type

            var_y = clase_b_simbolo.resolve_member("y")
            if var_y:
                print(f"✅ Lado Derecho OK: a.b.y encontrado (tipo {var_y.type.get_name()})")
            else:
                print("❌ Error: 'y' no existe en B")
        else:
            print("❌ Error: 'b' no existe en A")
    else:
        print("❌ Error: 'a' no existe")

    print("\n==== SIMULACIÓN TERMINADA ====")


if __name__ == "__main__":
    main()