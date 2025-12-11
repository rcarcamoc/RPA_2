import streamlit as st
from backend.database import OrchestratorDB
import pandas as pd

st.set_page_config(page_title="Historial", layout="wide")
st.title("📜 Historial de Ejecuciones")

db = OrchestratorDB()

# Cargar ejecuciones
executions = db.get_all_executions()

if executions:
    df = pd.DataFrame(executions)
    st.dataframe(df)
else:
    st.info("No hay ejecuciones registradas.")
