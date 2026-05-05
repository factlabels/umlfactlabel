from typing import Any


from pyecore.resources import ResourceSet, URI, global_registry
import pyecore.ecore as Ecore


class Metamodel:
    """Universal loader of Ecore metamodels."""

    def __init__(self, path: str, mappings: dict[str, Any]=None):
        """
        Args:
            path (str): Ruta al archivo .ecore principal.
            mappings (dict): Diccionario opcional {URI_extraña: Objeto_o_URI_local}
                             para resolver dependencias externas.
        """
        self._rset = ResourceSet()
        self._setup_defaults(mappings)
        
        try:
            # Carga el recurso
            resource = self._rset.get_resource(URI(path))
            # Un .ecore puede tener varios EPackage, normalmente queremos el primero
            self.root_package = resource.contents[0]
            
            # Registro automático del metamodelo cargado
            self._rset.metamodel_registry[self.root_package.nsURI] = self.root_package
            
            # Dinámicamente exponemos los nombres de las clases como atributos
            # para poder hacer: mm.Class() en lugar de mm.get_class('Class')()
        except Exception as e:
            raise RuntimeError(f"Fallo al cargar metamodelo en {path}: {e}")

    def _setup_defaults(self, custom_mappings):
        """Configura el núcleo de Ecore y mapeos externos."""
        # Ecore siempre debe estar disponible globalmente
        global_registry[Ecore.nsURI] = Ecore
        
        # Mapeos por defecto para que no fallen los .ecore estándar de Eclipse
        default_mappings = {
            'http://www.eclipse.org/emf/2002/Ecore': Ecore.nsURI,
            'platform:/plugin/org.eclipse.emf.ecore/model/Ecore.ecore': Ecore.nsURI,
        }
        
        # Si el usuario pasa mapeos (como los de UML), los unimos
        if custom_mappings:
            default_mappings.update(custom_mappings)
            
        for key, value in default_mappings.items():
            self._rset.uri_mapper[key] = value

    def get_class(self, name):
        """Busca una EClass por nombre en el metamodelo."""
        classifier = self.root_package.getEClassifier(name)
        if not classifier:
            raise ValueError(f"El concepto '{name}' no existe en este metamodelo.")
        return classifier

    def create_resource(self, path):
        return self._rset.create_resource(URI(path))