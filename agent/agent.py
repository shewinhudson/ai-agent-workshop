"""
Main Agent class for orchestrating LLM interactions and tool execution.
"""

from typing import Any, Dict, List
from agent.models import Tool, Message, ToolCall
from agent.registry import ToolRegistry
from agent.bedrock_client import BedrockClient


class Agent:
    """
    Main agent that orchestrates interaction between user input, LLM, and tools.
    
    The agent manages conversation state, formats tools for LLM consumption,
    executes tool calls requested by the LLM, and generates final responses
    using Amazon Bedrock.
    
    Attributes:
        system_prompt: System prompt that defines agent behavior
        tools: List of Tool instances available to the agent
        model_id: Bedrock model identifier
        region: AWS region for Bedrock service
        bedrock_client: Client for Bedrock API interactions
        tool_registry: Registry for managing and executing tools
        max_iterations: Maximum number of tool execution iterations (default: 10)
    """
    
    def __init__(
        self,
        system_prompt: str,
        tools: List[Tool],
        model_id: str,
        region: str = "us-east-1"
    ):
        """
        Initialize the agent with system prompt, tools, and model configuration.
        
        Args:
            system_prompt: System prompt that defines agent behavior
            tools: List of Tool instances available to the agent
            model_id: Bedrock model identifier (e.g., "anthropic.claude-3-sonnet-20240229-v1:0")
            region: AWS region for Bedrock service (default: "us-east-1")
            
        Raises:
            ValueError: If system_prompt is empty or tools list is empty
        """
        # Validate inputs
        if not system_prompt or not system_prompt.strip():
            raise ValueError("system_prompt must be a non-empty string")
        
        if not tools:
            raise ValueError("tools must be a non-empty list")
        
        # Store configuration
        self.system_prompt = system_prompt
        self.tools = tools
        self.model_id = model_id
        self.region = region
        self.max_iterations = 10
        
        # Initialize Bedrock client
        self.bedrock_client = BedrockClient(model_id=model_id, region=region)
        
        # Initialize tool registry and register all tools
        self.tool_registry = ToolRegistry()
        for tool in tools:
            self.tool_registry.register(tool)
        
        # Format tools for LLM consumption (cache this)
        self._formatted_tools = self._format_tools_for_llm()
    
    def _format_tools_for_llm(self) -> List[Dict[str, Any]]:
        """
        Format tools for LLM consumption.
        
        Converts Tool instances to dictionaries compatible with Bedrock API.
        
        Returns:
            List of tool dictionaries formatted for Bedrock
        """
        return [tool.to_dict() for tool in self.tools]

    def run(self, user_input: str) -> str:
        """
        Process user input and generate a response using iterative tool execution.
        
        This method implements the Main Agent Processing Algorithm from the design:
        1. Initialize message history with system prompt and user input
        2. Iteratively call LLM and execute tool calls
        3. Return final response or iteration limit message
        
        The agent will make up to max_iterations calls to the LLM, executing
        any tool calls requested before making the next LLM call.
        
        Args:
            user_input: The user's question or request
            
        Returns:
            The agent's final response as a string
            
        Raises:
            ValueError: If user_input is empty
        """
        # Validate input
        if not user_input or not user_input.strip():
            raise ValueError("user_input must be a non-empty string")
        
        # Step 1: Initialize message history
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_input}
        ]
        
        # Step 2: Iterative tool execution loop
        for iteration in range(self.max_iterations):
            # Step 2a: Get LLM response
            llm_response = self.bedrock_client.invoke(
                messages=messages,
                tools=self._formatted_tools
            )
            
            # Step 2b: Check if tool call requested
            if "tool_calls" not in llm_response or not llm_response["tool_calls"]:
                # Final response ready
                return llm_response.get("content", "")
            
            # Step 2c: Add assistant message with tool calls to history
            messages.append({
                "role": "assistant",
                "content": llm_response.get("content", ""),
                "tool_calls": llm_response["tool_calls"]
            })
            
            # Step 2d: Execute tool calls and add results to history
            for tool_call in llm_response["tool_calls"]:
                tool_name = tool_call["name"]
                tool_parameters = tool_call["parameters"]
                tool_call_id = tool_call["id"]
                
                # Execute tool
                tool_result = self._execute_tool(tool_name, tool_parameters)
                
                # Add tool result to message history
                messages.append({
                    "role": "tool",
                    "content": self._format_tool_result(tool_result),
                    "tool_call_id": tool_call_id
                })
        
        # Max iterations reached
        return "Unable to complete request within iteration limit"
    
    def _execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Any:
        """
        Execute a tool by name with the provided parameters.
        
        Args:
            tool_name: Name of the tool to execute
            parameters: Dictionary of parameters to pass to the tool
            
        Returns:
            The result from tool execution (may be an error object)
        """
        return self.tool_registry.execute(tool_name, parameters)
    
    def _format_tool_result(self, result: Any) -> str:
        """
        Format a tool result as a string for inclusion in message history.
        
        Args:
            result: The result from tool execution
            
        Returns:
            String representation of the result
        """
        import json
        
        # If result is already a string, return it
        if isinstance(result, str):
            return result
        
        # Otherwise, convert to JSON string
        try:
            return json.dumps(result)
        except (TypeError, ValueError):
            # Fallback to string representation
            return str(result)
