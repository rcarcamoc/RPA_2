import subprocess
import json
from datetime import datetime
from typing import List, Dict, Any
from .models import FlowConfig, ExecutionResult, FlowNode

class FlowExecutor:
    def __init__(self, flow: FlowConfig, orchestrator):
        self.flow = flow
        self.orchestrator = orchestrator
        self.logs = []
        self.execution_id = str(datetime.now().timestamp())
        self.module_results = {}

    def execute(self) -> ExecutionResult:
        result = ExecutionResult(
            execution_id=self.execution_id,
            status="running",
            start_time=datetime.now(),
            logs=[],
            errors=[],
            module_results={}
        )

        execution_queue = [node for node in self.flow.modules if not node.depends_on]
        executed_nodes = set()

        while execution_queue:
            node_to_execute = execution_queue.pop(0)

            # Chequear si todas las dependencias se han ejecutado
            if not all(dep in executed_nodes for dep in node_to_execute.depends_on):
                # Si no, posponer y re-chequear después
                execution_queue.append(node_to_execute)
                continue

            self._log(f"[{datetime.now().isoformat()}] Ejecutando: {node_to_execute.id} ({node_to_execute.module_id})")

            try:
                module_output = self._execute_module(node_to_execute)
                self.module_results[node_to_execute.id] = module_output
                executed_nodes.add(node_to_execute.id)
                self._log(f"✓ {node_to_execute.id} completado exitosamente")

                # Lógica de ramificación
                if "_next_node_id" in module_output.get("output", {}):
                    next_node_id = module_output["output"]["_next_node_id"]
                    if next_node_id:
                        next_node = next((n for n in self.flow.modules if n.id == next_node_id), None)
                        if next_node and next_node not in execution_queue:
                            execution_queue.insert(0, next_node) # Priorizar
                else:
                    # Añadir nodos dependientes a la cola
                    for node in self.flow.modules:
                        if node_to_execute.id in node.depends_on:
                            if node not in execution_queue:
                                execution_queue.append(node)

            except Exception as e:
                self._log(f"✗ Error en {node_to_execute.id}: {str(e)}")
                result.errors.append(f"{node_to_execute.id}: {str(e)}")
                result.status = "failed"
                break

        result.end_time = datetime.now()
        if result.status != "failed":
            result.status = "completed"
        result.logs = self.logs
        result.module_results = self.module_results
        return result

    def _execute_module(self, node: FlowNode) -> Dict[str, Any]:
        module = self.orchestrator.get_module_metadata(node.module_id)

        module_path = None
        for path in self.orchestrator.modules_paths:
            potential_path = path / node.module_id
            if potential_path.is_dir():
                module_path = potential_path
                break

        if not module_path:
             potential_path = Path('built_in_modules') / node.module_id
             if potential_path.is_dir():
                module_path = potential_path

        if not module_path:
            raise FileNotFoundError(f"Directorio para el módulo {node.module_id} no encontrado")

        entry_file, entry_func = module.entry_point.split("::")

        cmd = ["python", str(module_path / entry_file), "-func", entry_func]

        # Pasar outputs de dependencias como argumentos
        node_config = node.config.copy()
        for dep_id in node.depends_on:
            if dep_id in self.module_results:
                node_config.update(self.module_results[dep_id].get("output", {}))

        for key, value in node_config.items():
            cmd.extend([f"--{key}", str(value)])

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=module_path,
            timeout=module.timeout
        )

        stdout, stderr = process.communicate()

        if process.returncode != 0:
            raise Exception(stderr.decode())

        try:
            output_data = json.loads(stdout.decode()) if stdout else {}
        except json.JSONDecodeError:
            output_data = {"raw_output": stdout.decode()}

        return {
            "status": "success",
            "output": output_data,
            "timestamp": datetime.now().isoformat()
        }

    def _log(self, message: str):
        self.logs.append(message)
