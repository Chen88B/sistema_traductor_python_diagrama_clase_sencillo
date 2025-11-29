import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import os
import sys

# Configuración de rutas
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Importaciones de TU proyecto
from traductor.mi_lexer import Lexer
from traductor.lexical_exception import LexicalException
from traductor.mi_parser import Parser
from traductor.syntax_exception import SyntaxException
from traductor.generador_uml import GeneradorUML
from traductor.scope import Scope

try:
    from plantuml import PlantUML
except ImportError:
    PlantUML = None


class TraductorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Traductor Python a UML - IDE")
        self.root.geometry("1200x800")

        # --- ESTILOS ---
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", font=('Consolas', 10), rowheight=25)
        style.configure("TButton", font=('Segoe UI', 10, 'bold'))

        # --- LAYOUT PRINCIPAL ---
        # Dividimos la pantalla en: Arriba (Botones), Centro (Editor + Resultados), Abajo (Log Errores)

        # 1. BARRA SUPERIOR (BOTONES)
        frame_top = tk.Frame(root, bg="#eee", padx=10, pady=10)
        frame_top.pack(fill=tk.X)

        btn_cargar = ttk.Button(frame_top, text=" Cargar Archivo", command=self.cargar_archivo)
        btn_cargar.pack(side=tk.LEFT, padx=5)

        btn_generar = ttk.Button(frame_top, text=" GENERAR UML", command=self.ejecutar_analisis)
        btn_generar.pack(side=tk.LEFT, padx=5)

        self.lbl_status = tk.Label(frame_top, text="Listo", fg="gray", bg="#eee")
        self.lbl_status.pack(side=tk.LEFT, padx=20)

        # 2. PANELES CENTRALES (SPLIT VIEW)
        paned_window = ttk.PanedWindow(root, orient=tk.HORIZONTAL)
        paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # --- IZQUIERDA: EDITOR DE CÓDIGO ---
        frame_editor = ttk.LabelFrame(paned_window, text="Código Fuente (Python)")
        paned_window.add(frame_editor, weight=1)

        self.txt_codigo = tk.Text(frame_editor, font=("Consolas", 11), undo=True)
        self.txt_codigo.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # --- DERECHA: RESULTADOS (PESTAÑAS) ---
        self.notebook = ttk.Notebook(paned_window)
        paned_window.add(self.notebook, weight=2)

        # Pestaña 1: Tokens
        self.tab_tokens = tk.Frame(self.notebook)
        self.notebook.add(self.tab_tokens, text=" Tokens")
        self.tree_tokens = self.crear_treeview(self.tab_tokens, ["Tipo", "Lexema"])

        # Pestaña 2: Tabla de Símbolos (Jerarquía)
        self.tab_simbolos = tk.Frame(self.notebook)
        self.notebook.add(self.tab_simbolos, text=" Tabla Símbolos")
        self.tree_simbolos = self.crear_treeview(self.tab_simbolos, ["Símbolo", "Tipo", "Categoría"])

        # Pestaña 3: Estructura Parser (Clases/Métodos)
        self.tab_parser = tk.Frame(self.notebook)
        self.notebook.add(self.tab_parser, text=" Parser (UML)")
        self.tree_parser = self.crear_treeview(self.tab_parser, ["Clase", "Contenido"])

        # Pestaña 4: Diagrama Visual
        self.tab_imagen = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.tab_imagen, text=" Diagrama Visual")
        self.lbl_imagen = tk.Label(self.tab_imagen, bg="white", text="Aquí aparecerá el diagrama")
        self.lbl_imagen.pack(expand=True)

        # 3. PANEL INFERIOR (CONSOLA DE ERRORES)
        frame_bottom = ttk.LabelFrame(root, text="Consola / Errores")
        frame_bottom.pack(fill=tk.X, padx=10, pady=5, side=tk.BOTTOM)

        self.txt_log = tk.Text(frame_bottom, height=6, bg="#f0f0f0", fg="black", font=("Consolas", 10))
        self.txt_log.pack(fill=tk.X, padx=5, pady=5)
        # Tags para colores
        self.txt_log.tag_config("error", foreground="red")
        self.txt_log.tag_config("success", foreground="green")
        self.txt_log.tag_config("info", foreground="blue")

    def crear_treeview(self, parent, columns):
        """Ayudante para crear tablas"""
        tree = ttk.Treeview(parent, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        scroll = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        return tree

    def log(self, mensaje, tipo="info"):
        self.txt_log.insert(tk.END, f">> {mensaje}\n", tipo)
        self.txt_log.see(tk.END)

    def limpiar_datos(self):
        self.txt_log.delete("1.0", tk.END)
        self.limpiar_tree(self.tree_tokens)
        self.limpiar_tree(self.tree_simbolos)
        self.limpiar_tree(self.tree_parser)
        self.lbl_imagen.config(image='', text="Generando...")

    def limpiar_tree(self, tree):
        for item in tree.get_children():
            tree.delete(item)

    # --- FUNCIONES DE ACCIÓN ---

    def cargar_archivo(self):
        ruta = filedialog.askopenfilename(filetypes=[("Archivos de Texto", "*.txt"), ("Python Files", "*.py")])
        if ruta:
            with open(ruta, "r", encoding="utf-8") as f:
                contenido = f.read()
                self.txt_codigo.delete("1.0", tk.END)
                self.txt_codigo.insert("1.0", contenido)
            self.log(f"Archivo cargado: {os.path.basename(ruta)}")

    def ejecutar_analisis(self):
        self.limpiar_datos()
        codigo = self.txt_codigo.get("1.0", tk.END).strip()

        if not codigo:
            messagebox.showwarning("Aviso", "El editor de código está vacío.")
            return

        self.log("Iniciando análisis...", "info")
        self.lbl_status.config(text="Procesando...", fg="blue")
        self.root.update()

        # 1. LEXER
        try:
            lexer = Lexer()
            tokens = lexer.analizar(codigo)
            self.log(f"Lexer: {len(tokens)} tokens generados.", "success")

            # Llenar tabla de tokens
            for t in tokens:
                if t.tipo.nombre != "EOF":
                    self.tree_tokens.insert("", tk.END, values=(t.tipo.nombre, t.lexema))

        except LexicalException as e:
            self.log(f"Error Léxico: {e}", "error")
            messagebox.showerror("Error Léxico", str(e))
            self.lbl_status.config(text="Error", fg="red")
            return

        # 2. PARSER
        try:
            parser = Parser(tokens)
            exito = parser.analizar()

            if exito:
                self.log("Parser: Sintaxis correcta.", "success")

                # A) Mostrar Estructura UML (Clases/Métodos)
                self.llenar_arbol_parser(parser)

                # B) Mostrar Tabla de Símbolos (Jerárquica)
                self.llenar_arbol_simbolos(parser.global_scope)

                # 3. GENERADOR UML
                generador = GeneradorUML()
                generador.generar(parser)
                nombre_puml = "diagrama_temp.puml"
                generador.guardar_archivo(nombre_puml)
                self.log("Generador: Código PlantUML creado.", "success")

                # 4. IMAGEN PNG
                if PlantUML:
                    try:
                        self.log("Renderizando imagen en la nube...", "info")
                        servidor = PlantUML(url='http://www.plantuml.com/plantuml/img/')
                        servidor.processes_file(nombre_puml)

                        # Mostrar Imagen
                        img_path = "diagrama_temp.png"
                        if os.path.exists(img_path):
                            self.mostrar_imagen(img_path)
                            self.log("¡Imagen Generada con Éxito!", "success")
                            self.notebook.select(self.tab_imagen)  # Cambiar a pestaña imagen

                    except Exception as e:
                        self.log(f"Error generando imagen: {e}", "error")
                else:
                    self.log("Librería 'plantuml' no instalada. No se generó imagen.", "error")

            else:
                self.log("Parser: Errores lógicos detectados.", "error")

        except SyntaxException as e:
            self.log(f"Error Sintáctico: {e}", "error")
            messagebox.showerror("Error Sintáctico", str(e))
            self.lbl_status.config(text="Error", fg="red")
            return

        self.lbl_status.config(text="Completado", fg="green")

    # --- AYUDANTES DE VISUALIZACIÓN ---

    def llenar_arbol_parser(self, parser):
        # Muestra Clases, sus atributos y métodos de forma plana
        for clase in parser.clases:
            # Nodo Padre: Clase
            id_clase = self.tree_parser.insert("", tk.END, values=(f"CLASS {clase}", ""))

            # Hijos: Atributos
            attrs = parser.atributos.get(clase, [])
            for a in attrs:
                self.tree_parser.insert(id_clase, tk.END, values=("Atributo", a))

            # Hijos: Métodos
            mets = parser.metodos.get(clase, [])
            for m in mets:
                self.tree_parser.insert(id_clase, tk.END, values=("Método", f"{m}()"))

    def llenar_arbol_simbolos(self, scope, parent_node=""):
        """Recursivo para llenar el Treeview de símbolos"""
        nombre_scope = scope.get_scope_name() if hasattr(scope, "get_scope_name") else "Scope"

        # Insertar el nodo del Scope actual
        # Si parent_node es "", inserta en la raíz
        nodo_actual = self.tree_simbolos.insert(parent_node, tk.END, values=(f" {nombre_scope}", "", ""), open=True)

        if hasattr(scope, "members"):
            for nombre, simbolo in scope.members.items():

                # Preparar datos para mostrar
                tipo_str = simbolo.type.get_name() if simbolo.type else "???"
                categ = "Variable"
                icon = "🔹"

                # Verificar si el símbolo es a su vez un Scope (Clase o Método)
                if isinstance(simbolo, Scope):
                    # Recursividad: Si es clase o método, llamamos a la función de nuevo
                    # No lo insertamos aquí como hoja, sino que la función recursiva lo hará como rama

                    # Filtramos tipos básicos que no queremos expandir
                    if simbolo.name not in ["int", "str", "float", "bool", "void", "Any"]:
                        self.llenar_arbol_simbolos(simbolo, nodo_actual)
                    else:
                        self.tree_simbolos.insert(nodo_actual, tk.END,
                                                  values=(f"{icon} {nombre}", tipo_str, "Tipo Base"))
                else:
                    # Es una hoja (variable simple)
                    self.tree_simbolos.insert(nodo_actual, tk.END, values=(f"{icon} {nombre}", tipo_str, categ))

    def mostrar_imagen(self, path):
        try:
            pil_image = Image.open(path)

            # Redimensionar si es muy grande para que quepa en la ventana
            # Ancho máximo 800, Alto máximo 600
            pil_image.thumbnail((800, 600))

            self.tk_image = ImageTk.PhotoImage(pil_image)
            self.lbl_imagen.config(image=self.tk_image, text="")
        except Exception as e:
            self.lbl_imagen.config(text=f"Error cargando imagen: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = TraductorApp(root)
    root.mainloop()