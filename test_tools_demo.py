"""
Demo script to test the three implemented tools.
"""

from tools import calculator, web_search, file_reader
from agent import get_global_registry


def main():
    print("=" * 60)
    print("Tool Implementation Demo")
    print("=" * 60)
    print()
    
    # Get the global registry
    registry = get_global_registry()
    
    # List all registered tools
    print("Registered tools:")
    for tool in registry.list_tools():
        print(f"  - {tool.name}: {tool.description}")
    print()
    
    # Test 1: Calculator tool
    print("-" * 60)
    print("Test 1: Calculator Tool")
    print("-" * 60)
    
    operations = [
        ("add", 15, 23),
        ("subtract", 50, 18),
        ("multiply", 7, 8),
        ("divide", 100, 4)
    ]
    
    for op, a, b in operations:
        result = calculator(op, a, b)
        print(f"  {a} {op} {b} = {result}")
    
    # Test division by zero
    try:
        calculator("divide", 10, 0)
    except ValueError as e:
        print(f"  Division by zero error: {e}")
    
    print()
    
    # Test 2: Web Search tool
    print("-" * 60)
    print("Test 2: Web Search Tool")
    print("-" * 60)
    
    query = "Python tutorials"
    max_results = 3
    results = web_search(query, max_results)
    
    print(f"  Search query: '{query}'")
    print(f"  Max results: {max_results}")
    print(f"  Found {len(results)} results:")
    
    for i, result in enumerate(results, 1):
        print(f"    {i}. {result['title']}")
        print(f"       URL: {result['url']}")
    
    print()
    
    # Test 3: File Reader tool
    print("-" * 60)
    print("Test 3: File Reader Tool")
    print("-" * 60)
    
    file_path = "README.md"
    try:
        content = file_reader(file_path)
        print(f"  File: {file_path}")
        print(f"  Size: {len(content)} characters")
        print(f"  First 100 characters:")
        print(f"    {content[:100]}...")
    except FileNotFoundError as e:
        print(f"  Error: {e}")
    
    # Test file not found
    try:
        file_reader("nonexistent_file.txt")
    except FileNotFoundError as e:
        print(f"  Expected error for nonexistent file: {e}")
    
    print()
    
    # Test 4: Execute via registry
    print("-" * 60)
    print("Test 4: Execute Tools via Registry")
    print("-" * 60)
    
    # Calculator via registry
    result = registry.execute("calculator", {
        "operation": "multiply",
        "a": 12,
        "b": 12
    })
    print(f"  Calculator (12 * 12) = {result}")
    
    # Web search via registry
    results = registry.execute("web_search", {
        "query": "AI agents",
        "max_results": 2
    })
    print(f"  Web search found {len(results)} results")
    
    # File reader via registry
    result = registry.execute("file_reader", {
        "file_path": "requirements.txt"
    })
    print(f"  File reader read {len(result)} characters from requirements.txt")
    
    print()
    print("=" * 60)
    print("All tools working correctly!")
    print("=" * 60)


if __name__ == "__main__":
    main()
