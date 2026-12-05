CREATE DATABASE IF NOT EXISTS devpulse_db;
USE devpulse_db;

CREATE TABLE projects (
    project_id INT PRIMARY KEY,
    project_name VARCHAR(255),
    repo_url VARCHAR(255),
    created_at VARCHAR(255)
);

CREATE TABLE error_logs (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    project_id INT,
    error_type VARCHAR(255),
    severity ENUM('LOW', 'MEDIUM', 'HIGH', 'CRITICAL'),
    raw_traceback TEXT,
    ai_root_cause TEXT,
    status ENUM('OPEN', 'RESOLVED') NOT NULL DEFAULT 'OPEN',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

CREATE TABLE resolutions (
    resolution_id INT PRIMARY KEY AUTO_INCREMENT,
    log_id INT UNIQUE,
    fix_summary TEXT,
    fixed_by VARCHAR(100),
    resolved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (log_id) REFERENCES error_logs(log_id)
);

ALTER TABLE error_logs ADD INDEX idx_project_severity (project_id, severity);