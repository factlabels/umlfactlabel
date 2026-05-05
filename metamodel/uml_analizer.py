class UMLAnalizer:
    def __init__(self, model_root):
        self.model = model_root

    def get_statistics(self):
        """Recorre el modelo y cuenta los tipos de elementos."""
        stats = {
            'Classes': 0,
            'Interfaces': 0,
            'Associations': 0,
            'Packages': 0,
            'Properties/Attributes': 0,
            'Operations/Methods': 0
        }

        # eAllContents() es un generador que visita CADA objeto del modelo
        for element in self.model.eAllContents():
            # Obtenemos el nombre de la EClass del elemento (su tipo en el metamodelo)
            type_name = element.eClass.name

            if type_name == 'Class':
                stats['Classes'] += 1
            elif type_name == 'Interface':
                stats['Interfaces'] += 1
            elif type_name == 'Association':
                stats['Associations'] += 1
            elif type_name == 'Package':
                stats['Packages'] += 1
            elif type_name == 'Property':
                stats['Properties/Attributes'] += 1
            elif type_name == 'Operation':
                stats['Operations/Methods'] += 1

        return stats

    def print_report(self):
        stats = self.get_statistics()
        print(f"--- Reporte del Modelo: {getattr(self.model, 'name', 'Sin nombre')} ---")
        for key, value in stats.items():
            print(f"{key}: {value}")