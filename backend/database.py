import sqlite3
import json
from datetime import datetime
from pathlib import Path

class OrchestratorDB:
    def __init__(self, db_path: str = "orchestrador.db"):
        self.db_path = Path(db_path)
        self.init_db()

    def init_db(self):
        """Inicializa base de datos SQLite"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS flows (
                    flow_id TEXT PRIMARY KEY,
                    name TEXT,
                    config JSON,
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS executions (
                    execution_id TEXT PRIMARY KEY,
                    flow_id TEXT,
                    status TEXT,
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    logs JSON,
                    errors JSON,
                    results JSON,
                    FOREIGN KEY (flow_id) REFERENCES flows(flow_id)
                )
            """)
            conn.commit()

    def save_flow(self, flow_config: dict) -> str:
        """Guarda un flujo en BD"""
        flow_id = flow_config.get("flow_id", str(datetime.now().timestamp()))

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO flows (flow_id, name, config, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                flow_id,
                flow_config["name"],
                json.dumps(flow_config),
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
            conn.commit()

        return flow_id

    def load_flow(self, flow_id: str) -> dict:
        """Carga un flujo desde BD"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT config FROM flows WHERE flow_id = ?", (flow_id,))
            row = cursor.fetchone()
            if row:
                return json.loads(row[0])
            return None

    def save_execution(self, execution_result, flow_id) -> str:
        """Guarda resultado de ejecución"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO executions
                (execution_id, flow_id, status, start_time, end_time, logs, errors, results)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                execution_result.execution_id,
                flow_id,
                execution_result.status,
                execution_result.start_time.isoformat(),
                execution_result.end_time.isoformat() if execution_result.end_time else None,
                json.dumps(execution_result.logs),
                json.dumps(execution_result.errors),
                json.dumps(execution_result.module_results)
            ))
            conn.commit()

        return execution_result.execution_id

    def get_all_executions(self) -> list:
        """Carga todas las ejecuciones desde BD"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT execution_id, flow_id, status, start_time, end_time FROM executions ORDER BY start_time DESC")
            rows = cursor.fetchall()
            return [dict(zip([column[0] for column in cursor.description], row)) for row in rows]

    def count_flows(self) -> int:
        """Cuenta el número de flujos guardados"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM flows")
            return cursor.fetchone()[0]
