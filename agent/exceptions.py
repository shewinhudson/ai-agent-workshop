"""
Custom exception classes for the AI Agent system.

This module defines all custom exceptions used throughout the agent system
for error handling scenarios defined in the design document.
"""


class AgentException(Exception):
    """Base exception class for all agent-related errors."""
    pass


class ToolNotFoundException(AgentException):
    """
    Raised when a requested tool is not found in the registry.
    
    Error Scenario 1 from design: Agent requests tool that doesn't exist.
    Recovery: Return error message to LLM, allow it to retry with correct tool name.
    """
    pass


class ParameterValidationException(AgentException):
    """
    Raised when a parameter fails validation.
    
    Error Scenario 2 from design: Tool called with invalid parameters.
    Recovery: Return parameter error to LLM with schema information, allow retry.
    """
    pass


class MissingParameterException(ParameterValidationException):
    """
    Raised when a required parameter is missing from a tool call.
    
    Error Scenario 2 from design: Tool called with missing required parameters.
    Recovery: Return parameter error to LLM with schema information, allow retry.
    """
    pass


class UnknownParameterException(ParameterValidationException):
    """
    Raised when an unknown parameter is provided to a tool.
    
    Error Scenario 2 from design: Tool called with unexpected parameters.
    Recovery: Return parameter error to LLM with schema information, allow retry.
    """
    pass


class ToolExecutionException(AgentException):
    """
    Raised when a tool function raises an exception during execution.
    
    Error Scenario 3 from design: Tool execution failure.
    Recovery: Return error details to LLM, allow it to handle or retry.
    """
    pass


class ModelNotFoundException(AgentException):
    """
    Raised when the Bedrock model ID is invalid or inaccessible.
    
    Error Scenario 6 from design: Invalid model ID.
    Recovery: Fail fast during agent initialization with clear error message.
    """
    pass


class BedrockAPIException(AgentException):
    """
    Raised when Bedrock API calls fail.
    
    Error Scenario 4 from design: API call fails due to network, auth, or service issues.
    Recovery: Retry up to 3 times with exponential backoff, then return user-friendly error.
    """
    pass


class MaxIterationsExceededException(AgentException):
    """
    Raised when the agent exceeds maximum iterations without final response.
    
    Error Scenario 5 from design: Agent exceeds MAX_ITERATIONS.
    Recovery: Log conversation history for debugging, inform user of limitation.
    """
    pass
