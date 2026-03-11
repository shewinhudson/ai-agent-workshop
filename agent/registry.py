"""
Tool registry for managing tool registration, discovery, and execution.
"""

from typing import Any, Dict, List, Optional
from agent.models import Tool, ParameterSpec
from agent.exceptions import (
    ToolNotFoundException,
    MissingParameterException,
    UnknownParameterException,
    ParameterValidationException
)


class ToolRegistry:
    """
    Manages tool registration, discovery, and execution.
    
    The registry maintains a collection of tools and provides methods for
    registering new tools, retrieving tools by name, listing all available
    tools, and executing tools with parameter validation.
    """
    
    def __init__(self):
        """Initialize an empty tool registry."""
        self._tools: Dict[str, Tool] = {}
    
    def register(self, tool: Tool) -> None:
        """
        Register a tool in the registry.
        
        Args:
            tool: The Tool instance to register
            
        Raises:
            ValueError: If tool with the same name already exists
        """
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' is already registered")
        
        self._tools[tool.name] = tool
    
    def get_tool(self, name: str) -> Optional[Tool]:
        """
        Retrieve a tool by name.
        
        Args:
            name: The name of the tool to retrieve
            
        Returns:
            The Tool instance if found, None otherwise
        """
        return self._tools.get(name)
    
    def list_tools(self) -> List[Tool]:
        """
        List all registered tools.
        
        Returns:
            List of all Tool instances in the registry
        """
        return list(self._tools.values())
    
    def execute(self, name: str, parameters: Dict[str, Any]) -> Any:
        """
        Execute a tool with parameter validation and error handling.
        
        This method implements the Tool Execution Algorithm from the design:
        1. Retrieve tool from registry
        2. Validate parameters against schema
        3. Type check and coerce parameters
        4. Execute tool function with error handling
        
        Args:
            name: The name of the tool to execute
            parameters: Dictionary of parameters to pass to the tool
            
        Returns:
            The result from tool execution, or an error object if execution fails
            
        Raises:
            ToolNotFoundException: If the tool is not found in the registry
            MissingParameterException: If a required parameter is missing
            UnknownParameterException: If an unknown parameter is provided
        """
        # Step 1: Retrieve tool from registry
        tool = self.get_tool(name)
        
        if tool is None:
            raise ToolNotFoundException(f"Tool '{name}' not found in registry")
        
        # Step 2: Validate parameters against schema
        # Check for required parameters
        for param_name, param_spec in tool.parameters.items():
            if param_spec.required and param_name not in parameters:
                raise MissingParameterException(
                    f"Required parameter '{param_name}' is missing for tool '{name}'"
                )
        
        # Step 3: Type check and validate parameters
        validated_params = {}
        for param_name, param_value in parameters.items():
            # Check if parameter is defined in tool schema
            if param_name not in tool.parameters:
                raise UnknownParameterException(
                    f"Unknown parameter '{param_name}' for tool '{name}'"
                )
            
            param_spec = tool.parameters[param_name]
            
            # Validate type
            if not self._validate_type(param_value, param_spec.type):
                raise ParameterValidationException(
                    f"Parameter '{param_name}' has invalid type. "
                    f"Expected '{param_spec.type}', got '{type(param_value).__name__}'"
                )
            
            # Validate enum if specified
            if param_spec.enum is not None and param_value not in param_spec.enum:
                raise ParameterValidationException(
                    f"Parameter '{param_name}' value {param_value!r} is not in allowed enum values: {param_spec.enum}"
                )
            
            validated_params[param_name] = param_value
        
        # Step 4: Execute tool function with error handling
        try:
            result = tool.execute(**validated_params)
            return result
        except Exception as e:
            # Return error object instead of raising
            return {
                "error": True,
                "message": str(e),
                "type": type(e).__name__
            }
    
    def _validate_type(self, value: Any, type_str: str) -> bool:
        """
        Validate that a value matches the specified JSON schema type.
        
        Args:
            value: The value to validate
            type_str: The JSON schema type string
            
        Returns:
            True if the value matches the type, False otherwise
        """
        if type_str == "string":
            return isinstance(value, str)
        elif type_str == "number":
            return isinstance(value, (int, float)) and not isinstance(value, bool)
        elif type_str == "boolean":
            return isinstance(value, bool)
        elif type_str == "array":
            return isinstance(value, list)
        elif type_str == "object":
            return isinstance(value, dict)
        return False
