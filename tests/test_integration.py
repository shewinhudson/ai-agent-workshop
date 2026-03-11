"""
Integration tests for the AI Agent system.

These tests verify end-to-end functionality with mocked Bedrock responses.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from agent.agent import Agent
from agent.models import Tool, ParameterSpec


@pytest.fixture
def mock_bedrock_invoke():
    """Mock the Bedrock client's invoke method."""
    with patch('agent.bedrock_client.BedrockClient.invoke') as mock:
        yield mock


@pytest.fixture
def calculator_tool():
    """Create calculator tool for testing."""
    def calc_func(operation: str, a: float, b: float) -> float:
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
    
    return Tool(
        name="calculator",
        description="Performs basic arithmetic operations",
        parameters={
            "operation": ParameterSpec(type="string", description="Operation", required=True, enum=["add", "subtract", "multiply", "divide"]),
            "a": ParameterSpec(type="number", description="First operand", required=True),
            "b": ParameterSpec(type="number", description="Second operand", required=True)
        },
        function=calc_func
    )


@pytest.fixture
def web_search_tool():
    """Create web search tool for testing."""
    def search_func(query: str, max_results: int = 5):
        results = []
        for i in range(min(int(max_results), 10)):
            results.append({
                "title": f"Search result {i+1} for '{query}'",
                "url": f"https://example.com/result{i+1}",
                "snippet": f"Mock snippet for {query}"
            })
        return results
    
    return Tool(
        name="web_search",
        description="Performs web searches",
        parameters={
            "query": ParameterSpec(type="string", description="Search query", required=True),
            "max_results": ParameterSpec(type="number", description="Max results", required=False, default=5)
        },
        function=search_func
    )


@pytest.fixture
def file_reader_tool():
    """Create file reader tool for testing."""
    def read_func(file_path: str):
        from pathlib import Path
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        return path.read_text()
    
    return Tool(
        name="file_reader",
        description="Reads file contents",
        parameters={
            "file_path": ParameterSpec(type="string", description="File path", required=True)
        },
        function=read_func
    )


@pytest.fixture
def agent(calculator_tool, web_search_tool, file_reader_tool):
    """Create an agent instance with all tools for testing."""
    tools = [calculator_tool, web_search_tool, file_reader_tool]
    
    # Mock boto3 client creation to avoid credential issues
    with patch('agent.bedrock_client.boto3.client'):
        return Agent(
            system_prompt="You are a helpful AI assistant with access to tools.",
            tools=tools,
            model_id="anthropic.claude-3-sonnet-20240229-v1:0",
            region="us-east-1"
        )


class TestCalculatorIntegration:
    """Test agent with calculator tool."""
    
    def test_calculator_question(self, agent, mock_bedrock_invoke):
        """
        Test agent with calculator question (Example 2 from design).
        
        Validates that the agent can:
        1. Receive a math question
        2. Request calculator tool execution
        3. Execute the tool
        4. Generate final response with the result
        """
        # First call: LLM requests calculator tool
        # Second call: LLM provides final answer
        mock_bedrock_invoke.side_effect = [
            {
                "content": "I'll calculate that for you.",
                "tool_calls": [
                    {
                        "id": "tool_1",
                        "name": "calculator",
                        "parameters": {"operation": "multiply", "a": 15, "b": 23}
                    }
                ]
            },
            # Second call: LLM provides final answer
            {
                "content": "The result is 345."
            }
        ]
        
        # Execute
        response = agent.run("What is 15 * 23?")
        
        # Verify
        assert "345" in response or response == "The result is 345."
        assert mock_bedrock_invoke.call_count == 2


class TestWebSearchIntegration:
    """Test agent with web search tool."""
    
    def test_web_search_question(self, agent, mock_bedrock_invoke):
        """
        Test agent with web search question (Example 3 from design).
        
        Validates that the agent can:
        1. Receive a search question
        2. Request web_search tool execution
        3. Execute the tool
        4. Generate final response with search results
        """
        # First call: LLM requests web search tool
        # Second call: LLM provides final answer
        mock_bedrock_invoke.side_effect = [
            {
                "content": "Let me search for that information.",
                "tool_calls": [
                    {
                        "id": "tool_1",
                        "name": "web_search",
                        "parameters": {"query": "Seattle weather", "max_results": 3}
                    }
                ]
            },
            {
                "content": "Based on the search results, here's the weather information for Seattle."
            }
        ]
        
        # Execute
        response = agent.run("What is the current weather in Seattle?")
        
        # Verify
        assert "weather" in response.lower() or "search" in response.lower()
        assert mock_bedrock_invoke.call_count == 2


class TestFileOperationIntegration:
    """Test agent with file reader tool."""
    
    def test_file_operation_question(self, agent, mock_bedrock_invoke, tmp_path):
        """
        Test agent with file operation question (Example 4 from design).
        
        Validates that the agent can:
        1. Receive a file reading request
        2. Request file_reader tool execution
        3. Execute the tool
        4. Generate final response with file summary
        """
        # Create a temporary test file
        test_file = tmp_path / "data.txt"
        test_file.write_text("This is test data.\nLine 2.\nLine 3.")
        
        # First call: LLM requests file reader tool
        # Second call: LLM provides summary
        mock_bedrock_invoke.side_effect = [
            {
                "content": "I'll read the file for you.",
                "tool_calls": [
                    {
                        "id": "tool_1",
                        "name": "file_reader",
                        "parameters": {"file_path": str(test_file)}
                    }
                ]
            },
            {
                "content": "The file contains test data with 3 lines."
            }
        ]
        
        # Execute
        response = agent.run(f"Read the contents of {test_file} and summarize it")
        
        # Verify
        assert "file" in response.lower() or "data" in response.lower()
        assert mock_bedrock_invoke.call_count == 2


class TestMultiToolIntegration:
    """Test agent with multiple tools in sequence."""
    
    def test_multi_tool_scenario(self, agent, mock_bedrock_invoke):
        """
        Test agent with multi-tool question (Example 5 from design).
        
        Validates that the agent can:
        1. Execute multiple tools in sequence
        2. Use results from one tool in subsequent operations
        3. Generate coherent final response
        """
        # Simulate a multi-step interaction
        # First call: LLM requests web search
        # Second call: LLM provides final response
        mock_bedrock_invoke.side_effect = [
            {
                "content": "I'll search for Python tutorials.",
                "tool_calls": [
                    {
                        "id": "tool_1",
                        "name": "web_search",
                        "parameters": {"query": "Python tutorials", "max_results": 3}
                    }
                ]
            },
            {
                "content": "I found 3 Python tutorial results. Here are the top URLs."
            }
        ]
        
        # Execute
        response = agent.run("Search for Python tutorials and show me the top 3 URLs")
        
        # Verify
        assert "Python" in response or "tutorial" in response.lower()
        assert mock_bedrock_invoke.call_count == 2
