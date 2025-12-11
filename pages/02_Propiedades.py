import streamlit as st
from backend.orchestrator import RpaOrchestrator

st.set_page_config(page_title="Propiedades", layout="wide")
st.title("⚙️ Propiedades de Módulos")

orchestrator = RpaOrchestrator(["./modules", "./built_in_modules"])
modules_list = orchestrator.get_modules_list()

selected_module_id = st.selectbox(
    "Selecciona un módulo",
    [m['id'] for m in modules_list],
    format_func=lambda x: next(m['name'] for m in modules_list if m['id'] == x)
)

if selected_module_id:
    module = orchestrator.get_module_metadata(selected_module_id)

    st.write(f"## {module.name}")
    st.write(module.description)

    col1, col2 = st.columns(2)

    with col1:
        st.write("### Información")
        st.write(f"**ID:** {module.id}")
        st.write(f"**Versión:** {module.version}")
        st.write(f"**Autor:** {module.author}")
        st.write(f"**Entry Point:** {module.entry_point}")
        st.write(f"**Timeout:** {module.timeout}s")
        st.write(f"**Reintentos:** {module.retry_count}")

    with col2:
        st.write("### Dependencias")
        for dep in module.dependencies:
            st.write(f"- {dep}")

    st.write("### Entradas Requeridas")
    for input_name, input_info in module.inputs.items():
        st.write(f"- **{input_name}**: {input_info['type']} {'(requerido)' if input_info.get('required') else '(opcional)'}")

    st.write("### Salidas")
    for output_name, output_info in module.outputs.items():
        st.write(f"- **{output_name}**: {output_info['type']} - {output_info.get('description', '')}")
