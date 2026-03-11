"""
Unit tests for Agent class.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from agent import Agent, Tool, ParameterSpec


class TestAgentInitialization:
    """Test Agent initialization."""
    
    def test_init_with_valid_parameters(self):
        """Test initialization with valid system_prompt, tools, model_id, and region."""
        with patch('agent.agent.BedrockClient'):
            # Create a simple tool
            tool = Tool(
                name="test_tool",
                description="A test tool",
                parameters={},
                function=lambda: "result"
            )
            
            agent = Agent(
                system_prompt="You are a helpful assistant",
                tools=[tool],
                model_id="anthropic.claude-3-sonnet-20240229-v1:0",
                region="us-east-1"
            )
            
            assert agent.system_prompt == "You are a helpful assistant"
            assert len(agent.tools) == 1
            assert agent.model_id == "anthropic.claude-3-sonnet-20240229-v1:0"
            assert agent.region == "us-east-1"
            assert agent.max_iterations == 10
    
    def test_init_with_empty_system_prompt(self):
        """Test initialization with empty system_prompt raises ValueError."""
        tool = Tool(
            name="test_tool",
            description="A test tool",
            parameters={},
            function=lambda: "result"
        )
        
        with pytest.raises(ValueError, match="system_prompt must be a non-empty string"):
            Agent(
                system_prompt="",
                tools=[tool],
                model_id="test-model"
            )
    
    def test_init_with_whitespace_system_prompt(self):
        """Test initialization with whitespace system_prompt raises ValueError."""
        tool = Tool(
            name="test_tool",
            description="A test tool",
            parameters={},
            function=lambda: "result"
        )
        
        with pytest.raises(ValueError, match="system_prompt must be a non-empty string"):
            Agent(
                system_prompt="   ",
                tools=[tool],
                model_id="test-model"
            )
    
    def test_init_with_empty_tools_list(self):
        """Test initialization with empty tools list raises ValueError."""
        with pytest.raises(ValueError, match="tools must be a non-empty list"):
            Agent(
                system_prompt="You are helpful",
                tools=[],
                model_id="test-model"
            )
    
    def test_init_registers_all_tools(self):
        """Test initialization registers all tools in the registry."""
        with patch('agent.agent.BedrockClient'):
            tool1 = Tool(
                name="tool1",
                description="First tool",
                parameters={},
                function=lambda: "result1"
            )
            tool2 = Tool(
                name="tool2",
                description="Second tool",
                parameters={},
                function=lambda: "result2"
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool1, tool2],
                model_id="test-model"
            )
            
            assert agent.tool_registry.get_tool("tool1") is not None
            assert agent.tool_registry.get_tool("tool2") is not None
    
    def test_init_formats_tools_for_llm(self):
        """Test initialization formats tools for LLM consumption."""
        with patch('agent.agent.BedrockClient'):
            tool = Tool(
                name="calculator",
                description="Performs calculations",
                parameters={
                    "a": ParameterSpec(type="number", description="First number", required=True)
                },
                function=lambda a: a * 2
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            assert len(agent._formatted_tools) == 1
            assert agent._formatted_tools[0]["name"] == "calculator"
            assert "input_schema" in agent._formatted_tools[0]


class TestAgentRun:
    """Test Agent run method."""
    
    def test_run_with_empty_user_input(self):
        """Test run with empty user_input raises ValueError."""
        with patch('agent.agent.BedrockClient'):
            tool = Tool(
                name="test_tool",
                description="A test tool",
                parameters={},
                function=lambda: "result"
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            with pytest.raises(ValueError, match="user_input must be a non-empty string"):
                agent.run("")
    
    def test_run_with_whitespace_user_input(self):
        """Test run with whitespace user_input raises ValueError."""
        with patch('agent.agent.BedrockClient'):
            tool = Tool(
                name="test_tool",
                description="A test tool",
                parameters={},
                function=lambda: "result"
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            with pytest.raises(ValueError, match="user_input must be a non-empty string"):
                agent.run("   ")
    
    def test_run_simple_response_no_tools(self):
        """Test run returns simple response when no tools are called."""
        with patch('agent.agent.BedrockClient') as mock_bedrock_class:
            mock_bedrock = Mock()
            mock_bedrock_class.return_value = mock_bedrock
            
            # Mock LLM response without tool calls
            mock_bedrock.invoke.return_value = {
                "content": "Hello! How can I help you today?"
            }
            
            tool = Tool(
                name="test_tool",
                description="A test tool",
                parameters={},
                function=lambda: "result"
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            response = agent.run("Hi there!")
            
            assert response == "Hello! How can I help you today?"
            assert mock_bedrock.invoke.call_count == 1
    
    def test_run_with_single_tool_call(self):
        """Test run executes tool and returns final response."""
        with patch('agent.agent.BedrockClient') as mock_bedrock_class:
            mock_bedrock = Mock()
            mock_bedrock_class.return_value = mock_bedrock
            
            # First call: LLM requests tool
            # Second call: LLM returns final response
            mock_bedrock.invoke.side_effect = [
                {
                    "content": "Let me calculate that",
                    "tool_calls": [{
                        "id": "tool-1",
                        "name": "calculator",
                        "parameters": {"a": 5, "b": 3}
                    }]
                },
                {
                    "content": "The result is 8"
                }
            ]
            
            def calculator(a, b):
                return a + b
            
            tool = Tool(
                name="calculator",
                description="Adds two numbers",
                parameters={
                    "a": ParameterSpec(type="number", description="First number", required=True),
                    "b": ParameterSpec(type="number", description="Second number", required=True)
                },
                function=calculator
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            response = agent.run("What is 5 + 3?")
            
            assert response == "The result is 8"
            assert mock_bedrock.invoke.call_count == 2
    
    def test_run_with_multiple_tool_calls(self):
        """Test run handles multiple tool calls in sequence."""
        with patch('agent.agent.BedrockClient') as mock_bedrock_class:
            mock_bedrock = Mock()
            mock_bedrock_class.return_value = mock_bedrock
            
            # Simulate multiple tool calls
            mock_bedrock.invoke.side_effect = [
                {
                    "content": "Let me search for that",
                    "tool_calls": [{
                        "id": "tool-1",
                        "name": "search",
                        "parameters": {"query": "Python"}
                    }]
                },
                {
                    "content": "Now let me calculate",
                    "tool_calls": [{
                        "id": "tool-2",
                        "name": "calculator",
                        "parameters": {"a": 10, "b": 5}
                    }]
                },
                {
                    "content": "Here are the results"
                }
            ]
            
            search_tool = Tool(
                name="search",
                description="Searches the web",
                parameters={
                    "query": ParameterSpec(type="string", description="Search query", required=True)
                },
                function=lambda query: f"Results for {query}"
            )
            
            calc_tool = Tool(
                name="calculator",
                description="Performs calculations",
                parameters={
                    "a": ParameterSpec(type="number", description="First number", required=True),
                    "b": ParameterSpec(type="number", description="Second number", required=True)
                },
                function=lambda a, b: a + b
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[search_tool, calc_tool],
                model_id="test-model"
            )
            
            response = agent.run("Search for Python and add 10 + 5")
            
            assert response == "Here are the results"
            assert mock_bedrock.invoke.call_count == 3
    
    def test_run_max_iterations_exceeded(self):
        """Test run returns iteration limit message when max iterations exceeded."""
        with patch('agent.agent.BedrockClient') as mock_bedrock_class:
            mock_bedrock = Mock()
            mock_bedrock_class.return_value = mock_bedrock
            
            # Always return tool calls to trigger iteration limit
            mock_bedrock.invoke.return_value = {
                "content": "Calling tool",
                "tool_calls": [{
                    "id": "tool-1",
                    "name": "test_tool",
                    "parameters": {}
                }]
            }
            
            tool = Tool(
                name="test_tool",
                description="A test tool",
                parameters={},
                function=lambda: "result"
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            response = agent.run("Keep calling tools")
            
            assert response == "Unable to complete request within iteration limit"
            assert mock_bedrock.invoke.call_count == 10  # max_iterations
    
    def test_run_builds_correct_message_history(self):
        """Test run builds correct message history with system, user, assistant, and tool messages."""
        with patch('agent.agent.BedrockClient') as mock_bedrock_class:
            mock_bedrock = Mock()
            mock_bedrock_class.return_value = mock_bedrock
            
            # Capture the messages passed to invoke
            captured_messages = []
            
            def capture_invoke(messages, tools):
                captured_messages.append(messages.copy())
                if len(captured_messages) == 1:
                    return {
                        "content": "Using tool",
                        "tool_calls": [{
                            "id": "tool-1",
                            "name": "test_tool",
                            "parameters": {}
                        }]
                    }
                else:
                    return {"content": "Final response"}
            
            mock_bedrock.invoke.side_effect = capture_invoke
            
            tool = Tool(
                name="test_tool",
                description="A test tool",
                parameters={},
                function=lambda: "tool_result"
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            response = agent.run("Test input")
            
            # Check first call has system and user messages
            assert len(captured_messages[0]) == 2
            assert captured_messages[0][0]["role"] == "system"
            assert captured_messages[0][0]["content"] == "You are helpful"
            assert captured_messages[0][1]["role"] == "user"
            assert captured_messages[0][1]["content"] == "Test input"
            
            # Check second call has assistant and tool messages added
            assert len(captured_messages[1]) == 4
            assert captured_messages[1][2]["role"] == "assistant"
            assert captured_messages[1][3]["role"] == "tool"
            assert captured_messages[1][3]["tool_call_id"] == "tool-1"


class TestAgentExecuteTool:
    """Test Agent _execute_tool method."""
    
    def test_execute_tool_success(self):
        """Test _execute_tool successfully executes a tool."""
        with patch('agent.agent.BedrockClient'):
            def my_function(x):
                return x * 2
            
            tool = Tool(
                name="doubler",
                description="Doubles a number",
                parameters={
                    "x": ParameterSpec(type="number", description="Number to double", required=True)
                },
                function=my_function
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            result = agent._execute_tool("doubler", {"x": 5})
            
            assert result == 10
    
    def test_execute_tool_returns_error_on_exception(self):
        """Test _execute_tool returns error object when tool raises exception."""
        with patch('agent.agent.BedrockClient'):
            def failing_function():
                raise ValueError("Something went wrong")
            
            tool = Tool(
                name="failing_tool",
                description="A tool that fails",
                parameters={},
                function=failing_function
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            result = agent._execute_tool("failing_tool", {})
            
            assert isinstance(result, dict)
            assert result["error"] is True
            assert "Something went wrong" in result["message"]
            assert result["type"] == "ValueError"


class TestAgentFormatToolResult:
    """Test Agent _format_tool_result method."""
    
    def test_format_tool_result_string(self):
        """Test _format_tool_result with string result."""
        with patch('agent.agent.BedrockClient'):
            tool = Tool(
                name="test_tool",
                description="A test tool",
                parameters={},
                function=lambda: "result"
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            result = agent._format_tool_result("Hello, world!")
            
            assert result == "Hello, world!"
    
    def test_format_tool_result_dict(self):
        """Test _format_tool_result with dictionary result."""
        with patch('agent.agent.BedrockClient'):
            tool = Tool(
                name="test_tool",
                description="A test tool",
                parameters={},
                function=lambda: "result"
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            result = agent._format_tool_result({"key": "value", "number": 42})
            
            assert result == '{"key": "value", "number": 42}'
    
    def test_format_tool_result_number(self):
        """Test _format_tool_result with number result."""
        with patch('agent.agent.BedrockClient'):
            tool = Tool(
                name="test_tool",
                description="A test tool",
                parameters={},
                function=lambda: "result"
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            result = agent._format_tool_result(42)
            
            assert result == "42"
    
    def test_format_tool_result_list(self):
        """Test _format_tool_result with list result."""
        with patch('agent.agent.BedrockClient'):
            tool = Tool(
                name="test_tool",
                description="A test tool",
                parameters={},
                function=lambda: "result"
            )
            
            agent = Agent(
                system_prompt="You are helpful",
                tools=[tool],
                model_id="test-model"
            )
            
            result = agent._format_tool_result([1, 2, 3])
            
            assert result == "[1, 2, 3]"
