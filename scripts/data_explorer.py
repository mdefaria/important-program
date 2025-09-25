"""
Basic data loading and exploration script
Shows how to connect to database and display basic information
"""

import streamlit as st
import pandas as pd
import plotly.express as px

def main():
    st.title("📊 Data Explorer")
    st.markdown("This script demonstrates basic data loading and exploration techniques.")
    
    # Check if database is connected
    if not st.session_state.get('db_manager') or not st.session_state.db_manager.is_connected():
        st.error("❌ Please connect to a database first in the Database tab")
        return
    
    db_manager = st.session_state.db_manager
    
    # Get available tables
    tables = db_manager.get_tables()
    if not tables:
        st.warning("No tables found in the connected database")
        return
    
    st.subheader("🗄️ Database Tables")
    for table in tables:
        st.write(f"**{table}**")
    
    # Table selection
    st.subheader("📋 Table Analysis")
    selected_table = st.selectbox("Select a table to analyze:", tables)
    
    if selected_table:
        # Load data
        with st.spinner(f"Loading data from {selected_table}..."):
            df = db_manager.query(f"SELECT * FROM {selected_table}")
        
        if df is not None and not df.empty:
            # Basic information
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Rows", len(df))
            with col2:
                st.metric("Total Columns", len(df.columns))
            with col3:
                st.metric("Memory Usage", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB")
            
            # Data preview
            st.subheader("📖 Data Preview")
            st.dataframe(df.head(10))
            
            # Data types
            st.subheader("🔍 Column Information")
            col_info = pd.DataFrame({
                'Column': df.columns,
                'Data Type': df.dtypes,
                'Non-Null Count': df.count(),
                'Null Count': df.isnull().sum(),
                'Unique Values': df.nunique()
            })
            st.dataframe(col_info)
            
            # Basic statistics for numeric columns
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            if numeric_cols:
                st.subheader("📈 Numeric Column Statistics")
                st.dataframe(df[numeric_cols].describe())
            
            # Show sample unique values for categorical columns
            categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
            if categorical_cols:
                st.subheader("📝 Categorical Column Samples")
                for col in categorical_cols[:3]:  # Show first 3 categorical columns
                    unique_values = df[col].unique()[:10]  # First 10 unique values
                    st.write(f"**{col}**: {', '.join(map(str, unique_values))}")
                    if len(df[col].unique()) > 10:
                        st.write(f"... and {len(df[col].unique()) - 10} more unique values")
        else:
            st.warning(f"No data found in table '{selected_table}'")
    
    st.markdown("---")
    st.markdown("💡 **Next Steps**: Try the Data Cleaning or Visualization scripts to process this data further!")

if __name__ == "__main__":
    main()