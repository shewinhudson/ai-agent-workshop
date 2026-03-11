"""
AI Agent module for orchestrating LLM interactions and tool execution.
"""

from agent.models import ParameterSpec, Tool, Message, ToolCall
from agent.registry import ToolRegistry
from agent.exceptions import (
    AgentException,
    ToolNotFoundException,
    MissingParameterException,
    UnknownParameterException,
    ParameterValidationException,
    ToolExecutionException,
    ModelNotFoundException,
    BedrockAPIException,
    MaxIterationsExceededException
)
from agent.decorator import tool, get_global_registry
from agent.bedrock_client import BedrockClient
from agent.agent import Agent

__all__ = [
    "Agent",
    "ParameterSpec",
    "Tool",
    "Message",
    "ToolCall",
    "ToolRegistry",
    "AgentException",
    "ToolNotFoundException",
    "MissingParameterException",
    "UnknownParameterException",
    "ParameterValidationException",
    "ToolExecutionException",
    "ModelNotFoundException",
    "BedrockAPIException",
    "MaxIterationsExceededException",
    "tool",
    "get_global_registry",
    "BedrockClient"
]
