"""
Calculator tool for basic arithmetic operations.

This tool provides add, subtract, multiply, and divide operations.
"""

from agent import tool


@tool(
    name="calculator",
    description="Performs basic arithmetic operations (add, subtract, multiply, divide)",
    parameters={
        "operation": {
            "type": "string",
            "description": "The arithmetic operation to perform",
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
    """
    Perform basic arithmetic operations.
    
    Args:
        operation: The operation to perform (add, subtract, multiply, divide)
        a: First operand
        b: Second operand
        
    Returns:
        The result of the arithmetic operation
        
    Raises:
        ValueError: If operation is invalid or division by zero is attempted
    """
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
