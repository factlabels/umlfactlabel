from pyecore.resources import ResourceSet, URI, global_registry
import pyecore.ecore as Ecore

# 1. Crear un metamodelo de tipos mínimo para satisfacer a UML
# Esto evita el error de 'NoneType' porque le damos exactamente lo que busca
types_mm = Ecore.EPackage(name='types', nsURI='http://www.eclipse.org/uml2/5.0.0/Types', nsPrefix='types')
for name in ['String', 'Integer', 'Boolean', 'UnlimitedNatural', 'Real']:
    types_mm.eClassifiers.append(Ecore.EDataType(name=name, instanceClassName=f'java.lang.{name}'))

# 2. Registrar todo en el global_registry
global_registry[Ecore.nsURI] = Ecore
global_registry[types_mm.nsURI] = types_mm
global_registry['platform:/plugin/org.eclipse.uml2.types/model/Types.ecore'] = types_mm

rset = ResourceSet()

# 3. Mapear todas las rutas posibles hacia nuestros objetos en memoria
mappings = {
    'platform:/plugin/org.eclipse.emf.ecore/model/Ecore.ecore': Ecore.nsURI,
    'http://www.eclipse.org/emf/2002/Ecore': Ecore.nsURI,
    'platform:/plugin/org.eclipse.uml2.types/model/Types.ecore': types_mm.nsURI,
    'pathmap://UML_LIBRARIES/UMLPrimitiveTypes.library.uml': types_mm.nsURI
}

for key, value in mappings.items():
    rset.uri_mapper[key] = value

# 4. Cargar UML
resource = rset.get_resource(URI('resources/UML.ecore'))
uml_mm = resource.contents[0]
rset.metamodel_registry[uml_mm.nsURI] = uml_mm

# 5. TEST: Instanciar el modelo
UML_Model = uml_mm.getEClassifier('Model')
mi_sistema = UML_Model(name="SistemaVentas")

print("¡CONSEGUIDO! El modelo está en memoria.")


# 1. Obtener los tipos necesarios del metamodelo
UML_Class = uml_mm.getEClassifier('Class')
UML_Property = uml_mm.getEClassifier('Property')
UML_Association = uml_mm.getEClassifier('Association')
UML_LiteralUnlimitedNatural = uml_mm.getEClassifier('LiteralUnlimitedNatural')
UML_LiteralInteger = uml_mm.getEClassifier('LiteralInteger')

# 2. Crear las clases
clase_usuario = UML_Class(name="Usuario")
clase_pedido = UML_Class(name="Pedido")

# Añadirlas al modelo raíz
mi_sistema.packagedElement.append(clase_usuario)
mi_sistema.packagedElement.append(clase_pedido)

# 3. Crear la Asociación
asociacion = UML_Association(name="Relacion_Usuario_Pedido")

# --- Extremo: Usuario (el cliente del pedido) ---
# Creamos la propiedad que vivirá dentro de 'Pedido' apuntando a 'Usuario'
prop_cliente = UML_Property(name="cliente", type=clase_usuario)
# Multiplicidad 1..1
prop_cliente.lowerValue = UML_LiteralInteger(value=1)
prop_cliente.upperValue = UML_LiteralUnlimitedNatural(value=1)

clase_pedido.ownedAttribute.append(prop_cliente) # La clase Pedido posee este atributo
asociacion.memberEnd.append(prop_cliente)      # La asociación lo reconoce como uno de sus extremos

# --- Extremo: Pedidos (la lista de pedidos del usuario) ---
# Creamos la propiedad que vivirá dentro de 'Usuario' apuntando a 'Pedido'
prop_pedidos = UML_Property(name="pedidos", type=clase_pedido)
# Multiplicidad 0..* (en UML, * se representa con -1)
prop_pedidos.lowerValue = UML_LiteralInteger(value=0)
prop_pedidos.upperValue = UML_LiteralUnlimitedNatural(value=-1)

clase_usuario.ownedAttribute.append(prop_pedidos) # La clase Usuario posee este atributo
asociacion.memberEnd.append(prop_pedidos)       # La asociación lo reconoce como el otro extremo

# 4. Registrar la asociación en el modelo
mi_sistema.packagedElement.append(asociacion)

print(f"Estructura creada: {clase_usuario.name} <--- {asociacion.name} ---> {clase_pedido.name}")

for item in mi_sistema.packagedElement:
    if isinstance(item, UML_Class):
        print(f"Clase: {item.name}")
        for attr in item.ownedAttribute:
            upper = attr.upperValue.value if attr.upperValue else 1
            print(f"  -> Atributo: {attr.name} [Tipo: {attr.type.name}] (Mult: {upper})")

def to_mermaid(model):
    lines = ["classDiagram"]
    
    # Buscamos clases y asociaciones en el modelo
    for element in model.packagedElement:
        # 1. Procesar Clases
        if element.eClass.name == 'Class':
            lines.append(f"    class {element.name} {{")
            # Añadir atributos si los tiene (que no sean parte de asociaciones)
            for attr in element.ownedAttribute:
                # Si el atributo no tiene asociación vinculada, lo tratamos como campo simple
                if not attr.association:
                    tipo = attr.type.name if attr.type else "Object"
                    lines.append(f"        +{tipo} {attr.name}")
            lines.append("    }")

        # 2. Procesar Asociaciones
        elif element.eClass.name == 'Association':
            # Intentamos obtener los dos extremos
            if len(element.memberEnd) >= 2:
                end1 = element.memberEnd[0]
                end2 = element.memberEnd[1]
                
                # Obtener nombres de las clases (tipos de los extremos)
                class_a = end1.type.name
                class_b = end2.type.name
                
                # Determinar multiplicidad para el dibujo
                mult_a = f'"{end1.lowerValue.value if end1.lowerValue else 0}..{end1.upperValue.value if end1.upperValue else 1}"'
                mult_b = f'"{end2.lowerValue.value if end2.lowerValue else 0}..{end2.upperValue.value if end2.upperValue else 1}"'
                
                # Limpiar el "*" de UML (-1) para Mermaid
                mult_a = mult_a.replace("-1", "*")
                mult_b = mult_b.replace("-1", "*")

                # Formato: ClaseA multA -- multB ClaseB : NombreAsociacion
                lines.append(f"    {class_a} {mult_a} -- {mult_b} {class_b} : {element.name}")

    return "\n".join(lines)

# --- Ejecución ---
mermaid_code = to_mermaid(mi_sistema)
print(mermaid_code)