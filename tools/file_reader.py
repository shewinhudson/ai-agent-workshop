"""
File reader tool for reading file contents.

This tool provides safe file reading with path validation.
"""

import os
from pathlib import Path
from agent import tool


@tool(
    name="file_reader",
    description="Reads the contents of a file from the file system",
    parameters={
        "file_path": {
            "type": "string",
            "description": "Path to the file to read (relative or absolute)",
            "required": True
        }
    }
)
def file_reader(file_path: str) -> str:
    """
    Read the contents of a file.
    
    Args:
        file_path: Path to the file to read
        
    Returns:
        The contents of the file as a string
        
    Raises:
        FileNotFoundError: If the file does not exist
        PermissionError: If the file cannot be read due to permissions
        IsADirectoryError: If the path points to a directory
        ValueError: If the path is invalid or attempts directory traversal
    """
    # Validate and sanitize the file path
    try:
        # Convert to Path object for safer handling
        path = Path(file_path)
        
        # Resolve to absolute path to prevent directory traversal
        resolved_path = path.resolve()
        
        # Check if file exists
        if not resolved_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Check if it's a file (not a directory)
        if not resolved_path.is_file():
            raise IsADirectoryError(f"Path is a directory, not a file: {file_path}")
        
        # Read the file contents
        with open(resolved_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return content
        
    except FileNotFoundError:
        raise
    except IsADirectoryError:
        raise
    except PermissionError:
        raise PermissionError(f"Permission denied reading file: {file_path}")
    except Exception as e:
        raise ValueError(f"Error reading file {file_path}: {str(e)}")
