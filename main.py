from pyecore.resources import ResourceSet, URI, global_registry
import pyecore.ecore as Ecore


def main() -> None:


   # 1. Registro Global
    global_registry[Ecore.nsURI] = Ecore

    rset = ResourceSet()

    # 2. Diccionario de traducciones (Añade aquí cada "platform:/" que falle)
    mappings = {
        'platform:/plugin/org.eclipse.emf.ecore/model/Ecore.ecore': Ecore.nsURI,
        'http://www.eclipse.org/emf/2002/Ecore': Ecore.nsURI,
        'platform:/plugin/org.eclipse.uml2.types/model/Types.ecore': Ecore.nsURI,
        'pathmap://UML_LIBRARIES/UMLPrimitiveTypes.library.uml': Ecore.nsURI
    }

    for key, value in mappings.items():
        rset.uri_mapper[key] = value

    # 3. Cargar el metamodelo
    resource = rset.get_resource(URI('resources/UML.ecore'))
    uml_mm = resource.contents[0]

    # 4. Registrar el metamodelo UML cargado (IMPORTANTE para crear instancias después)
    rset.metamodel_registry[uml_mm.nsURI] = uml_mm

    # Ahora ya no debería fallar aquí:
    UML_Model = uml_mm.getEClassifier('Model')
    mi_sistema = UML_Model(name="SistemaVentas")
    
    # 2. Obtener las "fábricas" de elementos UML
    # Accedemos a los clasificadores del metamodelo por su nombre
    UML_Model = uml_mm.getEClassifier('Model')
    UML_Class = uml_mm.getEClassifier('Class')
    UML_Association = uml_mm.getEClassifier('Association')
    UML_Property = uml_mm.getEClassifier('Property')

    # 3. Crear los elementos del modelo
    # Creamos el contenedor raíz (el Modelo)
    mi_sistema = UML_Model(name="SistemaVentas")

    # Creamos las dos clases
    clase_usuario = UML_Class(name="Usuario")
    clase_pedido = UML_Class(name="Pedido")

    # Añadimos las clases al modelo (en UML, van dentro de packagedElement)
    mi_sistema.packagedElement.append(clase_usuario)
    mi_sistema.packagedElement.append(clase_pedido)

    # 4. Crear la Asociación entre las clases
    # En UML, una asociación necesita "extremos" (Properties)
    asociacion = UML_Association(name="A_Usuario_Pedido")

    # Extremo 1: El Pedido visto desde el Usuario
    prop_pedido = UML_Property(name="pedidos", type=clase_pedido, lower=0, upper=-1) # 0..*
    asociacion.memberEnd.append(prop_pedido)
    clase_usuario.ownedAttribute.append(prop_pedido) # La propiedad pertenece a la clase

    # Extremo 2: El Usuario visto desde el Pedido
    prop_usuario = UML_Property(name="cliente", type=clase_usuario, lower=1, upper=1) # 1..1
    asociacion.memberEnd.append(prop_usuario)
    clase_pedido.ownedAttribute.append(prop_usuario) # La propiedad pertenece a la clase

    # Añadimos la asociación al modelo
    mi_sistema.packagedElement.append(asociacion)

    # 5. Verificación
    print(f"Modelo creado: {mi_sistema.name}")
    for el in mi_sistema.packagedElement:
        print(f"Elemento: {el.name} (Tipo: {el.eClass.name})")

if __name__ == '__main__':
    main()