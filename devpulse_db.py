import mysql.connector

class ProjectNotFoundError(Exception):
    pass

class LogNotFoundError(Exception):
    pass

class LogAlreadyResolvedError(Exception):
    pass

class DevPulseDB:
    def __init__(self):
        self.conn = mysql.connector.connect(
            host = "localhost",
            user = "root",
            password = "DB_PASSWORD",
            database = "devpulse_db"
        )
        self.cursor = self.conn.cursor()

    def classify_traceback(self, raw_traceback: str):
        if "TypeError" in raw_traceback:
            return ("TypeError", "HIGH", "Object type mismatch or missing parentheses on a method call.")
        elif "mysql.connector" in raw_traceback or "1452" in raw_traceback:
            return ("DatabaseError", "CRITICAL", "MySQL connection, cursor, or foreign key constrain failure.")
        elif "GH007" in raw_traceback:
            return ("GitPrivacyError", "MEDIUM", "Git commit author email blocked by GitHub privacy settings.")
        else:
            return ("UnknownError", "MEDIUM", "Unrecognized traceback queued for AI root-cause analysis.")

    def log_error(self, project_id: int, raw_traceback: str):
        self.cursor.execute("SELECT project_id FROM projects WHERE project_id = %s", (project_id,))
        if self.cursor.fetchone() is None:
            raise ProjectNotFoundError(f"Project ID {project_id} does not exist.")
        error_type, severity, root_cause = self.classify_traceback(raw_traceback)
        sql = """
            INSERT INTO error_logs (project_id, error_type, severity, raw_traceback, ai_root_cause)
            VALUES (%s, %s, %s, %s, %s)"""
        self.cursor.execute(sql, (project_id, error_type, severity, raw_traceback, root_cause))
        self.conn.commit()
        return{"log_id": self.cursor.lastrowid, "error_type": error_type, "severity": severity, "root_cause": root_cause}

    def close(self):
        self.cursor.close()
        self.conn.close()

    def resolve_error(self, log_id: int, fix_summary: str, fixed_by: str):
        self.cursor.execute("SELECT status FROM error_logs WHERE log_id = %s", (log_id,))
        row = self.cursor.fetchone()
        if row is None:
            raise LogNotFoundError(f"Error log ID {log_id} not found.")
        if row[0] == "RESOLVED":
            raise LogAlreadyResolvedError(f"Error log ID {log_id} is already resolved.")
    
        self.cursor.execute(
            'INSERT INTO resolutions (log_id, fix_summary, fixed_by) VALUES (%s, %s, %s)',
            (log_id, fix_summary, fixed_by)
        )
        self.cursor.execute(
            "UPDATE error_logs SET status = 'RESOLVED' WHERE log_id = %s",
            (log_id,)
        )
        self.conn.commit()
        return {"log_id": log_id, "status": "RESOLVED", "fix_summary": fix_summary}

    def get_project_analytics(self):
        sql = """
            SELECT  
                p.project_id,
                p.project_name,
                COUNT(e.log_id) AS total_errors,
                COALESCE(SUM(CASE WHEN e.status = 'OPEN' THEN 1 ELSE 0 END), 0) AS open_errors,
                COALESCE(SUM(CASE WHEN e.status = 'RESOLVED' THEN 1 ELSE 0 END), 0) AS resolved_errors
            FROM projects p
            LEFT JOIN error_logs e ON p.project_id = e.project_id
            GROUP BY p.project_id, p.project_name"""
        self.cursor.execute(sql)
        return self.cursor.fetchall()

