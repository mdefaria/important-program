"""
Data visualization script
Create interactive charts and graphs to explore your data
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt

def main():
    st.title("📈 Data Visualization Studio")
    st.markdown("Create beautiful, interactive visualizations from your data.")
    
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
    selected_table = st.selectbox("Select a table to visualize:", tables)
    
    if selected_table:
        # Load data
        df = db_manager.query(f"SELECT * FROM {selected_table}")
        
        if df is not None and not df.empty:
            # Show data preview
            with st.expander("📊 Data Preview"):
                st.dataframe(df.head())
            
            # Chart type selection
            st.subheader("🎨 Chart Configuration")
            
            chart_type = st.selectbox(
                "Select chart type:",
                ["Bar Chart", "Line Chart", "Scatter Plot", "Histogram", "Box Plot", "Heatmap", "Pie Chart"]
            )
            
            # Get column types
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
            all_cols = df.columns.tolist()
            
            # Chart-specific configurations
            if chart_type == "Bar Chart":
                create_bar_chart(df, categorical_cols, numeric_cols)
            
            elif chart_type == "Line Chart":
                create_line_chart(df, all_cols, numeric_cols)
            
            elif chart_type == "Scatter Plot":
                create_scatter_plot(df, numeric_cols, all_cols)
            
            elif chart_type == "Histogram":
                create_histogram(df, numeric_cols)
            
            elif chart_type == "Box Plot":
                create_box_plot(df, numeric_cols, categorical_cols)
            
            elif chart_type == "Heatmap":
                create_heatmap(df, numeric_cols)
            
            elif chart_type == "Pie Chart":
                create_pie_chart(df, categorical_cols, numeric_cols)
        
        else:
            st.warning(f"No data found in table '{selected_table}'")
    
    st.markdown("---")
    st.markdown("💡 **Tip**: Different chart types reveal different patterns in your data. Try multiple visualizations!")

def create_bar_chart(df, categorical_cols, numeric_cols):
    if not categorical_cols or not numeric_cols:
        st.warning("Need both categorical and numeric columns for bar chart")
        return
    
    col1, col2 = st.columns(2)
    with col1:
        x_col = st.selectbox("X-axis (categories):", categorical_cols)
    with col2:
        y_col = st.selectbox("Y-axis (values):", numeric_cols)
    
    if x_col and y_col:
        # Aggregate data
        chart_data = df.groupby(x_col)[y_col].sum().reset_index()
        
        fig = px.bar(chart_data, x=x_col, y=y_col, 
                    title=f"{y_col} by {x_col}")
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

def create_line_chart(df, all_cols, numeric_cols):
    if not numeric_cols:
        st.warning("Need numeric columns for line chart")
        return
    
    col1, col2 = st.columns(2)
    with col1:
        x_col = st.selectbox("X-axis:", all_cols)
    with col2:
        y_col = st.selectbox("Y-axis:", numeric_cols)
    
    if x_col and y_col:
        fig = px.line(df, x=x_col, y=y_col, 
                     title=f"{y_col} over {x_col}")
        st.plotly_chart(fig, use_container_width=True)

def create_scatter_plot(df, numeric_cols, all_cols):
    if len(numeric_cols) < 2:
        st.warning("Need at least 2 numeric columns for scatter plot")
        return
    
    col1, col2, col3 = st.columns(3)
    with col1:
        x_col = st.selectbox("X-axis:", numeric_cols)
    with col2:
        y_col = st.selectbox("Y-axis:", [col for col in numeric_cols if col != x_col])
    with col3:
        color_col = st.selectbox("Color by (optional):", ["None"] + all_cols)
    
    if x_col and y_col:
        color_param = None if color_col == "None" else color_col
        fig = px.scatter(df, x=x_col, y=y_col, color=color_param,
                        title=f"{y_col} vs {x_col}")
        st.plotly_chart(fig, use_container_width=True)

def create_histogram(df, numeric_cols):
    if not numeric_cols:
        st.warning("Need numeric columns for histogram")
        return
    
    col = st.selectbox("Select column:", numeric_cols)
    
    if col:
        fig = px.histogram(df, x=col, 
                          title=f"Distribution of {col}")
        st.plotly_chart(fig, use_container_width=True)
        
        # Add statistics
        st.subheader("📊 Statistics")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Mean", f"{df[col].mean():.2f}")
        with col2:
            st.metric("Median", f"{df[col].median():.2f}")
        with col3:
            st.metric("Std Dev", f"{df[col].std():.2f}")
        with col4:
            st.metric("Range", f"{df[col].max() - df[col].min():.2f}")

def create_box_plot(df, numeric_cols, categorical_cols):
    if not numeric_cols:
        st.warning("Need numeric columns for box plot")
        return
    
    col1, col2 = st.columns(2)
    with col1:
        y_col = st.selectbox("Y-axis (numeric):", numeric_cols)
    with col2:
        x_col = st.selectbox("Group by (optional):", ["None"] + categorical_cols)
    
    if y_col:
        x_param = None if x_col == "None" else x_col
        fig = px.box(df, y=y_col, x=x_param,
                    title=f"Box Plot of {y_col}")
        st.plotly_chart(fig, use_container_width=True)

def create_heatmap(df, numeric_cols):
    if len(numeric_cols) < 2:
        st.warning("Need at least 2 numeric columns for heatmap")
        return
    
    # Calculate correlation matrix
    corr_matrix = df[numeric_cols].corr()
    
    fig = px.imshow(corr_matrix, 
                   title="Correlation Heatmap",
                   color_continuous_scale='RdBu',
                   aspect='auto')
    st.plotly_chart(fig, use_container_width=True)

def create_pie_chart(df, categorical_cols, numeric_cols):
    if not categorical_cols:
        st.warning("Need categorical columns for pie chart")
        return
    
    col1, col2 = st.columns(2)
    with col1:
        cat_col = st.selectbox("Categories:", categorical_cols)
    with col2:
        value_col = st.selectbox("Values (optional):", ["Count"] + numeric_cols)
    
    if cat_col:
        if value_col == "Count":
            # Count occurrences
            chart_data = df[cat_col].value_counts().reset_index()
            chart_data.columns = [cat_col, 'count']
            fig = px.pie(chart_data, values='count', names=cat_col,
                        title=f"Distribution of {cat_col}")
        else:
            # Sum values by category
            chart_data = df.groupby(cat_col)[value_col].sum().reset_index()
            fig = px.pie(chart_data, values=value_col, names=cat_col,
                        title=f"{value_col} by {cat_col}")
        
        st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()