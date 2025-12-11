from typing import Dict, List, Tuple
from .models import FlowConfig
from .orchestrator import RpaOrchestrator

class FlowValidator:
    def __init__(self, flow: FlowConfig, orchestrator: RpaOrchestrator):
        self.flow = flow
        self.orchestrator = orchestrator
        self.errors = []
        self.warnings = []

    def detect_cycles(self) -> Tuple[bool, List[str]]:
        """Detecta ciclos en dependencias usando DFS"""
        graph = {node.id: node.depends_on for node in self.flow.modules}
        visited = set()
        rec_stack = set()
        cycle_path = []

        path = []
        def dfs(node):
            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            if node in graph:
                for neighbor in graph[node]:
                    if neighbor not in visited:
                        if dfs(neighbor):
                            return True
                    elif neighbor in rec_stack:
                        # Cycle detected
                        cycle_start_index = path.index(neighbor)
                        cycle_path.extend(path[cycle_start_index:])
                        cycle_path.append(neighbor)
                        self.errors.append(f"Ciclo detectado: {' → '.join(cycle_path)}")
                        return True
            rec_stack.remove(node)
            path.pop()
            return False

        for node in graph:
            if node not in visited:
                if dfs(node):
                    return True, cycle_path

        return False, []

    def validate_dependencies(self) -> bool:
        """Verifica que todas las dependencias existan en el flujo"""
        module_ids = {node.id for node in self.flow.modules}

        for node in self.flow.modules:
            for dep in node.depends_on:
                if dep not in module_ids:
                    self.errors.append(f"Módulo '{node.id}' requiere '{dep}' que no existe en el flujo")
                    return False

        return True

    def check_variable_conflicts(self) -> bool:
        """Detecta si dos módulos generan la misma variable"""
        output_vars = {}

        for node in self.flow.modules:
            module = self.orchestrator.get_module_metadata(node.module_id)
            for output_var in module.outputs.keys():
                if output_var in output_vars:
                    self.errors.append(
                        f"Conflicto: '{output_var}' generado por '{output_vars[output_var]}' y '{node.id}'"
                    )
                    return False
                output_vars[output_var] = node.id

        return True

    def validate_timeout_total(self, max_timeout: int = 3600) -> bool:
        """Advierte si suma de timeouts es muy grande"""
        total = 0
        for node in self.flow.modules:
            module = self.orchestrator.get_module_metadata(node.module_id)
            total += module.timeout

        if total > max_timeout:
            self.warnings.append(
                f"Tiempo total estimado: {total}s ({total//60}min) - Considera optimizar"
            )

        return True

    def validate_all(self) -> Dict:
        """Ejecuta todas las validaciones"""
        self.validate_dependencies()
        self.detect_cycles()
        self.check_variable_conflicts()
        self.validate_timeout_total()

        return {
            "valid": len(self.errors) == 0,
            "errors": self.errors,
            "warnings": self.warnings
        }
