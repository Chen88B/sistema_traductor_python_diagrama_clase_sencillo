class GeneradorUML:
    def __init__(self):
        self.codigo = ""

    def generar(self, parser):
        """
        Recibe la instancia del Parser ya ejecutada y convierte
        sus datos recolectados en sintaxis PlantUML.
        """
        self.codigo = "@startuml\n"

        # --- CONFIGURACIÓN VISUAL ---
        self.codigo += "skinparam classAttributeIconSize 0\n"
        self.codigo += "skinparam monochrome true\n"
        self.codigo += "skinparam shadowing false\n\n"

        # 1. DIBUJAR CLASES
        for nombre_clase in parser.clases:
            self.codigo += f"class {nombre_clase} {{\n"

            # A) Atributos (Formato: nombre : tipo)
            lista_attrs = parser.atributos.get(nombre_clase, [])
            for attr in lista_attrs:
                # attr ya viene como "nombre : tipo" desde el parser
                self.codigo += f"  + {attr}\n"

            # Separador visual entre atributos y métodos
            self.codigo += "  --\n"

            # B) Métodos
            lista_mets = parser.metodos.get(nombre_clase, [])
            for met in lista_mets:
                self.codigo += f"  + {met}()\n"

            self.codigo += "}\n\n"

        # 2. DIBUJAR RELACIONES
        # parser.relaciones es una lista de tuplas: (Origen, Destino, Tipo)
        for origen, destino, tipo in parser.relaciones:
            flecha = "-->"  # Por defecto (Asociación)

            # Lógica para elegir la flecha correcta según UML
            if tipo == "Herencia":
                # En UML: Padre <|-- Hijo
                # Tu parser guarda: (Hijo, Padre, "Herencia")
                # Por tanto, invertimos el orden para dibujarlo bien
                self.codigo += f"{destino} <|-- {origen}\n"
                continue

            elif tipo == "Composicion":
                flecha = "*--"  # Rombo relleno (Fuerte)

            elif tipo == "Agregacion":
                flecha = "o--"  # Rombo vacío (Débil)

            elif tipo == "Asociacion":
                flecha = "-->"  # Flecha simple

            # Escribir la línea: Auto *-- Motor : Composicion
            self.codigo += f"{origen} {flecha} {destino} : {tipo}\n"

        self.codigo += "@enduml"
        return self.codigo

    def guardar_archivo(self, ruta_archivo="diagrama.puml"):
        """Guarda el texto generado en un archivo físico"""
        try:
            with open(ruta_archivo, "w", encoding="utf-8") as f:
                f.write(self.codigo)
            print(f" Archivo PlantUML generado exitosamente: {ruta_archivo}")
            return True
        except Exception as e:
            print(f" Error guardando archivo UML: {e}")
            return False