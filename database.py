import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import json

class ComplianceDatabase:
    def __init__(self, db_path: str = "compliance.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT,
                amount REAL,
                type TEXT,
                country TEXT,
                risk_score INTEGER,
                compliance_status TEXT DEFAULT 'Pending',
                requires_sar BOOLEAN DEFAULT 0,
               requires_ctr BOOLEAN DEFAULT 0,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create violations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS violations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_id INTEGER,
                regulation TEXT,
                rule_id TEXT,
                severity TEXT,
                description TEXT,
                status TEXT DEFAULT 'Open',
                detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (transaction_id) REFERENCES transactions(id)
            )
        ''')
        
        # Create audit_logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                log_id TEXT UNIQUE,
                event_type TEXT,
                description TEXT,
                user TEXT DEFAULT 'System',
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_transaction(self, transaction: Dict) -> int:
        """Save a transaction."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO transactions (account_id, amount, type, country, risk_score, 
                                    compliance_status, requires_sar, requires_ctr)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            transaction.get('account_id', ''),
            transaction.get('amount', 0),
            transaction.get('type', 'transfer'),
            transaction.get('country', 'USA'),
            transaction.get('risk_score', 0),
            transaction.get('compliance_status', 'Pending'),
            transaction.get('requires_sar', False),
            transaction.get('requires_ctr', False)
        ))
        
        transaction_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return transaction_id
    
    def save_violation(self, violation: Dict):
        """Save a compliance violation."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO violations (transaction_id, regulation, rule_id, severity, description)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            violation.get('transaction_id'),
            violation.get('regulation', ''),
            violation.get('rule_id', ''),
            violation.get('severity', 'Low'),
            violation.get('description', '')
        ))
        
        conn.commit()
        conn.close()
    
    def save_audit_log(self, log_entry: Dict):
        """Save an audit log entry."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO audit_logs (log_id, event_type, description, user)
            VALUES (?, ?, ?, ?)
        ''', (
            log_entry.get('log_id', ''),
            log_entry.get('event_type', ''),
            log_entry.get('description', ''),
            log_entry.get('user', 'System')
        ))
        
        conn.commit()
        conn.close()
    
    def get_violations(self, status: str = None, limit: int = 100) -> List[Dict]:
        """Get violations."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if status:
            cursor.execute('SELECT * FROM violations WHERE status = ? ORDER BY detected_at DESC LIMIT ?', (status, limit))
        else:
            cursor.execute('SELECT * FROM violations ORDER BY detected_at DESC LIMIT ?', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_audit_logs(self, limit: int = 100) -> List[Dict]:
        """Get audit logs."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]

# Global database instance
compliance_db = ComplianceDatabase()
