"""
Bedrock client for LLM inference with Amazon Bedrock.
"""

import time
from typing import Any, Dict, List, Optional, Tuple
import boto3
from botocore.exceptions import ClientError


class BedrockClient:
    """
    Client for interfacing with Amazon Bedrock for LLM inference.
    
    Attributes:
        model_id: The Bedrock model identifier
        region: AWS region for Bedrock service
        client: boto3 Bedrock Runtime client
    """
    
    def __init__(self, model_id: str, region: str = "us-east-1"):
        """
        Initialize the Bedrock client.
        
        Args:
            model_id: The Bedrock model identifier (e.g., "anthropic.claude-3-sonnet-20240229-v1:0")
            region: AWS region for Bedrock service (default: "us-east-1")
            
        Raises:
            ValueError: If model_id is empty
        """
        if not model_id or not model_id.strip():
            raise ValueError("model_id must be a non-empty string")
        
        if not region or not region.strip():
            raise ValueError("region must be a non-empty string")
        
        self.model_id = model_id
        self.region = region
        self.client = boto3.client(
            service_name="bedrock-runtime",
            region_name=region
        )
    
    def invoke(
        self,
        messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Invoke the Bedrock model with messages and optional tools.
        
        Implements exponential backoff retry logic for handling transient errors.
        
        Args:
            messages: List of message dictionaries with role and content
            tools: Optional list of tool definitions for the model
            max_retries: Maximum number of retry attempts (default: 3)
            
        Returns:
            Dictionary containing the model response with content and/or tool_calls
            
        Raises:
            ClientError: If the API call fails after all retries
            ValueError: If messages is empty or invalid
        """
        if not messages:
            raise ValueError("messages must be a non-empty list")
        
        request_body = self._format_request(messages, tools)
        
        # Exponential backoff retry logic
        for attempt in range(max_retries):
            try:
                response = self.client.converse(
                    modelId=self.model_id,
                    messages=request_body["messages"],
                    toolConfig=request_body.get("toolConfig"),
                    system=request_body.get("system")
                )
                
                return self._parse_response(response)
                
            except ClientError as e:
                error_code = e.response.get("Error", {}).get("Code", "")
                
                # Don't retry on client errors (4xx)
                if error_code in ["ValidationException", "AccessDeniedException", "ResourceNotFoundException"]:
                    raise
                
                # Retry on throttling and server errors (5xx)
                if attempt < max_retries - 1:
                    # Exponential backoff: 1s, 2s, 4s
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
                    continue
                
                # Max retries exceeded
                raise
    
    def _format_request(
        self,
        messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Format the request for the Bedrock Converse API.
        
        Args:
            messages: List of message dictionaries
            tools: Optional list of tool definitions
            
        Returns:
            Dictionary formatted for Bedrock Converse API
        """
        request_body: Dict[str, Any] = {}
        
        # Extract system message if present
        system_messages = []
        conversation_messages = []
        
        for msg in messages:
            if msg.get("role") == "system":
                system_messages.append({"text": msg.get("content", "")})
            else:
                # Format message for Converse API
                formatted_msg = self._format_message(msg)
                if formatted_msg:
                    conversation_messages.append(formatted_msg)
        
        request_body["messages"] = conversation_messages
        
        if system_messages:
            request_body["system"] = system_messages
        
        # Add tool configuration if tools are provided
        if tools:
            request_body["toolConfig"] = {
                "tools": [
                    {
                        "toolSpec": {
                            "name": tool["name"],
                            "description": tool["description"],
                            "inputSchema": {
                                "json": tool["input_schema"]
                            }
                        }
                    }
                    for tool in tools
                ]
            }
        
        return request_body
    
    def _format_message(self, msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Format a single message for the Converse API.
        
        Args:
            msg: Message dictionary with role and content
            
        Returns:
            Formatted message dictionary or None if invalid
        """
        role = msg.get("role")
        
        if role == "user":
            return {
                "role": "user",
                "content": [{"text": msg.get("content", "")}]
            }
        
        elif role == "assistant":
            formatted_msg = {"role": "assistant", "content": []}
            
            # Add text content if present
            if msg.get("content"):
                formatted_msg["content"].append({"text": msg["content"]})
            
            # Add tool use if present
            if msg.get("tool_calls"):
                for tool_call in msg["tool_calls"]:
                    formatted_msg["content"].append({
                        "toolUse": {
                            "toolUseId": tool_call.get("id", ""),
                            "name": tool_call.get("name", ""),
                            "input": tool_call.get("parameters", {})
                        }
                    })
            
            return formatted_msg if formatted_msg["content"] else None
        
        elif role == "tool":
            return {
                "role": "user",
                "content": [{
                    "toolResult": {
                        "toolUseId": msg.get("tool_call_id", ""),
                        "content": [{"text": msg.get("content", "")}]
                    }
                }]
            }
        
        return None
    
    def _parse_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse the Bedrock Converse API response.
        
        Args:
            response: Raw response from Bedrock Converse API
            
        Returns:
            Dictionary with 'content' (str) and optional 'tool_calls' (list)
        """
        result: Dict[str, Any] = {
            "content": "",
            "tool_calls": []
        }
        
        # Extract content from response
        output = response.get("output", {})
        message = output.get("message", {})
        content_blocks = message.get("content", [])
        
        for block in content_blocks:
            # Extract text content
            if "text" in block:
                result["content"] += block["text"]
            
            # Extract tool use
            elif "toolUse" in block:
                tool_use = block["toolUse"]
                result["tool_calls"].append({
                    "id": tool_use.get("toolUseId", ""),
                    "name": tool_use.get("name", ""),
                    "parameters": tool_use.get("input", {})
                })
        
        # Remove tool_calls if empty
        if not result["tool_calls"]:
            result.pop("tool_calls")
        
        return result
