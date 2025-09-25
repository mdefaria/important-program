import os
import sys
import importlib.util
import streamlit as st
from pathlib import Path
from typing import Dict, Optional
import ast

class ScriptLoader:
    """Handles loading and execution of data analysis scripts"""
    
    def __init__(self, scripts_dir: str = "scripts"):
        self.scripts_dir = Path(scripts_dir)
        self.scripts_dir.mkdir(exist_ok=True)
    
    def get_available_scripts(self) -> Dict[str, str]:
        """Get all Python scripts in the scripts directory"""
        scripts = {}
        
        if not self.scripts_dir.exists():
            return scripts
        
        for script_file in self.scripts_dir.glob("*.py"):
            if script_file.name.startswith("__"):
                continue  # Skip __init__.py and similar files
            
            script_name = script_file.stem.replace("_", " ").title()
            scripts[script_name] = str(script_file)
        
        return scripts
    
    def get_script_description(self, script_path: str) -> str:
        """Extract description from script docstring or comments"""
        try:
            with open(script_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Try to parse the AST to get the module docstring
            try:
                tree = ast.parse(content)
                if (ast.get_docstring(tree)):
                    docstring = ast.get_docstring(tree)
                    # Return first line of docstring
                    return docstring.split('\n')[0].strip()
            except:
                pass
            
            # Fallback: look for comment-based description
            lines = content.split('\n')
            for line in lines[:10]:  # Check first 10 lines
                line = line.strip()
                if line.startswith('# Description:') or line.startswith('# DESC:'):
                    return line.replace('# Description:', '').replace('# DESC:', '').strip()
                elif line.startswith('"""') and line.endswith('"""') and len(line) > 6:
                    return line[3:-3].strip()
            
            # Default description
            script_name = Path(script_path).stem.replace("_", " ").title()
            return f"Data analysis script: {script_name}"
            
        except Exception as e:
            return f"Script description unavailable: {str(e)}"
    
    def validate_script(self, script_path: str) -> tuple[bool, str]:
        """Validate if script has required structure"""
        try:
            with open(script_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Check if script has a main function
            tree = ast.parse(content)
            has_main = any(
                isinstance(node, ast.FunctionDef) and node.name == 'main'
                for node in ast.walk(tree)
            )
            
            if not has_main:
                return False, "Script must contain a 'main()' function"
            
            # Check for common imports that might be needed
            imports = [node.names[0].name for node in ast.walk(tree) 
                      if isinstance(node, ast.Import)]
            from_imports = [node.module for node in ast.walk(tree) 
                           if isinstance(node, ast.ImportFrom) and node.module]
            
            all_imports = imports + from_imports
            
            return True, "Script validation passed"
            
        except SyntaxError as e:
            return False, f"Syntax error in script: {str(e)}"
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def execute_script(self, script_path: str) -> bool:
        """Execute a script within the Streamlit context"""
        try:
            # Validate script first
            is_valid, message = self.validate_script(script_path)
            if not is_valid:
                st.error(f"Script validation failed: {message}")
                return False
            
            # Get the script directory and add to path temporarily
            script_dir = str(Path(script_path).parent)
            if script_dir not in sys.path:
                sys.path.insert(0, script_dir)
            
            # Load the module
            spec = importlib.util.spec_from_file_location("dynamic_script", script_path)
            if spec is None or spec.loader is None:
                st.error("Failed to load script specification")
                return False
            
            module = importlib.util.module_from_spec(spec)
            
            # Add the module to sys.modules to make imports work
            module_name = f"dynamic_script_{Path(script_path).stem}"
            sys.modules[module_name] = module
            
            # Execute the module
            spec.loader.exec_module(module)
            
            # Call the main function if it exists
            if hasattr(module, 'main'):
                # Create a container for the script output
                with st.container():
                    module.main()
                return True
            else:
                st.error("Script does not have a 'main()' function")
                return False
                
        except Exception as e:
            st.error(f"Script execution error: {str(e)}")
            import traceback
            st.code(traceback.format_exc())
            return False
        finally:
            # Clean up: remove from path and sys.modules
            if script_dir in sys.path:
                sys.path.remove(script_dir)
            
            # Clean up module from sys.modules
            module_name = f"dynamic_script_{Path(script_path).stem}"
            if module_name in sys.modules:
                del sys.modules[module_name]
    
    def create_sample_script(self, script_name: str, script_content: str) -> bool:
        """Create a sample script in the scripts directory"""
        try:
            script_path = self.scripts_dir / f"{script_name.lower().replace(' ', '_')}.py"
            
            with open(script_path, 'w', encoding='utf-8') as file:
                file.write(script_content)
            
            return True
        except Exception as e:
            st.error(f"Failed to create sample script: {e}")
            return False
    
    def get_script_content(self, script_path: str) -> Optional[str]:
        """Get the content of a script file"""
        try:
            with open(script_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            st.error(f"Failed to read script: {e}")
            return None
    
    def delete_script(self, script_path: str) -> bool:
        """Delete a script file"""
        try:
            Path(script_path).unlink()
            return True
        except Exception as e:
            st.error(f"Failed to delete script: {e}")
            return False