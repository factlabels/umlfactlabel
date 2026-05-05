from metamodel.uml_metamodel import UMLMetamodel
from metamodel.uml_analizer import UMLAnalizer

# 1. Cargar el metamodelo y el modelo
uml_handler = UMLMetamodel('resources/UML.ecore')
mi_modelo = uml_handler.load_model('resultado.uml')

# 2. Analizar
analyzer = UMLAnalizer(mi_modelo)
analyzer.print_report()