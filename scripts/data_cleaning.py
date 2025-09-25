"""
Data cleaning and preprocessing script
Demonstrates common data cleaning techniques and transformations
"""

import streamlit as st
import pandas as pd
import numpy as np

def main():
    st.title("🧹 Data Cleaning Workshop")
    st.markdown("Learn data cleaning techniques with interactive examples.")
    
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
    
    # Table selection
    selected_table = st.selectbox("Select a table to clean:", tables)
    
    if selected_table:
        # Load data
        df = db_manager.query(f"SELECT * FROM {selected_table}")
        
        if df is not None and not df.empty:
            st.subheader("🔍 Original Data")
            st.dataframe(df)
            
            # Data quality assessment
            st.subheader("📊 Data Quality Assessment")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Missing Values:**")
                missing_data = df.isnull().sum()
                missing_data = missing_data[missing_data > 0]
                if not missing_data.empty:
                    st.dataframe(missing_data.to_frame('Missing Count'))
                else:
                    st.success("✅ No missing values found!")
            
            with col2:
                st.write("**Duplicate Rows:**")
                duplicate_count = df.duplicated().sum()
                st.metric("Duplicate Rows", duplicate_count)
                if duplicate_count > 0:
                    st.warning(f"Found {duplicate_count} duplicate rows")
                else:
                    st.success("✅ No duplicate rows found!")
            
            # Data cleaning operations
            st.subheader("🛠️ Cleaning Operations")
            
            # Initialize cleaned dataframe
            cleaned_df = df.copy()
            
            # Remove duplicates
            if st.checkbox("Remove duplicate rows"):
                before_count = len(cleaned_df)
                cleaned_df = cleaned_df.drop_duplicates()
                after_count = len(cleaned_df)
                st.info(f"Removed {before_count - after_count} duplicate rows")
            
            # Handle missing values
            if not cleaned_df.isnull().sum().sum() == 0:
                st.write("**Handle Missing Values:**")
                
                missing_cols = cleaned_df.columns[cleaned_df.isnull().any()].tolist()
                
                for col in missing_cols:
                    col_type = str(cleaned_df[col].dtype)
                    missing_count = cleaned_df[col].isnull().sum()
                    
                    st.write(f"**{col}** ({col_type}) - {missing_count} missing values:")
                    
                    if 'int' in col_type or 'float' in col_type:
                        # Numeric column
                        option = st.selectbox(
                            f"How to handle missing values in {col}?",
                            ["Keep as is", "Fill with mean", "Fill with median", "Fill with 0", "Drop rows"],
                            key=f"missing_{col}"
                        )
                        
                        if option == "Fill with mean":
                            cleaned_df[col].fillna(cleaned_df[col].mean(), inplace=True)
                        elif option == "Fill with median":
                            cleaned_df[col].fillna(cleaned_df[col].median(), inplace=True)
                        elif option == "Fill with 0":
                            cleaned_df[col].fillna(0, inplace=True)
                        elif option == "Drop rows":
                            cleaned_df = cleaned_df.dropna(subset=[col])
                    
                    else:
                        # Text column
                        option = st.selectbox(
                            f"How to handle missing values in {col}?",
                            ["Keep as is", "Fill with 'Unknown'", "Fill with most common", "Drop rows"],
                            key=f"missing_{col}"
                        )
                        
                        if option == "Fill with 'Unknown'":
                            cleaned_df[col].fillna('Unknown', inplace=True)
                        elif option == "Fill with most common":
                            most_common = cleaned_df[col].mode()[0] if not cleaned_df[col].mode().empty else 'Unknown'
                            cleaned_df[col].fillna(most_common, inplace=True)
                        elif option == "Drop rows":
                            cleaned_df = cleaned_df.dropna(subset=[col])
            
            # Data type conversions
            st.write("**Data Type Conversions:**")
            for col in cleaned_df.columns:
                current_type = str(cleaned_df[col].dtype)
                
                if current_type == 'object':
                    # Check if it could be converted to numeric or datetime
                    sample_values = cleaned_df[col].dropna().head().tolist()
                    
                    if st.checkbox(f"Convert {col} to datetime", key=f"datetime_{col}"):
                        try:
                            cleaned_df[col] = pd.to_datetime(cleaned_df[col], errors='coerce')
                            st.success(f"✅ Converted {col} to datetime")
                        except Exception as e:
                            st.error(f"❌ Failed to convert {col} to datetime: {e}")
                    
                    elif st.checkbox(f"Convert {col} to numeric", key=f"numeric_{col}"):
                        try:
                            cleaned_df[col] = pd.to_numeric(cleaned_df[col], errors='coerce')
                            st.success(f"✅ Converted {col} to numeric")
                        except Exception as e:
                            st.error(f"❌ Failed to convert {col} to numeric: {e}")
            
            # Show cleaned data
            st.subheader("✨ Cleaned Data")
            st.dataframe(cleaned_df)
            
            # Cleaning summary
            st.subheader("📋 Cleaning Summary")
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Original Rows", len(df))
                st.metric("Original Columns", len(df.columns))
                st.metric("Original Missing Values", df.isnull().sum().sum())
            
            with col2:
                st.metric("Cleaned Rows", len(cleaned_df))
                st.metric("Cleaned Columns", len(cleaned_df.columns))
                st.metric("Remaining Missing Values", cleaned_df.isnull().sum().sum())
            
            # Option to save cleaned data
            if st.button("💾 Save Cleaned Data to New Table"):
                new_table_name = f"{selected_table}_cleaned"
                try:
                    cleaned_df.to_sql(new_table_name, db_manager.connection, if_exists='replace', index=False)
                    st.success(f"✅ Cleaned data saved as table: {new_table_name}")
                except Exception as e:
                    st.error(f"❌ Failed to save cleaned data: {e}")
        
        else:
            st.warning(f"No data found in table '{selected_table}'")
    
    st.markdown("---")
    st.markdown("💡 **Tip**: Good data cleaning is the foundation of reliable data analysis!")

if __name__ == "__main__":
    main()