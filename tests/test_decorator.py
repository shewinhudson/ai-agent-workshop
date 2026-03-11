"""
Unit tests for the tool decorator.
"""

import pytest
from agent import tool, get_global_registry, ParameterSpec
from agent.decorator import _global_registry


# Reset global registry before each test
@pytest.fixture(autouse=True)
def reset_registry():
    """Reset the global registry before each test."""
    _global_registry._tools.clear()
    yield
    _global_registry._tools.clear()


class TestToolDecoratorBasics:
    """Tests for basic tool decorator functionality."""
    
    def test_decorator_with_valid_metadata(self):
        """Test that decorator works with valid metadata."""
        @tool(
            name="test_tool",
            description="A test tool",
            parameters={
                "param1": {
                    "type": "string",
                    "description": "First parameter",
                    "required": True
                }
            }
        )
        def test_function(param1: str) -> str:
            return f"Result: {param1}"
        
        # Function should still work
        result = test_function("hello")
        assert result == "Result: hello"
        
        # Tool should be registered
        registry = get_global_registry()
        tool_instance = registry.get_tool("test_tool")
        assert tool_instance is not None
        assert tool_instance.name == "test_tool"
        assert tool_instance.description == "A test tool"
    
    def test_decorator_preserves_function_behavior(self):
        """Test that decorator preserves original function behavior."""
        @tool(
            name="add",
            description="Add two numbers",
            parameters={
                "a": {"type": "number", "description": "First number", "required": True},
                "b": {"type": "number", "description": "Second number", "required": True}
            }
        )
        def add_function(a: float, b: float) -> float:
            return a + b
        
        # Test with different inputs
        assert add_function(2, 3) == 5
        assert add_function(10, -5) == 5
        assert add_function(1.5, 2.5) == 4.0
    
    def test_decorator_with_no_parameters(self):
        """Test decorator with a tool that has no parameters."""
        @tool(
            name="get_time",
            description="Get current time",
            parameters={}
        )
        def get_time() -> str:
            return "12:00"
        
        result = get_time()
        assert result == "12:00"
        
        registry = get_global_registry()
        tool_instance = registry.get_tool("get_time")
        assert tool_instance is not None
        assert len(tool_instance.parameters) == 0
    
    def test_decorator_registers_in_global_registry(self):
        """Test that decorator registers tool in global registry."""
        @tool(
            name="tool1",
            description="First tool",
            parameters={}
        )
        def tool1_func():
            return "tool1"
        
        @tool(
            name="tool2",
            description="Second tool",
            parameters={}
        )
        def tool2_func():
            return "tool2"
        
        registry = get_global_registry()
        tools = registry.list_tools()
        
        assert len(tools) == 2
        tool_names = [t.name for t in tools]
        assert "tool1" in tool_names
        assert "tool2" in tool_names
    
    def test_decorated_function_has_tool_attribute(self):
        """Test that decorated function has _tool attribute for introspection."""
        @tool(
            name="test",
            description="Test tool",
            parameters={}
        )
        def test_func():
            return "result"
        
        assert hasattr(test_func, "_tool")
        assert test_func._tool.name == "test"
        assert test_func._tool.description == "Test tool"


class TestToolDecoratorParameterValidation:
    """Tests for parameter validation in the decorator."""
    
    def test_decorator_with_all_parameter_fields(self):
        """Test decorator with all parameter fields specified."""
        @tool(
            name="calculator",
            description="Calculator tool",
            parameters={
                "operation": {
                    "type": "string",
                    "description": "Operation to perform",
                    "required": True,
                    "enum": ["add", "subtract"],
                    "default": "add"
                }
            }
        )
        def calculator(operation: str = "add") -> str:
            return operation
        
        registry = get_global_registry()
        tool_instance = registry.get_tool("calculator")
        
        param_spec = tool_instance.parameters["operation"]
        assert param_spec.type == "string"
        assert param_spec.description == "Operation to perform"
        assert param_spec.required is True
        assert param_spec.enum == ["add", "subtract"]
        assert param_spec.default == "add"
    
    def test_decorator_with_optional_parameters(self):
        """Test decorator with optional parameters (required=False)."""
        @tool(
            name="greet",
            description="Greet someone",
            parameters={
                "name": {
                    "type": "string",
                    "description": "Name to greet",
                    "required": True
                },
                "greeting": {
                    "type": "string",
                    "description": "Greeting message",
                    "required": False
                }
            }
        )
        def greet(name: str, greeting: str = "Hello") -> str:
            return f"{greeting}, {name}!"
        
        registry = get_global_registry()
        tool_instance = registry.get_tool("greet")
        
        assert tool_instance.parameters["name"].required is True
        assert tool_instance.parameters["greeting"].required is False
    
    def test_decorator_with_multiple_parameter_types(self):
        """Test decorator with different parameter types."""
        @tool(
            name="multi_type",
            description="Tool with multiple types",
            parameters={
                "text": {"type": "string", "description": "Text param", "required": True},
                "count": {"type": "number", "description": "Number param", "required": True},
                "flag": {"type": "boolean", "description": "Boolean param", "required": True},
                "items": {"type": "array", "description": "Array param", "required": True},
                "config": {"type": "object", "description": "Object param", "required": True}
            }
        )
        def multi_type_func(text, count, flag, items, config):
            return "ok"
        
        registry = get_global_registry()
        tool_instance = registry.get_tool("multi_type")
        
        assert tool_instance.parameters["text"].type == "string"
        assert tool_instance.parameters["count"].type == "number"
        assert tool_instance.parameters["flag"].type == "boolean"
        assert tool_instance.parameters["items"].type == "array"
        assert tool_instance.parameters["config"].type == "object"
    
    def test_decorator_validates_parameter_spec(self):
        """Test that decorator validates parameter specifications."""
        # Invalid type should raise error
        with pytest.raises(ValueError, match="Invalid type"):
            @tool(
                name="bad_type",
                description="Tool with bad type",
                parameters={
                    "param": {
                        "type": "invalid_type",
                        "description": "Bad param",
                        "required": True
                    }
                }
            )
            def bad_type_func(param):
                return param
    
    def test_decorator_validates_enum_consistency(self):
        """Test that decorator validates enum value consistency with type."""
        # Enum values must match type
        with pytest.raises(ValueError, match="does not match type"):
            @tool(
                name="bad_enum",
                description="Tool with bad enum",
                parameters={
                    "param": {
                        "type": "string",
                        "description": "Param with bad enum",
                        "required": True,
                        "enum": ["valid", 123]  # 123 doesn't match string type
                    }
                }
            )
            def bad_enum_func(param):
                return param
    
    def test_decorator_validates_default_consistency(self):
        """Test that decorator validates default value consistency with type."""
        # Default value must match type
        with pytest.raises(ValueError, match="does not match type"):
            @tool(
                name="bad_default",
                description="Tool with bad default",
                parameters={
                    "param": {
                        "type": "number",
                        "description": "Param with bad default",
                        "required": False,
                        "default": "not_a_number"
                    }
                }
            )
            def bad_default_func(param=0):
                return param


class TestToolDecoratorErrorHandling:
    """Tests for error handling in the decorator."""
    
    def test_decorator_requires_name(self):
        """Test that decorator requires a name."""
        with pytest.raises(ValueError, match="name must be a non-empty string"):
            @tool(
                name="",
                description="Test",
                parameters={}
            )
            def func():
                pass
    
    def test_decorator_requires_description(self):
        """Test that decorator requires a description."""
        with pytest.raises(ValueError, match="description must be a non-empty string"):
            @tool(
                name="test",
                description="",
                parameters={}
            )
            def func():
                pass
    
    def test_decorator_requires_parameters_dict(self):
        """Test that decorator requires parameters to be a dict."""
        with pytest.raises(ValueError, match="Parameters must be a dictionary"):
            @tool(
                name="test",
                description="Test",
                parameters="not_a_dict"
            )
            def func():
                pass
    
    def test_decorator_validates_parameter_dict_structure(self):
        """Test that decorator validates each parameter is a dict."""
        with pytest.raises(ValueError, match="specification must be a dictionary"):
            @tool(
                name="test",
                description="Test",
                parameters={
                    "param1": "not_a_dict"
                }
            )
            def func(param1):
                pass
    
    def test_decorator_requires_parameter_type(self):
        """Test that decorator requires type field in parameter spec."""
        with pytest.raises(ValueError, match="must have a 'type' field"):
            @tool(
                name="test",
                description="Test",
                parameters={
                    "param1": {
                        "description": "A parameter"
                    }
                }
            )
            def func(param1):
                pass
    
    def test_decorator_requires_parameter_description(self):
        """Test that decorator requires description field in parameter spec."""
        with pytest.raises(ValueError, match="must have a 'description' field"):
            @tool(
                name="test",
                description="Test",
                parameters={
                    "param1": {
                        "type": "string"
                    }
                }
            )
            def func(param1):
                pass
    
    def test_decorator_validates_tool_name_format(self):
        """Test that decorator validates tool name format (alphanumeric with underscores)."""
        # Invalid characters should raise error
        with pytest.raises(ValueError, match="alphanumeric with underscores"):
            @tool(
                name="invalid-name-with-dashes",
                description="Test",
                parameters={}
            )
            def func():
                pass
    
    def test_decorator_prevents_duplicate_registration(self):
        """Test that decorator prevents duplicate tool names."""
        @tool(
            name="duplicate",
            description="First tool",
            parameters={}
        )
        def func1():
            return "first"
        
        # Attempting to register another tool with same name should raise error
        with pytest.raises(ValueError, match="already registered"):
            @tool(
                name="duplicate",
                description="Second tool",
                parameters={}
            )
            def func2():
                return "second"


class TestToolDecoratorIntegration:
    """Integration tests for tool decorator with registry."""
    
    def test_decorated_tool_can_be_executed_via_registry(self):
        """Test that decorated tool can be executed through the registry."""
        @tool(
            name="multiply",
            description="Multiply two numbers",
            parameters={
                "a": {"type": "number", "description": "First number", "required": True},
                "b": {"type": "number", "description": "Second number", "required": True}
            }
        )
        def multiply(a: float, b: float) -> float:
            return a * b
        
        registry = get_global_registry()
        result = registry.execute("multiply", {"a": 6, "b": 7})
        
        assert result == 42
    
    def test_decorated_tool_parameter_validation_via_registry(self):
        """Test that parameter validation works when executing via registry."""
        @tool(
            name="test",
            description="Test tool",
            parameters={
                "value": {"type": "number", "description": "A number", "required": True}
            }
        )
        def test_func(value: float) -> float:
            return value * 2
        
        registry = get_global_registry()
        
        # Valid execution
        result = registry.execute("test", {"value": 5})
        assert result == 10
        
        # Invalid type should raise error
        from agent import ParameterValidationException
        with pytest.raises(ParameterValidationException):
            registry.execute("test", {"value": "not_a_number"})
    
    def test_decorated_tool_to_dict_format(self):
        """Test that decorated tool can be serialized to dict format."""
        @tool(
            name="calculator",
            description="Performs arithmetic",
            parameters={
                "operation": {
                    "type": "string",
                    "description": "Operation",
                    "required": True,
                    "enum": ["add", "subtract"]
                },
                "a": {"type": "number", "description": "First operand", "required": True},
                "b": {"type": "number", "description": "Second operand", "required": True}
            }
        )
        def calculator(operation: str, a: float, b: float) -> float:
            if operation == "add":
                return a + b
            return a - b
        
        registry = get_global_registry()
        tool_instance = registry.get_tool("calculator")
        tool_dict = tool_instance.to_dict()
        
        assert tool_dict["name"] == "calculator"
        assert tool_dict["description"] == "Performs arithmetic"
        assert "input_schema" in tool_dict
        assert tool_dict["input_schema"]["type"] == "object"
        assert "operation" in tool_dict["input_schema"]["properties"]
        assert "a" in tool_dict["input_schema"]["properties"]
        assert "b" in tool_dict["input_schema"]["properties"]
        assert set(tool_dict["input_schema"]["required"]) == {"operation", "a", "b"}
    
    def test_multiple_decorated_tools_coexist(self):
        """Test that multiple decorated tools can coexist in registry."""
        @tool(name="tool1", description="First", parameters={})
        def func1():
            return 1
        
        @tool(name="tool2", description="Second", parameters={})
        def func2():
            return 2
        
        @tool(name="tool3", description="Third", parameters={})
        def func3():
            return 3
        
        registry = get_global_registry()
        
        assert registry.execute("tool1", {}) == 1
        assert registry.execute("tool2", {}) == 2
        assert registry.execute("tool3", {}) == 3
        
        tools = registry.list_tools()
        assert len(tools) == 3


class TestToolDecoratorEdgeCases:
    """Tests for edge cases in the decorator."""
    
    def test_decorator_with_function_that_raises_exception(self):
        """Test decorator with a function that raises an exception."""
        @tool(
            name="error_tool",
            description="A tool that raises an error",
            parameters={}
        )
        def error_func():
            raise ValueError("Intentional error")
        
        # Direct call should raise
        with pytest.raises(ValueError, match="Intentional error"):
            error_func()
        
        # Execution via registry should return error object
        registry = get_global_registry()
        result = registry.execute("error_tool", {})
        
        assert isinstance(result, dict)
        assert result["error"] is True
        assert "Intentional error" in result["message"]
    
    def test_decorator_preserves_function_name_and_docstring(self):
        """Test that decorator preserves function metadata."""
        @tool(
            name="test_tool",
            description="Test",
            parameters={}
        )
        def my_function():
            """This is my docstring."""
            return "result"
        
        assert my_function.__name__ == "my_function"
        assert my_function.__doc__ == "This is my docstring."
    
    def test_decorator_with_complex_function_signature(self):
        """Test decorator with complex function signature."""
        @tool(
            name="complex",
            description="Complex function",
            parameters={
                "a": {"type": "number", "description": "A", "required": True},
                "b": {"type": "number", "description": "B", "required": False},
                "c": {"type": "number", "description": "C", "required": False}
            }
        )
        def complex_func(a, b=10, c=20):
            return a + b + c
        
        # Test with different argument combinations
        assert complex_func(5) == 35
        assert complex_func(5, 15) == 40
        assert complex_func(5, 15, 25) == 45
        assert complex_func(5, c=30) == 45
    
    def test_decorator_with_varargs_and_kwargs(self):
        """Test that decorator works with *args and **kwargs."""
        @tool(
            name="flexible",
            description="Flexible function",
            parameters={
                "x": {"type": "number", "description": "X", "required": True}
            }
        )
        def flexible_func(x, *args, **kwargs):
            return x + sum(args) + sum(kwargs.values())
        
        result = flexible_func(10, 5, 3, extra=2)
        assert result == 20
    
    def test_get_global_registry_returns_same_instance(self):
        """Test that get_global_registry always returns the same instance."""
        registry1 = get_global_registry()
        registry2 = get_global_registry()
        
        assert registry1 is registry2
        assert registry1 is _global_registry
    
    def test_decorator_with_lambda_function(self):
        """Test that decorator works with lambda functions."""
        # Note: This is not recommended practice, but should work
        decorated_lambda = tool(
            name="lambda_tool",
            description="Lambda tool",
            parameters={"x": {"type": "number", "description": "X", "required": True}}
        )(lambda x: x * 2)
        
        result = decorated_lambda(5)
        assert result == 10
        
        registry = get_global_registry()
        assert registry.get_tool("lambda_tool") is not None
