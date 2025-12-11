import streamlit as st
import json

CONFIG_FILE = "config.json"

def load_config():
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "modules_path": "./modules",
            "flows_path": "./flows",
            "logs_path": "./logs",
            "timeout_global": 3600,
            "max_parallel": 1,
        }

def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)

st.set_page_config(page_title="Configuración", layout="wide")
st.title("⚙️ Configuración")

config = load_config()

st.subheader("Paths")
config["modules_path"] = st.text_input("Ruta de módulos", config["modules_path"])
config["flows_path"] = st.text_input("Ruta de flujos", config["flows_path"])
config["logs_path"] = st.text_input("Ruta de logs", config["logs_path"])

st.subheader("Ejecución")
config["timeout_global"] = st.number_input("Timeout global (segundos)", config["timeout_global"])
config["max_parallel"] = st.number_input("Máximo de módulos paralelos", config["max_parallel"])

if st.button("💾 Guardar Configuración"):
    save_config(config)
    st.success("Configuración guardada")
