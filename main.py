import streamlit as st
from pathlib import Path
from backend.orchestrator import RpaOrchestrator
from backend.database import OrchestratorDB

st.set_page_config(page_title="RPA Orchestrator", layout="wide", initial_sidebar_state="expanded")

st.title("🤖 Orquestador RPA")
st.markdown("---")

# Cargar datos
orchestrator = RpaOrchestrator(["./modules", "./built_in_modules"])
db = OrchestratorDB()

# Métricas
num_modules = len(orchestrator.get_modules_list())
num_flows = db.count_flows()
num_executions = len(db.get_all_executions())

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Módulos Cargados", num_modules)
with col2:
    st.metric("Flujos Guardados", num_flows)
with col3:
    st.metric("Últimas Ejecuciones", num_executions)

st.markdown("### Inicio Rápido")
st.info("👈 Usa el menú lateral para acceder a las diferentes funciones")

st.markdown("### Flujos Recientes")
# Mostrar últimos flujos guardados
