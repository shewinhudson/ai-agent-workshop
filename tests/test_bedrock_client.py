"""
Unit tests for BedrockClient.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from botocore.exceptions import ClientError
from agent import BedrockClient


class TestBedrockClientInitialization:
    """Test BedrockClient initialization."""
    
    def test_init_with_valid_parameters(self):
        """Test initialization with valid model_id and region."""
        with patch('agent.bedrock_client.boto3.client'):
            client = BedrockClient(
                model_id="anthropic.claude-3-sonnet-20240229-v1:0",
                region="us-east-1"
            )
            assert client.model_id == "anthropic.claude-3-sonnet-20240229-v1:0"
            assert client.region == "us-east-1"
    
    def test_init_with_empty_model_id(self):
        """Test initialization with empty model_id raises ValueError."""
        with pytest.raises(ValueError, match="model_id must be a non-empty string"):
            BedrockClient(model_id="", region="us-east-1")
    
    def test_init_with_whitespace_model_id(self):
        """Test initialization with whitespace model_id raises ValueError."""
        with pytest.raises(ValueError, match="model_id must be a non-empty string"):
            BedrockClient(model_id="   ", region="us-east-1")
    
    def test_init_with_empty_region(self):
        """Test initialization with empty region raises ValueError."""
        with pytest.raises(ValueError, match="region must be a non-empty string"):
            BedrockClient(model_id="test-model", region="")
    
    def test_init_creates_boto3_client(self):
        """Test initialization creates boto3 bedrock-runtime client."""
        with patch('agent.bedrock_client.boto3.client') as mock_boto3:
            client = BedrockClient(
                model_id="test-model",
                region="us-west-2"
            )
            mock_boto3.assert_called_once_with(
                service_name="bedrock-runtime",
                region_name="us-west-2"
            )


class TestBedrockClientInvoke:
    """Test BedrockClient invoke method."""
    
    def test_invoke_with_empty_messages(self):
        """Test invoke with empty messages raises ValueError."""
        with patch('agent.bedrock_client.boto3.client'):
            client = BedrockClient(model_id="test-model")
            with pytest.raises(ValueError, match="messages must be a non-empty list"):
                client.invoke(messages=[])
    
    def test_invoke_success(self):
        """Test successful invoke returns parsed response."""
        with patch('agent.bedrock_client.boto3.client') as mock_boto3:
            mock_client = Mock()
            mock_boto3.return_value = mock_client
            
            # Mock successful response
            mock_client.converse.return_value = {
                "output": {
                    "message": {
                        "content": [
                            {"text": "Hello, world!"}
                        ]
                    }
                }
            }
            
            client = BedrockClient(model_id="test-model")
            result = client.invoke(messages=[{"role": "user", "content": "Hi"}])
            
            assert result["content"] == "Hello, world!"
            assert "tool_calls" not in result
    
    def test_invoke_with_tool_calls(self):
        """Test invoke returns tool calls when present."""
        with patch('agent.bedrock_client.boto3.client') as mock_boto3:
            mock_client = Mock()
            mock_boto3.return_value = mock_client
            
            # Mock response with tool calls
            mock_client.converse.return_value = {
                "output": {
                    "message": {
                        "content": [
                            {"text": "Let me calculate that."},
                            {
                                "toolUse": {
                                    "toolUseId": "tool-123",
                                    "name": "calculator",
                                    "input": {"a": 5, "b": 3}
                                }
                            }
                        ]
                    }
                }
            }
            
            client = BedrockClient(model_id="test-model")
            result = client.invoke(messages=[{"role": "user", "content": "What is 5+3?"}])
            
            assert result["content"] == "Let me calculate that."
            assert len(result["tool_calls"]) == 1
            assert result["tool_calls"][0]["id"] == "tool-123"
            assert result["tool_calls"][0]["name"] == "calculator"
            assert result["tool_calls"][0]["parameters"] == {"a": 5, "b": 3}
    
    def test_invoke_retry_on_throttling(self):
        """Test invoke retries on throttling errors."""
        with patch('agent.bedrock_client.boto3.client') as mock_boto3:
            with patch('agent.bedrock_client.time.sleep') as mock_sleep:
                mock_client = Mock()
                mock_boto3.return_value = mock_client
                
                # First call fails with throttling, second succeeds
                mock_client.converse.side_effect = [
                    ClientError(
                        {"Error": {"Code": "ThrottlingException"}},
                        "converse"
                    ),
                    {
                        "output": {
                            "message": {
                                "content": [{"text": "Success"}]
                            }
                        }
                    }
                ]
                
                client = BedrockClient(model_id="test-model")
                result = client.invoke(messages=[{"role": "user", "content": "Hi"}])
                
                assert result["content"] == "Success"
                assert mock_client.converse.call_count == 2
                mock_sleep.assert_called_once_with(1)  # First retry waits 1 second
    
    def test_invoke_no_retry_on_validation_error(self):
        """Test invoke does not retry on validation errors."""
        with patch('agent.bedrock_client.boto3.client') as mock_boto3:
            mock_client = Mock()
            mock_boto3.return_value = mock_client
            
            mock_client.converse.side_effect = ClientError(
                {"Error": {"Code": "ValidationException"}},
                "converse"
            )
            
            client = BedrockClient(model_id="test-model")
            
            with pytest.raises(ClientError):
                client.invoke(messages=[{"role": "user", "content": "Hi"}])
            
            # Should only call once, no retries
            assert mock_client.converse.call_count == 1
    
    def test_invoke_max_retries_exceeded(self):
        """Test invoke raises error after max retries."""
        with patch('agent.bedrock_client.boto3.client') as mock_boto3:
            with patch('agent.bedrock_client.time.sleep'):
                mock_client = Mock()
                mock_boto3.return_value = mock_client
                
                # Always fail with server error
                mock_client.converse.side_effect = ClientError(
                    {"Error": {"Code": "InternalServerError"}},
                    "converse"
                )
                
                client = BedrockClient(model_id="test-model")
                
                with pytest.raises(ClientError):
                    client.invoke(messages=[{"role": "user", "content": "Hi"}])
                
                # Should try 3 times (max_retries=3)
                assert mock_client.converse.call_count == 3


class TestBedrockClientFormatRequest:
    """Test BedrockClient _format_request method."""
    
    def test_format_request_with_user_message(self):
        """Test formatting a simple user message."""
        with patch('agent.bedrock_client.boto3.client'):
            client = BedrockClient(model_id="test-model")
            
            result = client._format_request(
                messages=[{"role": "user", "content": "Hello"}]
            )
            
            assert "messages" in result
            assert len(result["messages"]) == 1
            assert result["messages"][0]["role"] == "user"
            assert result["messages"][0]["content"][0]["text"] == "Hello"
    
    def test_format_request_with_system_message(self):
        """Test formatting with system message."""
        with patch('agent.bedrock_client.boto3.client'):
            client = BedrockClient(model_id="test-model")
            
            result = client._format_request(
                messages=[
                    {"role": "system", "content": "You are helpful"},
                    {"role": "user", "content": "Hello"}
                ]
            )
            
            assert "system" in result
            assert result["system"][0]["text"] == "You are helpful"
            assert len(result["messages"]) == 1
    
    def test_format_request_with_tools(self):
        """Test formatting with tools."""
        with patch('agent.bedrock_client.boto3.client'):
            client = BedrockClient(model_id="test-model")
            
            tools = [{
                "name": "calculator",
                "description": "Performs calculations",
                "input_schema": {
                    "type": "object",
                    "properties": {"a": {"type": "number"}}
                }
            }]
            
            result = client._format_request(
                messages=[{"role": "user", "content": "Hello"}],
                tools=tools
            )
            
            assert "toolConfig" in result
            assert len(result["toolConfig"]["tools"]) == 1
            assert result["toolConfig"]["tools"][0]["toolSpec"]["name"] == "calculator"
    
    def test_format_request_with_assistant_tool_calls(self):
        """Test formatting assistant message with tool calls."""
        with patch('agent.bedrock_client.boto3.client'):
            client = BedrockClient(model_id="test-model")
            
            result = client._format_request(
                messages=[{
                    "role": "assistant",
                    "content": "Let me calculate",
                    "tool_calls": [{
                        "id": "tool-1",
                        "name": "calc",
                        "parameters": {"x": 5}
                    }]
                }]
            )
            
            assert len(result["messages"]) == 1
            msg = result["messages"][0]
            assert msg["role"] == "assistant"
            assert len(msg["content"]) == 2
            assert msg["content"][0]["text"] == "Let me calculate"
            assert msg["content"][1]["toolUse"]["toolUseId"] == "tool-1"
    
    def test_format_request_with_tool_result(self):
        """Test formatting tool result message."""
        with patch('agent.bedrock_client.boto3.client'):
            client = BedrockClient(model_id="test-model")
            
            result = client._format_request(
                messages=[{
                    "role": "tool",
                    "content": "Result: 8",
                    "tool_call_id": "tool-1"
                }]
            )
            
            assert len(result["messages"]) == 1
            msg = result["messages"][0]
            assert msg["role"] == "user"
            assert "toolResult" in msg["content"][0]
            assert msg["content"][0]["toolResult"]["toolUseId"] == "tool-1"


class TestBedrockClientParseResponse:
    """Test BedrockClient _parse_response method."""
    
    def test_parse_response_with_text_only(self):
        """Test parsing response with only text content."""
        with patch('agent.bedrock_client.boto3.client'):
            client = BedrockClient(model_id="test-model")
            
            response = {
                "output": {
                    "message": {
                        "content": [
                            {"text": "Hello, "},
                            {"text": "world!"}
                        ]
                    }
                }
            }
            
            result = client._parse_response(response)
            
            assert result["content"] == "Hello, world!"
            assert "tool_calls" not in result
    
    def test_parse_response_with_tool_use(self):
        """Test parsing response with tool use."""
        with patch('agent.bedrock_client.boto3.client'):
            client = BedrockClient(model_id="test-model")
            
            response = {
                "output": {
                    "message": {
                        "content": [
                            {
                                "toolUse": {
                                    "toolUseId": "tool-123",
                                    "name": "calculator",
                                    "input": {"operation": "add", "a": 5, "b": 3}
                                }
                            }
                        ]
                    }
                }
            }
            
            result = client._parse_response(response)
            
            assert result["content"] == ""
            assert len(result["tool_calls"]) == 1
            assert result["tool_calls"][0]["id"] == "tool-123"
            assert result["tool_calls"][0]["name"] == "calculator"
            assert result["tool_calls"][0]["parameters"]["operation"] == "add"
    
    def test_parse_response_with_text_and_tool_use(self):
        """Test parsing response with both text and tool use."""
        with patch('agent.bedrock_client.boto3.client'):
            client = BedrockClient(model_id="test-model")
            
            response = {
                "output": {
                    "message": {
                        "content": [
                            {"text": "Let me calculate that for you."},
                            {
                                "toolUse": {
                                    "toolUseId": "tool-456",
                                    "name": "calculator",
                                    "input": {"x": 10}
                                }
                            }
                        ]
                    }
                }
            }
            
            result = client._parse_response(response)
            
            assert result["content"] == "Let me calculate that for you."
            assert len(result["tool_calls"]) == 1
            assert result["tool_calls"][0]["id"] == "tool-456"
    
    def test_parse_response_empty_content(self):
        """Test parsing response with empty content."""
        with patch('agent.bedrock_client.boto3.client'):
            client = BedrockClient(model_id="test-model")
            
            response = {
                "output": {
                    "message": {
                        "content": []
                    }
                }
            }
            
            result = client._parse_response(response)
            
            assert result["content"] == ""
            assert "tool_calls" not in result
