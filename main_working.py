from metamodel.uml_metamodel import UMLMetamodel

# Solo necesitas saber dónde está el archivo .ecore
uml_handler = UMLMetamodel('resources/UML.ecore')

# Crear la estructura
mi_proyecto = uml_handler.create_model("MiSistema")

# Crear clases
user = uml_handler.create_class(mi_proyecto, "User")
post = uml_handler.create_class(mi_proyecto, "Post")

# Crear asociación: Un usuario tiene de 0 a muchos posts
uml_handler.create_association(mi_proyecto, user, "1", post, "0..*")

# Guardar a disco
uml_handler.save_model(mi_proyecto, "resultado.uml")

print("Modelo generado con éxito.")

# 2. Cargar un modelo existente
mi_sistema = uml_handler.load_model("resultado.uml")

# 3. Operar con él (por ejemplo, ver qué clases tiene)
for element in mi_sistema.packagedElement:
    if element.eClass.name == 'Class':
        print(f"Clase encontrada: {element.name}")

# 4. Añadir algo nuevo usando nuestra fachada
nueva_clase = uml_handler.create_class(mi_sistema, "Admin")

# 5. Guardar los cambios
uml_handler.save_model(mi_sistema, "resultado_actualizado.uml")