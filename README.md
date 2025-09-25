# Data Analysis Learning Platform

A Streamlit-based application for learning data analysis through interactive script execution and database connectivity.

## Features

- 🗄️ **Database Connectivity**: Connect to SQLite databases (extensible to other databases)
- 📊 **Script Management**: Dynamically load and execute analysis scripts from a dedicated folder
- 🎨 **Interactive Interface**: Clean Streamlit web interface for easy navigation
- 📈 **Data Visualization**: Built-in support for multiple visualization libraries
- 🔧 **Modular Design**: Easy to extend with new functionality

## Project Structure

```
important-program/
├── app.py                  # Main Streamlit application
├── scripts/               # Your data analysis scripts go here
├── data/                  # Data files and databases
├── config/               # Configuration files
├── utils/                # Utility functions
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Getting Started

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application**:
   ```bash
   streamlit run app.py
   ```

3. **Add your scripts**: Place your data analysis scripts in the `scripts/` folder and they'll automatically appear in the application.

## Adding Scripts

Scripts should be Python files that follow this basic structure:

```python
import streamlit as st
import pandas as pd

def main():
    st.write("Your analysis here")
    # Your data analysis code

if __name__ == "__main__":
    main()
```

## Database Connection

The application supports SQLite databases by default. You can extend it to support other databases by modifying the database utilities.

## Learning Path

This application is designed to help you learn data analysis by:
1. Loading data from various sources
2. Cleaning and preprocessing data
3. Performing exploratory data analysis
4. Creating visualizations
5. Building data pipelines

Happy learning! 🚀