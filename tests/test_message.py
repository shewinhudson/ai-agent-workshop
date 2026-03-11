"""
Unit tests for Message and ToolCall models.
"""

import pytest
from agent.models import Message, ToolCall


class TestToolCall:
    """Tests for the ToolCall model."""
    
    def test_valid_tool_call(self):
        """Test creating a valid tool call."""
        tool_call = ToolCall(
            id="call_123",
            name="calculator",
            parameters={"operation": "add", "a": 5, "b": 3}
        )
        
        assert tool_call.id == "call_123"
        assert tool_call.name == "calculator"
        assert tool_call.parameters == {"operation": "add", "a": 5, "b": 3}
    
    def test_empty_id_raises_error(self):
        """Test that empty id raises validation error."""
        with pytest.raises(ValueError, match="Tool call id must be a non-empty string"):
            ToolCall(id="", name="calculator", parameters={})
    
    def test_whitespace_id_raises_error(self):
        """Test that whitespace-only id raises validation error."""
        with pytest.raises(ValueError, match="Tool call id must be a non-empty string"):
            ToolCall(id="   ", name="calculator", parameters={})
    
    def test_empty_name_raises_error(self):
        """Test that empty name raises validation error."""
        with pytest.raises(ValueError, match="Tool name must be a non-empty string"):
            ToolCall(id="call_123", name="", parameters={})
    
    def test_whitespace_name_raises_error(self):
        """Test that whitespace-only name raises validation error."""
        with pytest.raises(ValueError, match="Tool name must be a non-empty string"):
            ToolCall(id="call_123", name="   ", parameters={})
    
    def test_empty_parameters(self):
        """Test that empty parameters dictionary is valid."""
        tool_call = ToolCall(id="call_123", name="calculator", parameters={})
        assert tool_call.parameters == {}


class TestMessage:
    """Tests for the Message model."""
    
    def test_valid_user_message(self):
        """Test creating a valid user message."""
        message = Message(role="user", content="Hello, how are you?")
        
        assert message.role == "user"
        assert message.content == "Hello, how are you?"
        assert message.tool_calls is None
        assert message.tool_call_id is None
    
    def test_valid_assistant_message(self):
        """Test creating a valid assistant message."""
        message = Message(role="assistant", content="I'm doing well, thank you!")
        
        assert message.role == "assistant"
        assert message.content == "I'm doing well, thank you!"
        assert message.tool_calls is None
        assert message.tool_call_id is None
    
    def test_valid_assistant_message_with_tool_calls(self):
        """Test creating an assistant message with tool calls."""
        tool_call = ToolCall(
            id="call_123",
            name="calculator",
            parameters={"operation": "add", "a": 5, "b": 3}
        )
        message = Message(
            role="assistant",
            content="",
            tool_calls=[tool_call]
        )
        
        assert message.role == "assistant"
        assert message.content == ""
        assert len(message.tool_calls) == 1
        assert message.tool_calls[0].id == "call_123"
        assert message.tool_call_id is None
    
    def test_valid_tool_message(self):
        """Test creating a valid tool message."""
        message = Message(
            role="tool",
            content='{"result": 8}',
            tool_call_id="call_123"
        )
        
        assert message.role == "tool"
        assert message.content == '{"result": 8}'
        assert message.tool_calls is None
        assert message.tool_call_id == "call_123"
    
    def test_invalid_role_raises_error(self):
        """Test that invalid role raises validation error."""
        with pytest.raises(ValueError, match="Invalid role 'system'"):
            Message(role="system", content="You are a helpful assistant")
    
    def test_tool_calls_on_user_role_raises_error(self):
        """Test that tool_calls on user role raises validation error."""
        tool_call = ToolCall(id="call_123", name="calculator", parameters={})
        
        with pytest.raises(ValueError, match="tool_calls can only be set for assistant role"):
            Message(role="user", content="Hello", tool_calls=[tool_call])
    
    def test_tool_calls_on_tool_role_raises_error(self):
        """Test that tool_calls on tool role raises validation error."""
        tool_call = ToolCall(id="call_123", name="calculator", parameters={})
        
        with pytest.raises(ValueError, match="tool_calls can only be set for assistant role"):
            Message(role="tool", content="Result", tool_calls=[tool_call])
    
    def test_tool_call_id_on_user_role_raises_error(self):
        """Test that tool_call_id on user role raises validation error."""
        with pytest.raises(ValueError, match="tool_call_id can only be set for tool role"):
            Message(role="user", content="Hello", tool_call_id="call_123")
    
    def test_tool_call_id_on_assistant_role_raises_error(self):
        """Test that tool_call_id on assistant role raises validation error."""
        with pytest.raises(ValueError, match="tool_call_id can only be set for tool role"):
            Message(role="assistant", content="Hello", tool_call_id="call_123")
    
    def test_empty_content_is_valid(self):
        """Test that empty content is valid (for tool calls)."""
        message = Message(role="user", content="")
        assert message.content == ""
    
    def test_multiple_tool_calls(self):
        """Test assistant message with multiple tool calls."""
        tool_calls = [
            ToolCall(id="call_1", name="calculator", parameters={"a": 1, "b": 2}),
            ToolCall(id="call_2", name="web_search", parameters={"query": "test"})
        ]
        message = Message(role="assistant", content="", tool_calls=tool_calls)
        
        assert len(message.tool_calls) == 2
        assert message.tool_calls[0].name == "calculator"
        assert message.tool_calls[1].name == "web_search"
