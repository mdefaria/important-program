import streamlit as st
import os
import sys
import importlib.util
from pathlib import Path
import sqlite3
import pandas as pd
from utils.database import DatabaseManager
from utils.script_loader import ScriptLoader

# Configure page
st.set_page_config(
    page_title="Data Analysis Learning Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'db_manager' not in st.session_state:
    st.session_state.db_manager = DatabaseManager()

if 'script_loader' not in st.session_state:
    st.session_state.script_loader = ScriptLoader()

def main():
    # Title and header
    st.title("📊 Data Analysis Learning Platform")
    st.markdown("---")
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    
    # Database section
    st.sidebar.subheader("🗄️ Database")
    database_tab, script_tab, analysis_tab = st.tabs(["Database", "Scripts", "Analysis"])
    
    with database_tab:
        show_database_interface()
    
    with script_tab:
        show_script_interface()
    
    with analysis_tab:
        show_analysis_interface()

def show_database_interface():
    st.header("🗄️ Database Connection")
    
    # Initialize or load saved connection info
    if 'saved_db_config' not in st.session_state:
        st.session_state.saved_db_config = None
    
    # Check if we have saved config and offer to reconnect
    if st.session_state.saved_db_config and not st.session_state.db_manager.is_connected():
        config = st.session_state.saved_db_config
        st.info(f"💾 Found saved connection: {config.get('display_name', 'Unknown')}")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("🔄 Reconnect with saved settings"):
                # For PostgreSQL, we need to ask for password again
                if config['db_type'] == 'postgres':
                    password = st.text_input("Enter password to reconnect:", type="password", key="reconnect_password")
                    if password:
                        reconnect_params = config['params'].copy()
                        if config.get('use_conn_str'):
                            # Reconstruct connection string with password
                            conn_str = reconnect_params.get('conn_str_template', '')
                            reconnect_params['conn_str'] = conn_str.replace('PASSWORD_PLACEHOLDER', password)
                        else:
                            reconnect_params['password'] = password
                        
                        if st.session_state.db_manager.connect("postgres", **reconnect_params):
                            st.success("✅ Reconnected successfully!")
                            st.rerun()
                else:
                    # SQLite doesn't need password
                    if st.session_state.db_manager.connect("sqlite", **config['params']):
                        st.success("✅ Reconnected successfully!")
                        st.rerun()
        
        with col2:
            if st.button("🗑️ Clear saved settings"):
                st.session_state.saved_db_config = None
                st.success("Saved settings cleared")
                st.rerun()
        
        st.markdown("---")
        st.subheader("Or create a new connection:")
    
    # Database type selector
    default_db_type = "SQLite"
    if st.session_state.saved_db_config:
        default_db_type = "PostgreSQL" if st.session_state.saved_db_config['db_type'] == 'postgres' else "SQLite"
    
    db_type = st.radio(
        "Database Type",
        options=["SQLite", "PostgreSQL"],
        horizontal=True,
        index=0 if default_db_type == "SQLite" else 1
    )

    db_params = {}
    if db_type == "SQLite":
        col1, col2 = st.columns([3, 1])
        with col1:
            default_path = "data/sample.db"
            if st.session_state.saved_db_config and st.session_state.saved_db_config['db_type'] == 'sqlite':
                default_path = st.session_state.saved_db_config['params'].get('db_path', default_path)
            
            db_file = st.text_input(
                "Database File Path",
                value=default_path,
                help="Path to your SQLite database file"
            )
            db_params["db_path"] = db_file
        with col2:
            if st.button("Create New DB"):
                if st.session_state.db_manager.create_database(db_file):
                    st.success(f"Created database: {db_file}")
                else:
                    st.error("Failed to create database")
    elif db_type == "PostgreSQL":
        # Load defaults from saved config if available
        defaults = {}
        use_conn_str_default = False
        if st.session_state.saved_db_config and st.session_state.saved_db_config['db_type'] == 'postgres':
            defaults = st.session_state.saved_db_config['params']
            use_conn_str_default = st.session_state.saved_db_config.get('use_conn_str', False)
        
        use_conn_str = st.checkbox("Use connection string instead of fields?", value=use_conn_str_default)
        if use_conn_str:
            default_conn_str = "postgresql://user:password@localhost:5432/dbname"
            if defaults.get('conn_str_template'):
                default_conn_str = defaults['conn_str_template']
            
            db_params["conn_str"] = st.text_input("PostgreSQL Connection String", value=default_conn_str)
        else:
            db_params["host"] = st.text_input("Host", value=defaults.get("host", "localhost"))
            db_params["port"] = st.number_input("Port", value=defaults.get("port", 5432), step=1)
            db_params["user"] = st.text_input("User", value=defaults.get("user", "postgres"))
            db_params["password"] = st.text_input("Password", type="password")
            db_params["dbname"] = st.text_input("Database Name", value=defaults.get("dbname", "postgres"))

    # Connection status
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Connect to Database"):
            if db_type == "SQLite":
                connected = st.session_state.db_manager.connect("sqlite", **db_params)
                if connected:
                    # Save SQLite config
                    st.session_state.saved_db_config = {
                        'db_type': 'sqlite',
                        'params': db_params,
                        'display_name': f"SQLite: {db_params['db_path']}"
                    }
            else:
                connected = st.session_state.db_manager.connect("postgres", **db_params)
                if connected:
                    # Save PostgreSQL config (without password)
                    safe_params = db_params.copy()
                    conn_str_template = None
                    
                    if 'conn_str' in safe_params:
                        # Replace password in connection string with placeholder
                        conn_str = safe_params['conn_str']
                        import re
                        # Match password in connection string
                        pattern = r'(:)([^@:]+)(@)'
                        if re.search(pattern, conn_str):
                            conn_str_template = re.sub(pattern, r'\1PASSWORD_PLACEHOLDER\3', conn_str)
                        safe_params['conn_str_template'] = conn_str_template
                        del safe_params['conn_str']
                    else:
                        # Remove password from individual fields
                        safe_params.pop('password', None)
                    
                    display_name = f"PostgreSQL: {safe_params.get('host', 'localhost')}:{safe_params.get('port', 5432)}/{safe_params.get('dbname', 'postgres')}"
                    
                    st.session_state.saved_db_config = {
                        'db_type': 'postgres',
                        'params': safe_params,
                        'use_conn_str': use_conn_str,
                        'display_name': display_name
                    }
    
    with col2:
        if st.button("Disconnect"):
            st.session_state.db_manager.disconnect()
            st.success("Disconnected from database")
            st.rerun()
    
    # Show connection status and database info
    if st.session_state.db_manager.is_connected():
        st.success("✅ Connected to database successfully!")
        
        # Show database info
        tables = st.session_state.db_manager.get_tables()
        if tables:
            st.subheader("Database Tables")
            for table in tables:
                with st.expander(f"Table: {table}"):
                    try:
                        df = st.session_state.db_manager.query(f"SELECT * FROM {table} LIMIT 10")
                        if not df.empty:
                            st.dataframe(df)
                            st.write(f"Total rows: {len(st.session_state.db_manager.query(f'SELECT * FROM {table}'))}")
                        else:
                            st.write("No data in this table")
                    except Exception as e:
                        st.error(f"Error reading table: {e}")
        else:
            st.info("No tables found in database")
    
    # Query interface
    if st.session_state.db_manager.is_connected():
        st.subheader("SQL Query Interface")
        query = st.text_area(
            "Enter SQL Query:",
            height=100,
            placeholder="SELECT * FROM your_table LIMIT 10;"
        )
        
        if st.button("Execute Query"):
            if query.strip():
                try:
                    result = st.session_state.db_manager.query(query)
                    if result is not None and not result.empty:
                        st.dataframe(result)
                        st.success(f"Query executed successfully! {len(result)} rows returned.")
                    else:
                        st.info("Query executed successfully (no results returned)")
                except Exception as e:
                    st.error(f"Query error: {e}")
            else:
                st.warning("Please enter a query")

def show_script_interface():
    st.header("📜 Data Analysis Scripts")
    
    # Load available scripts
    scripts = st.session_state.script_loader.get_available_scripts()
    
    if not scripts:
        st.info("No scripts found in the 'scripts' folder. Add some Python scripts to get started!")
        
        with st.expander("📝 How to add scripts"):
            st.markdown("""
            1. Create a `.py` file in the `scripts/` folder
            2. Include a `main()` function that contains your analysis
            3. Use Streamlit functions for display (st.write, st.plotly_chart, etc.)
            4. The script will automatically appear in the list below
            
            **Example script structure:**
            ```python
            import streamlit as st
            import pandas as pd
            
            def main():
                st.write("# My Analysis")
                # Your analysis code here
            
            if __name__ == "__main__":
                main()
            ```
            """)
    else:
        # Script selection
        st.subheader("Available Scripts")
        
        for script_name, script_path in scripts.items():
            with st.expander(f"🔧 {script_name}"):
                # Show script description if available
                description = st.session_state.script_loader.get_script_description(script_path)
                st.write(description)
                
                # Full width button
                if st.button(f"Run {script_name}", key=f"run_{script_name}"):
                    run_script(script_path, script_name)

def show_analysis_interface():
    st.header("📈 Analysis Dashboard")
    
    if not st.session_state.db_manager.is_connected():
        st.warning("Please connect to a database first to see analysis options")
        return
    
    # Quick stats
    st.subheader("Database Overview")
    tables = st.session_state.db_manager.get_tables()
    
    if tables:
        cols = st.columns(len(tables))
        for i, table in enumerate(tables):
            with cols[i]:
                try:
                    count = st.session_state.db_manager.query(f"SELECT COUNT(*) as count FROM {table}")
                    st.metric(f"{table}", count.iloc[0]['count'] if not count.empty else 0)
                except:
                    st.metric(f"{table}", "Error")
    
    # Sample data preview
    st.subheader("Sample Data")
    if tables:
        selected_table = st.selectbox("Select table to preview:", tables)
        if selected_table:
            try:
                sample_data = st.session_state.db_manager.query(f"SELECT * FROM {selected_table} LIMIT 100")
                if not sample_data.empty:
                    st.dataframe(sample_data, height=300)
                else:
                    st.info("No data in selected table")
            except Exception as e:
                st.error(f"Error loading data: {e}")

def run_script(script_path: str, script_name: str):
    """Execute a selected script"""
    try:
        st.subheader(f"🚀 Running: {script_name}")
        
        # Create a separate container for script output
        with st.container():
            # Load and execute the script
            success = st.session_state.script_loader.execute_script(script_path)
            
            if success:
                st.success(f"✅ {script_name} executed successfully!")
            else:
                st.error(f"❌ Error executing {script_name}")
                
    except Exception as e:
        st.error(f"Error running script: {str(e)}")

if __name__ == "__main__":
    main()