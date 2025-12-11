import json
from pathlib import Path
from typing import Dict, List
from .models import ModuleMetadata, FlowConfig, FlowNode

class RpaOrchestrator:
    def __init__(self, modules_paths: List[str]):
        self.modules_paths = [Path(p) for p in modules_paths]
        self.modules: Dict[str, ModuleMetadata] = {}
        self.load_modules()

    def load_modules(self):
        """Carga metadatos de todos los módulos"""
        for path in self.modules_paths:
            for module_dir in path.iterdir():
                if module_dir.is_dir():
                    metadata_file = module_dir / "module_metadata.json"
                    if metadata_file.exists():
                        with open(metadata_file) as f:
                            data = json.load(f)
                            self.modules[data['id']] = ModuleMetadata(**data)

    def get_modules_list(self) -> List[Dict]:
        """Retorna lista de módulos disponibles"""
        return [
            {
                "id": m.id,
                "name": m.name,
                "version": m.version,
                "description": m.description
            }
            for m in self.modules.values()
        ]

    def get_module_metadata(self, module_id: str) -> ModuleMetadata:
        """Retorna metadatos completos de un módulo"""
        return self.modules.get(module_id)

    def build_dependency_graph(self, flow: FlowConfig) -> Dict:
        """Construye grafo de dependencias desde el flujo"""
        graph = {}
        for node in flow.modules:
            graph[node.id] = node.depends_on
        return graph
