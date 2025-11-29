import sys
import os

# Configuración de rutas
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from traductor.mi_lexer import Lexer
from traductor.lexical_exception import LexicalException
from traductor.mi_parser import Parser
from traductor.syntax_exception import SyntaxException
from traductor.generador_uml import GeneradorUML

# ---  Importamos la librería para generar la imagen ---
try:
    from plantuml import PlantUML
except ImportError:
    print(" Advertencia: La librería 'plantuml' no está instalada.")
    print("   Para generar la imagen PNG, ejecuta: pip install plantuml")
    PlantUML = None


def ejecutar_traductor(ruta_entrada):
    print(f"========================================")
    print(f"   TRADUCTOR PYTHON -> DIAGRAMA VISUAL")
    print(f"========================================\n")

    # 1. LEER ARCHIVO
    try:
        with open(ruta_entrada, "r", encoding="utf-8") as f:
            codigo_fuente = f.read()
    except FileNotFoundError:
        print(f" Error: No se encontró el archivo '{ruta_entrada}'")
        return

    # 2. LEXER
    print(" Fase 1: Análisis Léxico...")
    try:
        lexer = Lexer()
        tokens = lexer.analizar(codigo_fuente)
        print(f"  Lexer finalizado ({len(tokens)} tokens).")
    except LexicalException as e:
        print(f"   Error Léxico: {e}")
        return

    # 3. PARSER
    print("\n Fase 2: Análisis Sintáctico y Semántico...")
    try:
        parser = Parser(tokens)
        exito = parser.analizar()

        if exito:
            print("    Análisis completado.")

            # 4. GENERACIÓN DE CÓDIGO INTERMEDIO (.puml)
            print("\n Fase 3: Generando archivo PlantUML...")
            generador = GeneradorUML()
            codigo_puml = generador.generar(parser)

            nombre_puml = "diagrama_final.puml"
            if generador.guardar_archivo(nombre_puml):
                print(f"   Archivo de texto generado: {nombre_puml}")

                # 5. --- NUEVO: CONVERSIÓN A IMAGEN (.png) ---
                if PlantUML:
                    print("\n Fase 4: Renderizando Imagen (PNG)...")
                    try:
                        # Usamos el servidor público para convertirlo
                        servidor = PlantUML(url='http://www.plantuml.com/plantuml/img/')

                        # processes_file toma el .puml y crea un .png con el mismo nombre
                        servidor.processes_file(nombre_puml)

                        print(f"   ¡ÉXITO TOTAL! Imagen generada: diagrama_final.png")
                        print(f"    Abre la imagen para ver tus clases y relaciones.")

                    except Exception as e:
                        print(f"    No se pudo generar la imagen (Error de red o librería): {e}")
                        print("   (Pero el archivo .puml sí se guardó correctamente)")
                else:
                    print("\n    Saltando generación de imagen (Librería no instalada).")

        else:
            print("    Hubo errores lógicos en el análisis.")

    except SyntaxException as e:
        print(f"   Error de Sintaxis: {e}")


if __name__ == "__main__":
    # Ruta de tu archivo de prueba
    archivo = r"Codigo python para relaciones.txt"
    ejecutar_traductor(archivo)