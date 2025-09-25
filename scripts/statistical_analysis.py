"""
Simple statistics and summary script
Calculate basic statistical measures and summaries
"""

import streamlit as st
import pandas as pd
import numpy as np

def main():
    st.title("📊 Statistical Analysis")
    st.markdown("Perform basic statistical analysis on your data.")
    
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
    selected_table = st.selectbox("Select a table to analyze:", tables)
    
    if selected_table:
        # Load data
        df = db_manager.query(f"SELECT * FROM {selected_table}")
        
        if df is not None and not df.empty:
            st.subheader(f"📋 Analysis of {selected_table}")
            
            # Basic info
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Rows", len(df))
            with col2:
                st.metric("Total Columns", len(df.columns))
            with col3:
                numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
                st.metric("Numeric Columns", len(numeric_cols))
            with col4:
                text_cols = df.select_dtypes(include=['object']).columns.tolist()
                st.metric("Text Columns", len(text_cols))
            
            # Numeric column analysis
            if numeric_cols:
                st.subheader("🔢 Numeric Columns Analysis")
                
                selected_numeric = st.multiselect(
                    "Select numeric columns to analyze:",
                    numeric_cols,
                    default=numeric_cols[:3]  # Default to first 3
                )
                
                if selected_numeric:
                    # Descriptive statistics
                    st.write("**Descriptive Statistics:**")
                    desc_stats = df[selected_numeric].describe()
                    st.dataframe(desc_stats)
                    
                    # Individual column analysis
                    st.write("**Individual Column Analysis:**")
                    for col in selected_numeric:
                        with st.expander(f"📈 {col}"):
                            col_data = df[col].dropna()
                            
                            if len(col_data) > 0:
                                # Basic stats
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("Mean", f"{col_data.mean():.2f}")
                                    st.metric("Median", f"{col_data.median():.2f}")
                                with col2:
                                    st.metric("Std Dev", f"{col_data.std():.2f}")
                                    st.metric("Variance", f"{col_data.var():.2f}")
                                with col3:
                                    st.metric("Min", f"{col_data.min():.2f}")
                                    st.metric("Max", f"{col_data.max():.2f}")
                                
                                # Quartiles
                                st.write("**Quartiles:**")
                                quartiles = col_data.quantile([0.25, 0.5, 0.75])
                                q_col1, q_col2, q_col3 = st.columns(3)
                                with q_col1:
                                    st.metric("Q1 (25%)", f"{quartiles[0.25]:.2f}")
                                with q_col2:
                                    st.metric("Q2 (50%)", f"{quartiles[0.5]:.2f}")
                                with q_col3:
                                    st.metric("Q3 (75%)", f"{quartiles[0.75]:.2f}")
                                
                                # Distribution info
                                st.write("**Distribution Info:**")
                                skewness = col_data.skew()
                                kurtosis = col_data.kurtosis()
                                
                                dist_col1, dist_col2 = st.columns(2)
                                with dist_col1:
                                    st.metric("Skewness", f"{skewness:.3f}")
                                    if abs(skewness) < 0.5:
                                        st.success("Distribution is approximately symmetric")
                                    elif skewness > 0:
                                        st.info("Distribution is right-skewed")
                                    else:
                                        st.info("Distribution is left-skewed")
                                
                                with dist_col2:
                                    st.metric("Kurtosis", f"{kurtosis:.3f}")
                                    if abs(kurtosis) < 0.5:
                                        st.success("Normal-like tail behavior")
                                    elif kurtosis > 0:
                                        st.info("Heavy tails (more outliers)")
                                    else:
                                        st.info("Light tails (fewer outliers)")
                            else:
                                st.warning(f"No valid data in column {col}")
            
            # Categorical column analysis
            if text_cols:
                st.subheader("📝 Categorical Columns Analysis")
                
                selected_categorical = st.multiselect(
                    "Select categorical columns to analyze:",
                    text_cols,
                    default=text_cols[:2]  # Default to first 2
                )
                
                if selected_categorical:
                    for col in selected_categorical:
                        with st.expander(f"📊 {col}"):
                            col_data = df[col].dropna()
                            
                            if len(col_data) > 0:
                                # Basic info
                                unique_count = col_data.nunique()
                                most_common = col_data.mode()[0] if not col_data.mode().empty else "N/A"
                                
                                info_col1, info_col2 = st.columns(2)
                                with info_col1:
                                    st.metric("Unique Values", unique_count)
                                    st.metric("Most Common", str(most_common))
                                
                                with info_col2:
                                    missing_pct = (df[col].isnull().sum() / len(df)) * 100
                                    st.metric("Missing %", f"{missing_pct:.1f}%")
                                
                                # Value counts
                                st.write("**Value Distribution:**")
                                value_counts = col_data.value_counts().head(10)
                                
                                # Create a simple bar chart using st.bar_chart
                                if not value_counts.empty:
                                    chart_data = pd.DataFrame({
                                        'Count': value_counts.values
                                    }, index=value_counts.index)
                                    st.bar_chart(chart_data)
                                    
                                    # Show top values table
                                    st.write("**Top 10 Values:**")
                                    top_values = pd.DataFrame({
                                        'Value': value_counts.index,
                                        'Count': value_counts.values,
                                        'Percentage': (value_counts.values / len(col_data) * 100).round(2)
                                    })
                                    st.dataframe(top_values)
                            else:
                                st.warning(f"No valid data in column {col}")
            
            # Correlation analysis for numeric columns
            if len(numeric_cols) > 1:
                st.subheader("🔗 Correlation Analysis")
                
                corr_matrix = df[numeric_cols].corr()
                
                # Find strong correlations
                st.write("**Strong Correlations (|r| > 0.7):**")
                strong_corr = []
                for i in range(len(corr_matrix.columns)):
                    for j in range(i+1, len(corr_matrix.columns)):
                        corr_val = corr_matrix.iloc[i, j]
                        if abs(corr_val) > 0.7:
                            strong_corr.append({
                                'Column 1': corr_matrix.columns[i],
                                'Column 2': corr_matrix.columns[j],
                                'Correlation': round(corr_val, 3)
                            })
                
                if strong_corr:
                    st.dataframe(pd.DataFrame(strong_corr))
                else:
                    st.info("No strong correlations found (threshold: |r| > 0.7)")
                
                # Show correlation matrix
                st.write("**Correlation Matrix:**")
                st.dataframe(corr_matrix.round(3))
        
        else:
            st.warning(f"No data found in table '{selected_table}'")
    
    st.markdown("---")
    st.markdown("💡 **Remember**: Statistics are just the beginning - always visualize your data too!")

if __name__ == "__main__":
    main()