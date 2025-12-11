import streamlit as st
import graphviz
import uuid
from backend.orchestrator import RpaOrchestrator
from backend.validator import FlowValidator
from backend.executor import FlowExecutor

st.set_page_config(page_title="Canvas - Orquestador RPA", layout="wide")

st.title("📊 Canvas - Diseñador de Flujos")

# Inicializar session state
if "flow_modules" not in st.session_state:
    st.session_state.flow_modules = []

if "selected_module" not in st.session_state:
    st.session_state.selected_module = None

# Cargar orquestador
orchestrator = RpaOrchestrator(["./modules", "./built_in_modules"])

# Layout: sidebar izquierdo | canvas principal | sidebar derecho | logs abajo

with st.sidebar:
    st.subheader("📦 Built-in Modules")

    # Assuming built-in modules are in a specific path
    built_in_modules = [m for m in orchestrator.get_modules_list() if m['id'] in ['delay', 'read_file', 'write_file', 'move_file', 'screenshot', 'http_request', 'log', 'if_condition', 'switch_case', 'ocr_read']]

    for module in built_in_modules:
        col1, col2 = st.columns([3, 1])
        with col1:
            st.write(f"**{module['name']}** v{module.get('version', '1.0.0')}")
        with col2:
            if st.button("➕", key=f"add_{module['id']}"):
                st.session_state.flow_modules.append({
                    "id": str(uuid.uuid4()),
                    "module_id": module['id'],
                    "depends_on": [],
                    "position": {"x": 0, "y": 0},
                    "config": {}
                })
                st.rerun()

    st.subheader("📁 Custom Modules")
    custom_modules = [m for m in orchestrator.get_modules_list() if m['id'] not in ['delay', 'read_file', 'write_file', 'move_file', 'screenshot', 'http_request', 'log', 'if_condition', 'switch_case', 'ocr_read']]

    for module in custom_modules:
        col1, col2 = st.columns([3, 1])
        with col1:
            st.write(f"**{module['name']}** v{module.get('version', '1.0.0')}")
        with col2:
            if st.button("➕", key=f"add_{module['id']}"):
                st.session_state.flow_modules.append({
                    "id": str(uuid.uuid4()),
                    "module_id": module['id'],
                    "depends_on": [],
                    "position": {"x": 0, "y": 0},
                    "config": {}
                })
                st.rerun()

# Canvas principal
col_canvas, col_props = st.columns([3, 1])

with col_canvas:
    st.subheader("🎨 Canvas")

    if st.session_state.flow_modules:
        # Visualizar flujo con Graphviz
        dot = graphviz.Digraph()
        dot.attr(rankdir='LR')

        for node in st.session_state.flow_modules:
            module = orchestrator.get_module_metadata(node['module_id'])
            dot.node(node['id'], label=module.name, shape='box')

            for dep in node['depends_on']:
                dot.edge(dep, node['id'])

        st.graphviz_chart(dot, use_container_width=True)

        # Selector de módulo
        node_ids = [n['id'] for n in st.session_state.flow_modules]
        selected = st.selectbox("Selecciona un módulo", node_ids)

        if selected:
            st.session_state.selected_module = selected
    else:
        st.info("Agrega módulos desde el panel izquierdo para comenzar")

with col_props:
    st.subheader("⚙️ Propiedades")

    if st.session_state.selected_module:
        node = next((n for n in st.session_state.flow_modules if n['id'] == st.session_state.selected_module), None)

        if node:
            module = orchestrator.get_module_metadata(node['module_id'])

            st.write(f"**Nombre:** {module.name}")
            st.write(f"**Versión:** {module.version}")

            st.write("---")
            st.write("**Configuración de Inputs**")

            # Crear widgets dinámicamente para cada input
            for input_name, input_props in module.inputs.items():
                input_type = input_props.get("type", "string")
                default_value = input_props.get("default", None)

                if input_type == "string":
                    node['config'][input_name] = st.text_input(
                        input_name,
                        value=node['config'].get(input_name, default_value or "")
                    )
                elif input_type == "int":
                    node['config'][input_name] = st.number_input(
                        input_name,
                        value=node['config'].get(input_name, default_value or 0),
                        step=1
                    )
                elif input_type == "boolean":
                    node['config'][input_name] = st.checkbox(
                        input_name,
                        value=node['config'].get(input_name, default_value or False)
                    )
                elif input_type == "dict":
                    # Usar un text_area para inputs complejos como JSON
                    raw_json = st.text_area(
                        f"{input_name} (JSON)",
                        value=json.dumps(node['config'].get(input_name, default_value or {}), indent=2),
                        height=150
                    )
                    try:
                        node['config'][input_name] = json.loads(raw_json)
                    except json.JSONDecodeError:
                        st.error(f"JSON inválido para '{input_name}'")

            st.write("---")
            st.write("**Dependencias**")

            available_deps = [n['id'] for n in st.session_state.flow_modules if n['id'] != node['id']]

            selected_deps = st.multiselect(
                "Depende de:",
                available_deps,
                default=node['depends_on'],
                key=f"deps_{node['id']}"
            )
            node['depends_on'] = selected_deps

            if st.button("❌ Eliminar Módulo"):
                st.session_state.flow_modules.remove(node)
                st.session_state.selected_module = None
                st.rerun()

# Panel inferior: Validación y Control
st.markdown("---")
col_val, col_exec, col_save = st.columns(3)

with col_val:
    if st.button("✓ Validar Flujo", use_container_width=True):
        from backend.models import FlowConfig, FlowNode
        from datetime import datetime

        flow = FlowConfig(
            flow_id="temp",
            name="Flujo Temporal",
            created_at=datetime.now(),
            modules=[FlowNode(**m) for m in st.session_state.flow_modules]
        )

        validator = FlowValidator(flow, orchestrator)
        result = validator.validate_all()

        if result['valid']:
            st.success("✓ Flujo válido")
        else:
            for error in result['errors']:
                st.error(error)

        for warning in result['warnings']:
            st.warning(warning)

with col_exec:
    if st.button("▶️ Ejecutar Flujo", use_container_width=True):
        from backend.models import FlowConfig, FlowNode
        from datetime import datetime
        from backend.executor import FlowExecutor
        from backend.database import OrchestratorDB

        st.info("Ejecutando flujo...")
        db = OrchestratorDB()
        flow = FlowConfig(
            flow_id=str(datetime.now().timestamp()),
            name="Flujo Temporal",
            created_at=datetime.now(),
            modules=[FlowNode(**m) for m in st.session_state.flow_modules]
        )
        executor = FlowExecutor(flow, orchestrator)
        result = executor.execute()
        db.save_execution(result, flow.flow_id)

        with log_container:
            st.empty()
            for log in result.logs:
                st.write(log)
            if result.status == "completed":
                st.success("Flujo completado exitosamente")
            else:
                st.error("Flujo fallido")

with col_save:
    flow_name = st.text_input("Nombre del flujo", key="flow_name_input")
    if st.button("💾 Guardar Flujo", use_container_width=True):
        from backend.models import FlowConfig, FlowNode
        from datetime import datetime
        from backend.database import OrchestratorDB

        if flow_name:
            db = OrchestratorDB()
            flow = FlowConfig(
                flow_id=str(datetime.now().timestamp()),
                name=flow_name,
                created_at=datetime.now(),
                modules=[FlowNode(**m) for m in st.session_state.flow_modules]
            )
            db.save_flow(flow.model_dump())
            st.success(f"Flujo '{flow_name}' guardado exitosamente")
        else:
            st.error("Por favor, ingresa un nombre para el flujo")

# Logs
st.subheader("📋 Logs")
log_container = st.container()
with log_container:
    st.write("Logs de ejecución aparecerán aquí...")
