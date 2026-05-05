from pyecore.resources import ResourceSet, URI, global_registry
import pyecore.ecore as Ecore

from metamodel.metamodel import Metamodel



class UMLMetamodel:
    def __init__(self, ecore_path):
        # 1. Definimos los "parches" específicos de UML antes de llamar a la base
        uml_types_uri = 'http://www.eclipse.org/uml2/5.0.0/Types'
        uml_types = Ecore.EPackage(name='types', nsURI=uml_types_uri, nsPrefix='types')

        # Mapeo explícito de nombres de UML a tipos de Python
        primitive_map = {
            'String': str,
            'Integer': int,
            'Boolean': bool,
            'Real': float,
            'UnlimitedNatural': int
        }

        for name, py_type in primitive_map.items():
            # Es CRUCIAL pasar el tipo de Python como segundo argumento
            datatype = Ecore.EDataType(name=name, instanceClassName=py_type.__name__)
            datatype.instanceClass = py_type # Forzamos la vinculación
            uml_types.eClassifiers.append(datatype)
            global_registry[f'{uml_types_uri}#{name}'] = datatype


        global_registry[uml_types_uri] = uml_types

        # También por seguridad, parchea el Ecore nativo
        Ecore.EInt.instanceClass = int
        Ecore.EIntegerObject.instanceClass = int
        Ecore.EString.instanceClass = str
            
        # 2. Creamos los mapeos que la clase universal necesita para UML
        mapeos = {
            'platform:/plugin/org.eclipse.uml2.types/model/Types.ecore': uml_types_uri,
            'pathmap://UML_LIBRARIES/UMLPrimitiveTypes.library.uml': uml_types_uri
        }

        # 3. Instanciamos la clase universal
        self.engine = Metamodel(ecore_path, mappings=mapeos)

        # --- AQUÍ ESTÁ EL TRUCO DEFINITIVO ---
        # Vamos a buscar los DataTypes dentro del metamodelo UML cargado y forzarlos
        for classifier in self.engine.root_package.eAllContents():
            if isinstance(classifier, Ecore.EDataType):
                if classifier.name == 'Integer' or classifier.name == 'int':
                    classifier.instanceClass = int
                elif classifier.name == 'String':
                    classifier.instanceClass = str
                elif classifier.name == 'Boolean':
                    classifier.instanceClass = bool
                elif classifier.name == 'UnlimitedNatural':
                    classifier.instanceClass = int

        # 4. Cacheamos las fábricas de UML para uso interno
        self.UML_Class = self.engine.get_class('Class')
        self.UML_Property = self.engine.get_class('Property')
        self.UML_Association = self.engine.get_class('Association')
        self.UML_LiteralInt = self.engine.get_class('LiteralInteger')
        self.UML_LiteralUnlimited = self.engine.get_class('LiteralUnlimitedNatural')

    def create_model(self, name):
        return self.engine.get_class('Model')(name=name)

    def create_class(self, parent, name):
        c = self.UML_Class(name=name)
        parent.packagedElement.append(c)
        return c

    def create_association(self, parent, class_a, mult_a, class_b, mult_b, name=""):
        assoc = self.UML_Association(name=name or f"A_{class_a.name}_{class_b.name}")
        
        # Extremo A (visto desde B)
        p_a = self.UML_Property(name=class_a.name.lower(), type=class_a, association=assoc)
        self._set_mult(p_a, mult_a)
        class_b.ownedAttribute.append(p_a)
        
        # Extremo B (visto desde A)
        p_b = self.UML_Property(name=class_b.name.lower(), type=class_b, association=assoc)
        self._set_mult(p_b, mult_b)
        class_a.ownedAttribute.append(p_b)
        
        assoc.memberEnd.extend([p_a, p_b])
        parent.packagedElement.append(assoc)
        return assoc

    def _set_mult(self, prop, mult):
        lower, upper = (1, 1)
        if '..' in str(mult):
            l, u = mult.split('..')
            lower, upper = int(l), (-1 if u == '*' else int(u))
        elif mult == '*':
            lower, upper = 0, -1
        prop.lowerValue = self.UML_LiteralInt(value=lower)
        prop.upperValue = self.UML_LiteralUnlimited(value=upper)

    def save_model(self, model_root, filename):
        """
        Guarda el modelo en un archivo .uml (XMI).
        
        Args:
            model_root: El objeto raíz del modelo (instancia de 'Model').
            filename (str): Nombre del archivo (ej: 'mi_sistema.uml').
        """
        # Aseguramos que la extensión sea .uml si no se especificó
        if not filename.endswith('.uml') and not filename.endswith('.xmi'):
            filename += '.uml'

        # 1. Creamos un recurso nuevo en el ResourceSet de la clase base
        # Usamos self.engine._rset porque es donde están todos los mapeos
        uri = URI(filename)
        resource = self.engine._rset.create_resource(uri)

        # 2. Añadimos el modelo raíz al recurso
        resource.append(model_root)

        # 3. Guardamos en disco
        try:
            resource.save()
            print(f"Modelo guardado exitosamente en: {filename}")
        except Exception as e:
            print(f"Error al guardar el modelo: {e}")

    def load_model(self, filename):
        """
        Carga un modelo UML desde un archivo .uml o .xmi.
        
        Args:
            filename (str): Ruta al archivo del modelo.
            
        Returns:
            Model: El objeto raíz del modelo UML.
        """
        try:
            # 1. Cargamos el recurso usando el ResourceSet de la clase base
            # Esto es vital porque ya tiene los mappings y tipos registrados
            uri = URI(filename)
            resource = self.engine._rset.get_resource(uri)
            
            # 2. El contenido raíz suele ser el objeto 'Model'
            model_root = resource.contents[0]
            
            print(f"Modelo '{model_root.name}' cargado correctamente desde {filename}")
            return model_root
            
        except Exception as e:
            raise RuntimeError(f"Error al cargar el modelo desde {filename}: {e}")
            