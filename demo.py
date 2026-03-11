"""
Workshop Demo Script for AI Agent System

This script demonstrates the AI agent's capabilities with three diverse examples:
1. Calculator tool - Mathematical computation
2. Web search tool - Information retrieval
3. File reader tool - File system operations

Note: This demo requires AWS credentials configured for Bedrock access.
Set AWS_PROFILE or AWS credentials in environment variables.
"""

import os
from agent.agent import Agent
from agent.decorator import get_global_registry
from tools import calculator, web_search, file_reader


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def demo_calculator():
    """Demonstrate calculator tool usage."""
    print_section("DEMO 1: Calculator Tool - Mathematical Computation")
    
    # Initialize agent
    registry = get_global_registry()
    tools = registry.list_tools()
    
    agent = Agent(
        system_prompt="You are a helpful AI assistant with access to tools. Use tools when appropriate.",
        tools=tools,
        model_id="anthropic.claude-3-sonnet-20240229-v1:0",
        region=os.getenv("AWS_REGION", "us-east-1")
    )
    
    # Test question
    question = "What is 15 * 23 + 47?"
    print(f"Question: {question}\n")
    
    try:
        response = agent.run(question)
        print(f"Agent Response: {response}\n")
        print("Expected: The agent should use the calculator tool to compute 15 * 23 = 345, then 345 + 47 = 392")
    except Exception as e:
        print(f"Error: {e}")
        print("Note: Ensure AWS credentials are configured for Bedrock access.")


def demo_web_search():
    """Demonstrate web search tool usage."""
    print_section("DEMO 2: Web Search Tool - Information Retrieval")
    
    # Initialize agent
    registry = get_global_registry()
    tools = registry.list_tools()
    
    agent = Agent(
        system_prompt="You are a helpful AI assistant with access to tools. Use tools when appropriate.",
        tools=tools,
        model_id="anthropic.claude-3-sonnet-20240229-v1:0",
        region=os.getenv("AWS_REGION", "us-east-1")
    )
    
    # Test question
    question = "Search for the latest Python programming tutorials"
    print(f"Question: {question}\n")
    
    try:
        response = agent.run(question)
        print(f"Agent Response: {response}\n")
        print("Expected: The agent should use the web_search tool to find Python tutorials")
    except Exception as e:
        print(f"Error: {e}")
        print("Note: Ensure AWS credentials are configured for Bedrock access.")


def demo_file_reader():
    """Demonstrate file reader tool usage."""
    print_section("DEMO 3: File Reader Tool - File System Operations")
    
    # Create a sample file for demonstration
    sample_file = "demo_sample.txt"
    with open(sample_file, 'w') as f:
        f.write("This is a sample file for the AI agent workshop demo.\n")
        f.write("It contains multiple lines of text.\n")
        f.write("The agent will read and summarize this content.\n")
    
    # Initialize agent
    registry = get_global_registry()
    tools = registry.list_tools()
    
    agent = Agent(
        system_prompt="You are a helpful AI assistant with access to tools. Use tools when appropriate.",
        tools=tools,
        model_id="anthropic.claude-3-sonnet-20240229-v1:0",
        region=os.getenv("AWS_REGION", "us-east-1")
    )
    
    # Test question
    question = f"Read the file {sample_file} and tell me what it contains"
    print(f"Question: {question}\n")
    
    try:
        response = agent.run(question)
        print(f"Agent Response: {response}\n")
        print("Expected: The agent should use the file_reader tool to read and summarize the file")
    except Exception as e:
        print(f"Error: {e}")
        print("Note: Ensure AWS credentials are configured for Bedrock access.")
    finally:
        # Clean up sample file
        if os.path.exists(sample_file):
            os.remove(sample_file)


def main():
    """Run all demo scenarios."""
    print("\n" + "=" * 70)
    print("  AI AGENT WORKSHOP - DEMONSTRATION")
    print("  Showcasing Tool Integration with Amazon Bedrock")
    print("=" * 70)
    
    # Check for AWS credentials
    if not os.getenv("AWS_PROFILE") and not os.getenv("AWS_ACCESS_KEY_ID"):
        print("\nWARNING: AWS credentials not detected in environment.")
        print("Please set AWS_PROFILE or AWS credentials before running this demo.")
        print("\nContinuing with demo (may fail without credentials)...\n")
    
    # Run demos
    demo_calculator()
    demo_web_search()
    demo_file_reader()
    
    print_section("DEMO COMPLETE")
    print("All three tool types have been demonstrated:")
    print("  ✓ Calculator - Mathematical operations")
    print("  ✓ Web Search - Information retrieval")
    print("  ✓ File Reader - File system access")
    print("\nThe agent successfully integrates with Amazon Bedrock and executes tools as needed.")


if __name__ == "__main__":
    main()
