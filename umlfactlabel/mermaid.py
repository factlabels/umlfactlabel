from lark import Lark, Transformer
import os


class MermaidToUML(Transformer):
    def __init__(self, uml_handler, model_root):
        self.uml = uml_handler
        self.model = model_root
        self.classes = {}  # Cache para no duplicar clases

    def _get_or_create_class(self, name):
        if name not in self.classes:
            self.classes[name] = self.uml.create_class(self.model, name)
        return self.classes[name]

    def class_def(self, children):
        name = str(children[0])
        self._get_or_create_class(name)

    def relation(self, children):
        # Manejo básico de relación: ClaseA multA tipo multB ClaseB : nombre
        class_a_name = str(children[0])
        mult_a = children[1] if children[1] else "1"
        # children[2] es el tipo de relación
        mult_b = str(children[3]).strip('"') if children[3] else "1"
        class_b_name = str(children[4])
        
        c_a = self._get_or_create_class(class_a_name)
        c_b = self._get_or_create_class(class_b_name)
        
        # Si es herencia en la gramática
        if hasattr(children[2], 'data') and children[2].data == 'inheritance':
            # En Mermaid, A --|> B significa A hereda de B
            # (Depende de cómo definas la flecha en tu gramática)
            self.uml.create_inheritance(c_a, c_b)
        else:
            self.uml.create_association(self.model, c_a, mult_a, c_b, mult_b)

    def mult(self, children):
        # El primer hijo es el token QUOTED_STRING
        # .strip('"') elimina las comillas inicial y final
        return str(children[0]).strip('"')
    

class MermaidReader:
    def __init__(self, uml_metamodel_handler):
        self.uml = uml_metamodel_handler
        
        # Ruta absoluta para evitar leer el archivo equivocado
        base_path = os.path.dirname(os.path.abspath(__file__))
        grammar_path = os.path.join(base_path, '../resources/grammars/mermaid.lark')
        
        try:
            with open(grammar_path, 'r', encoding='utf-8') as f:
                grammar_text = f.read()
            
            # El parámetro 'maybe_placeholders=False' ayuda a debuguear errores de definición
            self.parser = Lark(grammar_text, start='start', parser='lalr')
            print("Gramática cargada con éxito.")
            
        except Exception as e:
            print(f"Error al cargar la gramática: {e}")
            raise

    def read(self, text, model_name="ModeloImportado"):
        model_root = self.uml.create_model(model_name)
        tree = self.parser.parse(text)
        
        # El Transformer recorre el árbol y usa el uml_handler
        transformer = MermaidToUML(self.uml, model_root)
        transformer.transform(tree)
        
        return model_root