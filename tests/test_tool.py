"""
Unit tests for the Tool model.
"""

import pytest
from agent.models import Tool, ParameterSpec


def sample_function(a: int, b: int) -> int:
    """Sample function for testing."""
    return a + b


def test_tool_creation_valid():
    """Test creating a Tool with valid parameters."""
    tool = Tool(
        name="test_tool",
        description="A test tool",
        parameters={
            "a": ParameterSpec(type="number", description="First number", required=True),
            "b": ParameterSpec(type="number", description="Second number", required=True)
        },
        function=sample_function
    )
    
    assert tool.name == "test_tool"
    assert tool.description == "A test tool"
    assert len(tool.parameters) == 2
    assert callable(tool.function)


def test_tool_name_validation_empty():
    """Test that empty name raises ValueError."""
    with pytest.raises(ValueError, match="Name must be a non-empty string"):
        Tool(
            name="",
            description="A test tool",
            parameters={},
            function=sample_function
        )


def test_tool_name_validation_whitespace():
    """Test that whitespace-only name raises ValueError."""
    with pytest.raises(ValueError, match="Name must be a non-empty string"):
        Tool(
            name="   ",
            description="A test tool",
            parameters={},
            function=sample_function
        )


def test_tool_name_validation_invalid_characters():
    """Test that name with invalid characters raises ValueError."""
    with pytest.raises(ValueError, match="Name must be alphanumeric with underscores"):
        Tool(
            name="test-tool",  # Hyphens not allowed
            description="A test tool",
            parameters={},
            function=sample_function
        )
    
    with pytest.raises(ValueError, match="Name must be alphanumeric with underscores"):
        Tool(
            name="test.tool",  # Dots not allowed
            description="A test tool",
            parameters={},
            function=sample_function
        )
    
    with pytest.raises(ValueError, match="Name must be alphanumeric with underscores"):
        Tool(
            name="test tool",  # Spaces not allowed
            description="A test tool",
            parameters={},
            function=sample_function
        )


def test_tool_name_validation_valid_formats():
    """Test that valid name formats are accepted."""
    valid_names = ["test_tool", "TestTool", "test123", "test_tool_123", "TOOL"]
    
    for name in valid_names:
        tool = Tool(
            name=name,
            description="A test tool",
            parameters={},
            function=sample_function
        )
        assert tool.name == name


def test_tool_description_validation_empty():
    """Test that empty description raises ValueError."""
    with pytest.raises(ValueError, match="Description must be a non-empty string"):
        Tool(
            name="test_tool",
            description="",
            parameters={},
            function=sample_function
        )


def test_tool_description_validation_whitespace():
    """Test that whitespace-only description raises ValueError."""
    with pytest.raises(ValueError, match="Description must be a non-empty string"):
        Tool(
            name="test_tool",
            description="   ",
            parameters={},
            function=sample_function
        )


def test_tool_function_validation_not_callable():
    """Test that non-callable function raises ValidationError."""
    from pydantic import ValidationError
    
    with pytest.raises(ValidationError, match="Input should be callable"):
        Tool(
            name="test_tool",
            description="A test tool",
            parameters={},
            function="not a function"
        )


def test_tool_execute():
    """Test executing a tool function."""
    tool = Tool(
        name="add",
        description="Add two numbers",
        parameters={
            "a": ParameterSpec(type="number", description="First number", required=True),
            "b": ParameterSpec(type="number", description="Second number", required=True)
        },
        function=sample_function
    )
    
    result = tool.execute(a=5, b=3)
    assert result == 8


def test_tool_execute_with_error():
    """Test that tool execution propagates exceptions."""
    def error_function():
        raise ValueError("Test error")
    
    tool = Tool(
        name="error_tool",
        description="A tool that raises an error",
        parameters={},
        function=error_function
    )
    
    with pytest.raises(ValueError, match="Test error"):
        tool.execute()


def test_tool_to_dict_basic():
    """Test serializing a tool to dictionary format."""
    tool = Tool(
        name="test_tool",
        description="A test tool",
        parameters={
            "param1": ParameterSpec(type="string", description="A string parameter", required=True)
        },
        function=sample_function
    )
    
    result = tool.to_dict()
    
    assert result["name"] == "test_tool"
    assert result["description"] == "A test tool"
    assert result["input_schema"]["type"] == "object"
    assert "param1" in result["input_schema"]["properties"]
    assert result["input_schema"]["properties"]["param1"]["type"] == "string"
    assert result["input_schema"]["properties"]["param1"]["description"] == "A string parameter"
    assert result["input_schema"]["required"] == ["param1"]


def test_tool_to_dict_with_optional_parameters():
    """Test serializing a tool with optional parameters."""
    tool = Tool(
        name="test_tool",
        description="A test tool",
        parameters={
            "required_param": ParameterSpec(type="string", description="Required", required=True),
            "optional_param": ParameterSpec(type="number", description="Optional", required=False)
        },
        function=sample_function
    )
    
    result = tool.to_dict()
    
    assert result["input_schema"]["required"] == ["required_param"]
    assert "optional_param" in result["input_schema"]["properties"]


def test_tool_to_dict_with_enum():
    """Test serializing a tool with enum parameter."""
    tool = Tool(
        name="test_tool",
        description="A test tool",
        parameters={
            "operation": ParameterSpec(
                type="string",
                description="Operation type",
                required=True,
                enum=["add", "subtract", "multiply"]
            )
        },
        function=sample_function
    )
    
    result = tool.to_dict()
    
    assert result["input_schema"]["properties"]["operation"]["enum"] == ["add", "subtract", "multiply"]


def test_tool_to_dict_with_default():
    """Test serializing a tool with default parameter value."""
    tool = Tool(
        name="test_tool",
        description="A test tool",
        parameters={
            "count": ParameterSpec(
                type="number",
                description="Count value",
                required=False,
                default=10
            )
        },
        function=sample_function
    )
    
    result = tool.to_dict()
    
    assert result["input_schema"]["properties"]["count"]["default"] == 10


def test_tool_to_dict_no_required_parameters():
    """Test serializing a tool with no required parameters."""
    tool = Tool(
        name="test_tool",
        description="A test tool",
        parameters={
            "optional": ParameterSpec(type="string", description="Optional", required=False)
        },
        function=sample_function
    )
    
    result = tool.to_dict()
    
    # Required field should not be present if there are no required parameters
    assert "required" not in result["input_schema"]


def test_tool_to_dict_multiple_parameter_types():
    """Test serializing a tool with various parameter types."""
    tool = Tool(
        name="complex_tool",
        description="A complex tool",
        parameters={
            "str_param": ParameterSpec(type="string", description="String", required=True),
            "num_param": ParameterSpec(type="number", description="Number", required=True),
            "bool_param": ParameterSpec(type="boolean", description="Boolean", required=False),
            "array_param": ParameterSpec(type="array", description="Array", required=False),
            "obj_param": ParameterSpec(type="object", description="Object", required=False)
        },
        function=sample_function
    )
    
    result = tool.to_dict()
    
    assert len(result["input_schema"]["properties"]) == 5
    assert result["input_schema"]["properties"]["str_param"]["type"] == "string"
    assert result["input_schema"]["properties"]["num_param"]["type"] == "number"
    assert result["input_schema"]["properties"]["bool_param"]["type"] == "boolean"
    assert result["input_schema"]["properties"]["array_param"]["type"] == "array"
    assert result["input_schema"]["properties"]["obj_param"]["type"] == "object"
    assert set(result["input_schema"]["required"]) == {"str_param", "num_param"}
