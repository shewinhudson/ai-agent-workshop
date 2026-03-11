"""
Data models for the AI Agent system.
"""

from typing import Any, List, Optional
from pydantic import BaseModel, field_validator, model_validator


class ParameterSpec(BaseModel):
    """
    Specification for a tool parameter.
    
    Attributes:
        type: JSON schema type (string, number, boolean, array, object)
        description: Human-readable parameter description
        required: Whether the parameter is required
        enum: Optional list of allowed values
        default: Optional default value
    """
    type: str
    description: str
    required: bool = False
    enum: Optional[List[Any]] = None
    default: Optional[Any] = None
    
    @field_validator('type')
    @classmethod
    def validate_type(cls, v: str) -> str:
        """Validate that type is a valid JSON schema type."""
        valid_types = {"string", "number", "boolean", "array", "object"}
        if v not in valid_types:
            raise ValueError(
                f"Invalid type '{v}'. Must be one of: {', '.join(sorted(valid_types))}"
            )
        return v
    
    @field_validator('description')
    @classmethod
    def validate_description(cls, v: str) -> str:
        """Validate that description is non-empty."""
        if not v or not v.strip():
            raise ValueError("Description must be a non-empty string")
        return v
    
    @model_validator(mode='after')
    def validate_enum_and_default_consistency(self) -> 'ParameterSpec':
        """
        Validate that enum values and default value match the specified type.
        """
        # Validate enum values match type
        if self.enum is not None:
            if not self.enum:
                raise ValueError("Enum must not be empty if provided")
            
            for value in self.enum:
                if not self._value_matches_type(value, self.type):
                    raise ValueError(
                        f"Enum value {value!r} does not match type '{self.type}'"
                    )
        
        # Validate default value matches type
        if self.default is not None:
            if not self._value_matches_type(self.default, self.type):
                raise ValueError(
                    f"Default value {self.default!r} does not match type '{self.type}'"
                )
            
            # If enum is specified, default must be in enum
            if self.enum is not None and self.default not in self.enum:
                raise ValueError(
                    f"Default value {self.default!r} must be one of the enum values"
                )
        
        return self
    
    @staticmethod
    def _value_matches_type(value: Any, type_str: str) -> bool:
        """
        Check if a value matches the specified JSON schema type.
        
        Args:
            value: The value to check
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


import re
from typing import Callable, Dict
from pydantic import ConfigDict


class Tool(BaseModel):
    """
    Represents an agent tool with metadata and execution capability.
    
    Attributes:
        name: Tool identifier (alphanumeric with underscores)
        description: Human-readable tool description
        parameters: Dictionary mapping parameter names to their specifications
        function: Callable function to execute
    """
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    name: str
    description: str
    parameters: Dict[str, ParameterSpec]
    function: Callable
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate that name is non-empty and alphanumeric with underscores."""
        if not v or not v.strip():
            raise ValueError("Name must be a non-empty string")
        
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError(
                "Name must be alphanumeric with underscores (matching ^[a-zA-Z0-9_]+$)"
            )
        
        return v
    
    @field_validator('description')
    @classmethod
    def validate_description(cls, v: str) -> str:
        """Validate that description is non-empty."""
        if not v or not v.strip():
            raise ValueError("Description must be a non-empty string")
        return v
    
    @field_validator('function')
    @classmethod
    def validate_function(cls, v: Any) -> Callable:
        """Validate that function is callable."""
        if not callable(v):
            raise ValueError("Function must be callable")
        return v
    
    def execute(self, **kwargs) -> Any:
        """
        Execute the tool function with the provided keyword arguments.
        
        Args:
            **kwargs: Keyword arguments to pass to the tool function
            
        Returns:
            The result of the tool function execution
            
        Raises:
            Any exception raised by the tool function
        """
        return self.function(**kwargs)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Serialize the tool to a dictionary format suitable for LLM consumption.
        
        Returns:
            Dictionary containing tool metadata in a format compatible with
            Amazon Bedrock tool specifications
        """
        # Convert parameters to JSON schema format
        properties = {}
        required = []
        
        for param_name, param_spec in self.parameters.items():
            param_dict = {
                "type": param_spec.type,
                "description": param_spec.description
            }
            
            if param_spec.enum is not None:
                param_dict["enum"] = param_spec.enum
            
            if param_spec.default is not None:
                param_dict["default"] = param_spec.default
            
            properties[param_name] = param_dict
            
            if param_spec.required:
                required.append(param_name)
        
        tool_dict = {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": properties
            }
        }
        
        if required:
            tool_dict["input_schema"]["required"] = required
        
        return tool_dict


class ToolCall(BaseModel):
    """
    Represents a tool call requested by the LLM.
    
    Attributes:
        id: Unique identifier for the tool call
        name: Name of the tool to execute
        parameters: Dictionary of parameters to pass to the tool
    """
    id: str
    name: str
    parameters: Dict[str, Any]
    
    @field_validator('id')
    @classmethod
    def validate_id(cls, v: str) -> str:
        """Validate that id is non-empty."""
        if not v or not v.strip():
            raise ValueError("Tool call id must be a non-empty string")
        return v
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate that name is non-empty."""
        if not v or not v.strip():
            raise ValueError("Tool name must be a non-empty string")
        return v


class Message(BaseModel):
    """
    Represents a message in the conversation history.
    
    Attributes:
        role: Message role (user, assistant, or tool)
        content: Message content (can be empty for tool calls)
        tool_calls: Optional list of tool calls (only valid for assistant role)
        tool_call_id: Optional tool call ID (only valid for tool role)
    """
    role: str
    content: str
    tool_calls: Optional[List[ToolCall]] = None
    tool_call_id: Optional[str] = None
    
    @field_validator('role')
    @classmethod
    def validate_role(cls, v: str) -> str:
        """Validate that role is one of the allowed values."""
        valid_roles = {"user", "assistant", "tool"}
        if v not in valid_roles:
            raise ValueError(
                f"Invalid role '{v}'. Must be one of: {', '.join(sorted(valid_roles))}"
            )
        return v
    
    @model_validator(mode='after')
    def validate_field_combinations(self) -> 'Message':
        """
        Validate that field combinations are valid based on role.
        
        Rules:
        - tool_calls only valid for assistant role
        - tool_call_id only valid for tool role
        """
        if self.tool_calls is not None and self.role != "assistant":
            raise ValueError(
                f"tool_calls can only be set for assistant role, not '{self.role}'"
            )
        
        if self.tool_call_id is not None and self.role != "tool":
            raise ValueError(
                f"tool_call_id can only be set for tool role, not '{self.role}'"
            )
        
        return self
