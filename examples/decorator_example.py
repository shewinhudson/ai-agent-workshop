"""
Example demonstrating the @tool decorator usage.

This example shows how to use the @tool decorator to create tools
that can be automatically registered and executed by the agent system.
"""

from agent import tool, get_global_registry


# Example 1: Simple calculator tool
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
    """Perform arithmetic operations."""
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
    else:
        raise ValueError(f"Unknown operation: {operation}")


# Example 2: String manipulation tool
@tool(
    name="string_transform",
    description="Transform strings in various ways",
    parameters={
        "text": {
            "type": "string",
            "description": "The text to transform",
            "required": True
        },
        "operation": {
            "type": "string",
            "description": "The transformation to apply",
            "enum": ["uppercase", "lowercase", "reverse", "length"],
            "required": True
        }
    }
)
def string_transform(text: str, operation: str) -> str:
    """Transform strings."""
    if operation == "uppercase":
        return text.upper()
    elif operation == "lowercase":
        return text.lower()
    elif operation == "reverse":
        return text[::-1]
    elif operation == "length":
        return str(len(text))
    else:
        raise ValueError(f"Unknown operation: {operation}")


# Example 3: Tool with optional parameters
@tool(
    name="greet",
    description="Generate a greeting message",
    parameters={
        "name": {
            "type": "string",
            "description": "Name of the person to greet",
            "required": True
        },
        "greeting": {
            "type": "string",
            "description": "Greeting to use",
            "required": False,
            "default": "Hello"
        },
        "punctuation": {
            "type": "string",
            "description": "Punctuation to use",
            "required": False,
            "default": "!"
        }
    }
)
def greet(name: str, greeting: str = "Hello", punctuation: str = "!") -> str:
    """Generate a greeting."""
    return f"{greeting}, {name}{punctuation}"


def main():
    """Demonstrate the decorator functionality."""
    print("=== Tool Decorator Example ===\n")
    
    # Get the global registry
    registry = get_global_registry()
    
    # List all registered tools
    print("Registered tools:")
    for tool in registry.list_tools():
        print(f"  - {tool.name}: {tool.description}")
    print()
    
    # Example 1: Use calculator directly
    print("Example 1: Direct function call")
    result = calculator("add", 15, 27)
    print(f"  calculator('add', 15, 27) = {result}")
    print()
    
    # Example 2: Execute via registry
    print("Example 2: Execute via registry")
    result = registry.execute("calculator", {
        "operation": "multiply",
        "a": 6,
        "b": 7
    })
    print(f"  registry.execute('calculator', {{'operation': 'multiply', 'a': 6, 'b': 7}}) = {result}")
    print()
    
    # Example 3: String transformation
    print("Example 3: String transformation")
    result = string_transform("Hello World", "uppercase")
    print(f"  string_transform('Hello World', 'uppercase') = {result}")
    print()
    
    # Example 4: Tool with optional parameters
    print("Example 4: Tool with optional parameters")
    result1 = greet("Alice")
    result2 = greet("Bob", greeting="Hi")
    result3 = greet("Charlie", greeting="Hey", punctuation=".")
    print(f"  greet('Alice') = {result1}")
    print(f"  greet('Bob', greeting='Hi') = {result2}")
    print(f"  greet('Charlie', greeting='Hey', punctuation='.') = {result3}")
    print()
    
    # Example 5: Get tool metadata for LLM
    print("Example 5: Tool metadata for LLM")
    calc_tool = registry.get_tool("calculator")
    tool_dict = calc_tool.to_dict()
    print(f"  Tool name: {tool_dict['name']}")
    print(f"  Tool description: {tool_dict['description']}")
    print(f"  Required parameters: {tool_dict['input_schema'].get('required', [])}")
    print()
    
    # Example 6: Error handling
    print("Example 6: Error handling")
    result = registry.execute("calculator", {
        "operation": "divide",
        "a": 10,
        "b": 0
    })
    if isinstance(result, dict) and result.get("error"):
        print(f"  Error occurred: {result['message']}")
    print()


if __name__ == "__main__":
    main()
