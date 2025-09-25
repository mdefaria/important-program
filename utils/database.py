import sqlite3
import psycopg2
import psycopg2.extras
import pandas as pd
import os
from pathlib import Path
import streamlit as st
from typing import Optional, List, Union

class DatabaseManager:
    """Manages database connections and operations (SQLite and PostgreSQL)"""
    def __init__(self):
        self.connection = None
        self.db_type = None
        self.db_params = None

    def connect(self, db_type: str, **kwargs) -> bool:
        """Connect to a database (SQLite or PostgreSQL)"""
        try:
            self.disconnect()
            if db_type == "sqlite":
                db_path = kwargs.get("db_path")
                os.makedirs(os.path.dirname(db_path), exist_ok=True)
                self.connection = sqlite3.connect(db_path, check_same_thread=False)
                self.db_type = "sqlite"
                self.db_params = {"db_path": db_path}
            elif db_type == "postgres":
                conn_str = kwargs.get("conn_str")
                if conn_str:
                    self.connection = psycopg2.connect(conn_str, cursor_factory=psycopg2.extras.RealDictCursor)
                else:
                    self.connection = psycopg2.connect(
                        host=kwargs.get("host"),
                        port=kwargs.get("port", 5432),
                        user=kwargs.get("user"),
                        password=kwargs.get("password"),
                        dbname=kwargs.get("dbname"),
                        cursor_factory=psycopg2.extras.RealDictCursor
                    )
                self.db_type = "postgres"
                self.db_params = kwargs
            else:
                st.error("Unsupported database type")
                return False
            return True
        except Exception as e:
            st.error(f"Database connection failed: {e}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            self.connection = None
            self.db_type = None
            self.db_params = None
    
    def is_connected(self) -> bool:
        """Check if database is connected"""
        return self.connection is not None
    
    def create_database(self, db_path: str) -> bool:
        """Create a new SQLite database with sample tables (for SQLite only)"""
        try:
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            # ...existing code...
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            st.error(f"Failed to create database: {e}")
            return False
    
    def query(self, sql: str, params=None) -> Optional[pd.DataFrame]:
        """Execute a SQL query and return results as DataFrame"""
        if not self.is_connected():
            st.error("No database connection")
            return None
        try:
            if self.db_type == "sqlite":
                if params:
                    df = pd.read_sql_query(sql, self.connection, params=params)
                else:
                    df = pd.read_sql_query(sql, self.connection)
                return df
            elif self.db_type == "postgres":
                df = pd.read_sql_query(sql, self.connection, params=params)
                return df
            else:
                st.error("Unsupported database type for query")
                return None
        except Exception as e:
            st.error(f"Query execution failed: {e}")
            return None
    
    def execute(self, sql: str, params=None) -> bool:
        """Execute a SQL command (INSERT, UPDATE, DELETE)"""
        if not self.is_connected():
            st.error("No database connection")
            return False
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            self.connection.commit()
            return True
        except Exception as e:
            st.error(f"Command execution failed: {e}")
            return False
    
    def get_tables(self) -> List[str]:
        """Get list of tables in the database"""
        if not self.is_connected():
            return []
        try:
            cursor = self.connection.cursor()
            if self.db_type == "sqlite":
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = [row[0] for row in cursor.fetchall()]
            elif self.db_type == "postgres":
                cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
                rows = cursor.fetchall()
                # Handle both RealDictCursor and tuple cursor
                if rows and isinstance(rows[0], dict):
                    tables = [row['table_name'] for row in rows]
                else:
                    tables = [row[0] for row in rows]
            else:
                st.error("Unsupported database type for get_tables")
                return []
            return tables
        except Exception as e:
            st.error(f"Failed to get tables: {e}")
            return []
    
    def get_table_info(self, table_name: str) -> Optional[pd.DataFrame]:
        """Get information about table columns"""
        if not self.is_connected():
            return None
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            if columns:
                df = pd.DataFrame(columns, columns=['cid', 'name', 'type', 'notnull', 'dflt_value', 'pk'])
                return df
            return None
        except Exception as e:
            st.error(f"Failed to get table info: {e}")
            return None
    
    def import_csv(self, csv_path: str, table_name: str, if_exists: str = 'replace') -> bool:
        """Import CSV file into database table"""
        if not self.is_connected():
            st.error("No database connection")
            return False
        
        try:
            df = pd.read_csv(csv_path)
            df.to_sql(table_name, self.connection, if_exists=if_exists, index=False)
            return True
        except Exception as e:
            st.error(f"CSV import failed: {e}")
            return False
    
    def export_csv(self, table_name: str, csv_path: str) -> bool:
        """Export database table to CSV file"""
        if not self.is_connected():
            st.error("No database connection")
            return False
        
        try:
            df = self.query(f"SELECT * FROM {table_name}")
            if df is not None:
                df.to_csv(csv_path, index=False)
                return True
            return False
        except Exception as e:
            st.error(f"CSV export failed: {e}")
            return False