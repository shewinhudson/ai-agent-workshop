"""
Unit tests for the ToolRegistry class.
"""

import pytest
from agent import (
    ToolRegistry,
    Tool,
    ParameterSpec,
    ToolNotFoundException,
    MissingParameterException,
    UnknownParameterException,
    ParameterValidationException
)


# Sample functions for testing
def add_function(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


def multiply_function(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


def error_function() -> None:
    """Function that raises an error."""
    raise ValueError("Test error from function")


def greet_function(name: str, greeting: str = "Hello") -> str:
    """Greet someone."""
    return f"{greeting}, {name}!"


class TestToolRegistryBasics:
    """Tests for basic ToolRegistry functionality."""
    
    def test_registry_initialization(self):
        """Test that registry initializes empty."""
        registry = ToolRegistry()
        assert registry.list_tools() == []
    
    def test_register_tool(self):
        """Test registering a tool."""
        registry = ToolRegistry()
        tool = Tool(
            name="add",
            description="Add two numbers",
            parameters={
                "a": ParameterSpec(type="number", description="First number", required=True),
                "b": ParameterSpec(type="number", description="Second number", required=True)
            },
            function=add_function
        )
        
        registry.register(tool)
        assert len(registry.list_tools()) == 1
        assert registry.get_tool("add") == tool
    
    def test_register_duplicate_tool_raises_error(self):
        """Test that registering a tool with duplicate name raises error."""
        registry = ToolRegistry()
        tool1 = Tool(
            name="add",
            description="Add two numbers",
            parameters={},
            function=add_function
        )
        tool2 = Tool(
            name="add",
            description="Different description",
            parameters={},
            function=multiply_function
        )
        
        registry.register(tool1)
        with pytest.raises(ValueError, match="Tool 'add' is already registered"):
            registry.register(tool2)
    
    def test_get_tool_not_found(self):
        """Test that getting a non-existent tool returns None."""
        registry = ToolRegistry()
        assert registry.get_tool("nonexistent") is None
    
    def test_list_tools_multiple(self):
        """Test listing multiple tools."""
        registry = ToolRegistry()
        tool1 = Tool(name="add", description="Add", parameters={}, function=add_function)
        tool2 = Tool(name="multiply", description="Multiply", parameters={}, function=multiply_function)
        
        registry.register(tool1)
        registry.register(tool2)
        
        tools = registry.list_tools()
        assert len(tools) == 2
        assert tool1 in tools
        assert tool2 in tools


class TestToolRegistryExecution:
    """Tests for tool execution functionality."""
    
    def test_execute_tool_success(self):
        """Test successful tool execution."""
        registry = ToolRegistry()
        tool = Tool(
            name="add",
            description="Add two numbers",
            parameters={
                "a": ParameterSpec(type="number", description="First number", required=True),
                "b": ParameterSpec(type="number", description="Second number", required=True)
            },
            function=add_function
        )
        registry.register(tool)
        
        result = registry.execute("add", {"a": 5, "b": 3})
        assert result == 8
    
    def test_execute_tool_not_found(self):
        """Test executing a non-existent tool raises ToolNotFoundException."""
        registry = ToolRegistry()
        
        with pytest.raises(ToolNotFoundException, match="Tool 'nonexistent' not found"):
            registry.execute("nonexistent", {})
    
    def test_execute_missing_required_parameter(self):
        """Test that missing required parameter raises MissingParameterException."""
        registry = ToolRegistry()
        tool = Tool(
            name="add",
            description="Add two numbers",
            parameters={
                "a": ParameterSpec(type="number", description="First number", required=True),
                "b": ParameterSpec(type="number", description="Second number", required=True)
            },
            function=add_function
        )
        registry.register(tool)
        
        with pytest.raises(MissingParameterException, match="Required parameter 'b' is missing"):
            registry.execute("add", {"a": 5})
    
    def test_execute_unknown_parameter(self):
        """Test that unknown parameter raises UnknownParameterException."""
        registry = ToolRegistry()
        tool = Tool(
            name="add",
            description="Add two numbers",
            parameters={
                "a": ParameterSpec(type="number", description="First number", required=True),
                "b": ParameterSpec(type="number", description="Second number", required=True)
            },
            function=add_function
        )
        registry.register(tool)
        
        with pytest.raises(UnknownParameterException, match="Unknown parameter 'c'"):
            registry.execute("add", {"a": 5, "b": 3, "c": 10})
    
    def test_execute_with_optional_parameters(self):
        """Test executing tool with optional parameters."""
        registry = ToolRegistry()
        tool = Tool(
            name="greet",
            description="Greet someone",
            parameters={
                "name": ParameterSpec(type="string", description="Name", required=True),
                "greeting": ParameterSpec(type="string", description="Greeting", required=False)
            },
            function=greet_function
        )
        registry.register(tool)
        
        # With only required parameter
        result = registry.execute("greet", {"name": "Alice"})
        assert result == "Hello, Alice!"
        
        # With optional parameter
        result = registry.execute("greet", {"name": "Bob", "greeting": "Hi"})
        assert result == "Hi, Bob!"
    
    def test_execute_tool_error_returns_error_object(self):
        """Test that tool execution errors are caught and returned as error objects."""
        registry = ToolRegistry()
        tool = Tool(
            name="error_tool",
            description="A tool that raises an error",
            parameters={},
            function=error_function
        )
        registry.register(tool)
        
        result = registry.execute("error_tool", {})
        
        assert isinstance(result, dict)
        assert result["error"] is True
        assert "Test error from function" in result["message"]
        assert result["type"] == "ValueError"


class TestToolRegistryParameterValidation:
    """Tests for parameter type validation."""
    
    def test_validate_string_parameter(self):
        """Test validating string parameter."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "text": ParameterSpec(type="string", description="Text", required=True)
            },
            function=lambda text: text
        )
        registry.register(tool)
        
        result = registry.execute("test", {"text": "hello"})
        assert result == "hello"
    
    def test_validate_string_parameter_invalid_type(self):
        """Test that invalid string type raises ParameterValidationException."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "text": ParameterSpec(type="string", description="Text", required=True)
            },
            function=lambda text: text
        )
        registry.register(tool)
        
        with pytest.raises(ParameterValidationException, match="has invalid type"):
            registry.execute("test", {"text": 123})
    
    def test_validate_number_parameter(self):
        """Test validating number parameter."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "value": ParameterSpec(type="number", description="Value", required=True)
            },
            function=lambda value: value * 2
        )
        registry.register(tool)
        
        # Integer
        result = registry.execute("test", {"value": 5})
        assert result == 10
        
        # Float
        result = registry.execute("test", {"value": 3.5})
        assert result == 7.0
    
    def test_validate_number_parameter_rejects_boolean(self):
        """Test that boolean is not accepted as number."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "value": ParameterSpec(type="number", description="Value", required=True)
            },
            function=lambda value: value
        )
        registry.register(tool)
        
        with pytest.raises(ParameterValidationException, match="has invalid type"):
            registry.execute("test", {"value": True})
    
    def test_validate_boolean_parameter(self):
        """Test validating boolean parameter."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "flag": ParameterSpec(type="boolean", description="Flag", required=True)
            },
            function=lambda flag: not flag
        )
        registry.register(tool)
        
        result = registry.execute("test", {"flag": True})
        assert result is False
        
        result = registry.execute("test", {"flag": False})
        assert result is True
    
    def test_validate_array_parameter(self):
        """Test validating array parameter."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "items": ParameterSpec(type="array", description="Items", required=True)
            },
            function=lambda items: len(items)
        )
        registry.register(tool)
        
        result = registry.execute("test", {"items": [1, 2, 3]})
        assert result == 3
    
    def test_validate_object_parameter(self):
        """Test validating object parameter."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "config": ParameterSpec(type="object", description="Config", required=True)
            },
            function=lambda config: config.get("key")
        )
        registry.register(tool)
        
        result = registry.execute("test", {"config": {"key": "value"}})
        assert result == "value"
    
    def test_validate_enum_parameter(self):
        """Test validating enum parameter."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "operation": ParameterSpec(
                    type="string",
                    description="Operation",
                    required=True,
                    enum=["add", "subtract", "multiply"]
                )
            },
            function=lambda operation: operation.upper()
        )
        registry.register(tool)
        
        result = registry.execute("test", {"operation": "add"})
        assert result == "ADD"
    
    def test_validate_enum_parameter_invalid_value(self):
        """Test that invalid enum value raises ParameterValidationException."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "operation": ParameterSpec(
                    type="string",
                    description="Operation",
                    required=True,
                    enum=["add", "subtract", "multiply"]
                )
            },
            function=lambda operation: operation
        )
        registry.register(tool)
        
        with pytest.raises(ParameterValidationException, match="is not in allowed enum values"):
            registry.execute("test", {"operation": "divide"})


class TestToolRegistryEdgeCases:
    """Tests for edge cases and special scenarios."""
    
    def test_execute_tool_with_no_parameters(self):
        """Test executing a tool that requires no parameters."""
        registry = ToolRegistry()
        tool = Tool(
            name="get_time",
            description="Get current time",
            parameters={},
            function=lambda: "12:00"
        )
        registry.register(tool)
        
        result = registry.execute("get_time", {})
        assert result == "12:00"
    
    def test_execute_tool_with_all_optional_parameters(self):
        """Test executing a tool with all optional parameters."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "a": ParameterSpec(type="number", description="A", required=False),
                "b": ParameterSpec(type="number", description="B", required=False)
            },
            function=lambda a=1, b=2: a + b
        )
        registry.register(tool)
        
        # No parameters
        result = registry.execute("test", {})
        assert result == 3
        
        # One parameter
        result = registry.execute("test", {"a": 5})
        assert result == 7
        
        # Both parameters
        result = registry.execute("test", {"a": 5, "b": 10})
        assert result == 15
    
    def test_tool_registry_uniqueness_property(self):
        """
        Test Property 1: Tool Registration Uniqueness
        For all tools t1, t2 in registry: t1.name == t2.name implies t1 is t2
        """
        registry = ToolRegistry()
        tool = Tool(
            name="unique_tool",
            description="A unique tool",
            parameters={},
            function=lambda: "result"
        )
        registry.register(tool)
        
        # Get the tool twice
        retrieved1 = registry.get_tool("unique_tool")
        retrieved2 = registry.get_tool("unique_tool")
        
        # They should be the same object
        assert retrieved1 is retrieved2
        assert retrieved1 is tool
    
    def test_list_tools_returns_copy(self):
        """Test that list_tools returns a new list (not internal reference)."""
        registry = ToolRegistry()
        tool = Tool(name="test", description="Test", parameters={}, function=lambda: None)
        registry.register(tool)
        
        tools1 = registry.list_tools()
        tools2 = registry.list_tools()
        
        # Should be equal but not the same object
        assert tools1 == tools2
        assert tools1 is not tools2
    
    def test_execute_with_zero_values(self):
        """Test executing with zero values."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "value": ParameterSpec(type="number", description="Value", required=True)
            },
            function=lambda value: value + 1
        )
        registry.register(tool)
        
        result = registry.execute("test", {"value": 0})
        assert result == 1
    
    def test_execute_with_negative_numbers(self):
        """Test executing with negative numbers."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "value": ParameterSpec(type="number", description="Value", required=True)
            },
            function=lambda value: abs(value)
        )
        registry.register(tool)
        
        result = registry.execute("test", {"value": -42})
        assert result == 42
    
    def test_execute_with_empty_string(self):
        """Test executing with empty string."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "text": ParameterSpec(type="string", description="Text", required=True)
            },
            function=lambda text: len(text)
        )
        registry.register(tool)
        
        result = registry.execute("test", {"text": ""})
        assert result == 0
    
    def test_execute_with_empty_array(self):
        """Test executing with empty array."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "items": ParameterSpec(type="array", description="Items", required=True)
            },
            function=lambda items: len(items)
        )
        registry.register(tool)
        
        result = registry.execute("test", {"items": []})
        assert result == 0
    
    def test_execute_with_empty_object(self):
        """Test executing with empty object."""
        registry = ToolRegistry()
        tool = Tool(
            name="test",
            description="Test tool",
            parameters={
                "config": ParameterSpec(type="object", description="Config", required=True)
            },
            function=lambda config: len(config)
        )
        registry.register(tool)
        
        result = registry.execute("test", {"config": {}})
        assert result == 0
