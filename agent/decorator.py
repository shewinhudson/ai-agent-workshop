"""
Tool decorator for simplifying tool creation with declarative syntax.
"""

from typing import Callable, Dict, Any
from functools import wraps
from agent.models import Tool, ParameterSpec
from agent.registry import ToolRegistry


# Global tool registry instance
_global_registry = ToolRegistry()


def get_global_registry() -> ToolRegistry:
    """
    Get the global tool registry instance.
    
    Returns:
        The global ToolRegistry instance
    """
    return _global_registry


def tool(name: str, description: str, parameters: Dict[str, Dict[str, Any]]) -> Callable:
    """
    Decorator that registers a function as an agent tool.
    
    This decorator implements the Tool Registration Algorithm from the design:
    1. Create tool metadata
    2. Validate parameter specifications
    3. Create tool wrapper
    4. Register in global registry
    
    Args:
        name: Tool identifier (alphanumeric with underscores)
        description: Human-readable tool description
        parameters: Parameter specifications with types and descriptions.
                   Each parameter should be a dict with keys:
                   - type: JSON schema type (string, number, boolean, array, object)
                   - description: Parameter description
                   - required: Whether parameter is required (default: False)
                   - enum: Optional list of allowed values
                   - default: Optional default value
    
    Returns:
        Decorated function registered in tool registry
        
    Raises:
        ValueError: If name, description, or parameters are invalid
        
    Example:
        @tool(
            name="calculator",
            description="Performs basic arithmetic operations",
            parameters={
                "operation": {
                    "type": "string",
                    "description": "The operation to perform",
                    "enum": ["add", "subtract", "multiply", "divide"],
                    "required": True
                },
                "a": {
                    "type": "number",
                    "description": "First operand",
                    "required": True
                },
                "b": {
                    "type": "number",
                    "description": "Second operand",
                    "required": True
                }
            }
        )
        def calculator(operation: str, a: float, b: float) -> float:
            if operation == "add":
                return a + b
            elif operation == "subtract":
                return a - b
            elif operation == "multiply":
                return a * b
            elif operation == "divide":
                if b == 0:
                    raise ValueError("Division by zero")
                return a / b
    """
    def decorator(func: Callable) -> Callable:
        # Step 1: Validate inputs
        if not callable(func):
            raise ValueError("Decorated object must be callable")
        
        if not name or not isinstance(name, str):
            raise ValueError("Tool name must be a non-empty string")
        
        if not description or not isinstance(description, str):
            raise ValueError("Tool description must be a non-empty string")
        
        if not isinstance(parameters, dict):
            raise ValueError("Parameters must be a dictionary")
        
        # Step 2: Convert parameter dictionaries to ParameterSpec objects
        param_specs = {}
        for param_name, param_dict in parameters.items():
            if not isinstance(param_dict, dict):
                raise ValueError(f"Parameter '{param_name}' specification must be a dictionary")
            
            # Extract fields with defaults
            param_type = param_dict.get("type")
            param_description = param_dict.get("description")
            param_required = param_dict.get("required", False)
            param_enum = param_dict.get("enum")
            param_default = param_dict.get("default")
            
            if not param_type:
                raise ValueError(f"Parameter '{param_name}' must have a 'type' field")
            
            if not param_description:
                raise ValueError(f"Parameter '{param_name}' must have a 'description' field")
            
            # Create ParameterSpec (this will validate the spec)
            param_specs[param_name] = ParameterSpec(
                type=param_type,
                description=param_description,
                required=param_required,
                enum=param_enum,
                default=param_default
            )
        
        # Step 3: Create Tool instance (this will validate name, description, etc.)
        tool_instance = Tool(
            name=name,
            description=description,
            parameters=param_specs,
            function=func
        )
        
        # Step 4: Register in global registry
        _global_registry.register(tool_instance)
        
        # Step 5: Create wrapper that preserves original function behavior
        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        # Attach tool metadata to wrapper for introspection
        wrapper._tool = tool_instance
        
        return wrapper
    
    return decorator
