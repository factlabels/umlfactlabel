from metamodel.uml_metamodel import UMLMetamodel
from umlfactlabel.mermaid import MermaidReader

# 1. Cargar el entorno UML
uml_handler = UMLMetamodel('resources/UML.ecore')

# 2. El texto de entrada (podría venir de un .md)
mermaid_text = """
classDiagram
    class Usuario
    class Pedido
    Usuario "1" --> "*" Pedido : realiza
"""

# 3. Leer y convertir
reader = MermaidReader(uml_handler)
mi_modelo = reader.read(mermaid_text, "SistemaEcom")

# 4. Verificar y Guardar
uml_handler.save_model(mi_modelo, "mermaid_export.uml")