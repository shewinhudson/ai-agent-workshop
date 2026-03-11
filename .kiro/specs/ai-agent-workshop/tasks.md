# Implementation Plan: AI Agent Workshop

## Overview

This implementation plan breaks down the AI agent workshop system into discrete coding tasks. The system consists of a main agent that integrates with Amazon Bedrock, a tool registry for managing custom tools, and at least three custom tools demonstrating the agent's capabilities. The implementation follows a bottom-up approach: building core infrastructure first, then tools, then the main agent, and finally integration and testing.

## Tasks

- [ ] 1. Set up project structure and dependencies
  - Create project directory structure (agent/, tools/, tests/)
  - Create requirements.txt with core dependencies (boto3, pydantic, pytest, hypothesis)
  - Create .env.example for AWS configuration
  - Create README.md with setup instructions
  - _Design: Dependencies section_

- [ ] 2. Implement data models and type definitions
  - [ ] 2.1 Create ParameterSpec model
    - Implement ParameterSpec class with type, description, required, enum, default fields
    - Add validation for type values and enum/default consistency
    - _Design: Model 2 - ParameterSpec_
  
  - [ ] 2.2 Create Tool model
    - Implement Tool class with name, description, parameters, function fields
    - Add execute() method and to_dict() serialization
    - Add validation rules for name format and parameter schema
    - _Design: Model 1 - Tool_
  
  - [ ] 2.3 Create Message and ToolCall models
    - Implement Message class with role, content, tool_calls, tool_call_id fields
    - Implement ToolCall class with id, name, parameters fields
    - Add validation for role values and field combinations
    - _Design: Model 3 - Message, Model 4 - ToolCall_

- [ ] 3. Implement tool registry system
  - [ ] 3.1 Create ToolRegistry class
    - Implement register() method for tool registration
    - Implement get_tool() method for tool retrieval
    - Implement list_tools() method for tool discovery
    - Implement execute() method with parameter validation and error handling
    - _Design: Component 2 - Tool Registry, Algorithm: Tool Execution_
  
  - [ ]* 3.2 Write property test for tool registry
    - **Property 1: Tool Registration Uniqueness**
    - **Validates: Design Property 1**
    - Test that tools with same name are identical references
  
  - [ ] 3.3 Create tool decorator
    - Implement @tool decorator function
    - Extract function metadata and validate parameters
    - Register decorated function in global registry
    - Preserve original function behavior
    - _Design: Component 3 - Tool Decorator, Algorithm: Tool Registration_
  
  - [ ]* 3.4 Write unit tests for tool decorator
    - Test decorator with valid and invalid metadata
    - Test parameter schema validation
    - Test function behavior preservation

- [ ] 4. Implement Bedrock client integration
  - [ ] 4.1 Create BedrockClient class
    - Implement __init__() with model_id and region
    - Implement invoke() method for LLM inference
    - Implement _format_request() for Bedrock API format
    - Implement _parse_response() to extract content and tool calls
    - Add error handling and retry logic with exponential backoff
    - _Design: Component 4 - Bedrock Client, Function 5_
  
  - [ ]* 4.2 Write unit tests for BedrockClient
    - Mock boto3 client to test request formatting
    - Test response parsing for content and tool calls
    - Test error handling and retry logic
    - _Design: Testing Strategy - Bedrock Client Tests_

- [ ] 5. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 6. Implement three custom tools
  - [ ] 6.1 Implement calculator tool
    - Create calculator function with @tool decorator
    - Support add, subtract, multiply, divide operations
    - Handle division by zero error
    - Define parameters: operation (enum), a (number), b (number)
    - _Design: Example Usage - Tool definition with decorator_
  
  - [ ]* 6.2 Write property test for calculator tool
    - **Property 3: Tool Execution Determinism**
    - **Validates: Design Property 3**
    - Test that same inputs produce same outputs
  
  - [ ] 6.3 Implement web search tool
    - Create web_search function with @tool decorator
    - Use requests library to perform web searches
    - Define parameters: query (string), max_results (number)
    - Return structured results with titles and URLs
    - _Design: Architecture - Tool 2: Web Search_
  
  - [ ] 6.4 Implement file operations tool
    - Create file_reader function with @tool decorator
    - Implement safe file reading with path validation
    - Define parameters: file_path (string)
    - Add error handling for file not found
    - _Design: Architecture - Tool 3: File Operations_
  
  - [ ]* 6.5 Write unit tests for all three tools
    - Test calculator with various operations and edge cases
    - Test web_search with mocked HTTP responses
    - Test file_reader with temporary test files
    - _Design: Testing Strategy - Unit Testing Approach_

- [ ] 7. Implement main Agent class
  - [ ] 7.1 Create Agent initialization
    - Implement __init__() with system_prompt, tools, model_id, region parameters
    - Initialize BedrockClient and ToolRegistry
    - Format tools for LLM consumption
    - _Design: Component 1 - Main Agent, Function 1_
  
  - [ ] 7.2 Implement agent run method
    - Implement run() method with user_input parameter
    - Initialize message history with system prompt and user input
    - Implement iterative tool execution loop (max 10 iterations)
    - Handle LLM responses with content or tool calls
    - Execute tool calls and append results to message history
    - Return final response or iteration limit message
    - _Design: Algorithm: Main Agent Processing, Function 2_
  
  - [ ]* 7.3 Write property test for message history validity
    - **Property 2: Message History Validity**
    - **Validates: Design Property 2**
    - Test that tool messages follow assistant messages with tool_calls
  
  - [ ]* 7.4 Write property test for iteration termination
    - **Property 5: Tool Call Iteration Termination**
    - **Validates: Design Property 5**
    - Test that agent.run() terminates within MAX_ITERATIONS

- [ ] 8. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 9. Create integration tests and demo script
  - [ ] 9.1 Write end-to-end integration tests
    - Test agent with calculator question (Example 2 from design)
    - Test agent with web search question (Example 3 from design)
    - Test agent with file operation question (Example 4 from design)
    - Test multi-tool scenario (Example 5 from design)
    - _Design: Testing Strategy - Integration Testing Approach_
  
  - [ ] 9.2 Create workshop demo script
    - Create demo.py with agent initialization
    - Include three diverse question examples
    - Add output formatting for workshop presentation
    - Document expected behavior and tool usage
    - _Design: Example Usage - Examples 1-5_

- [ ] 10. Add error handling and edge cases
  - [ ] 10.1 Implement error handling for all error scenarios
    - Add ToolNotFoundException for missing tools
    - Add ParameterValidationException for invalid parameters
    - Add ModelNotFoundException for invalid model IDs
    - Format tool execution errors as error results
    - _Design: Error Handling - Scenarios 1-6_
  
  - [ ]* 10.2 Write property test for parameter validation
    - **Property 4: Parameter Validation Completeness**
    - **Validates: Design Property 4**
    - Test that missing required parameters raise exceptions

- [ ] 11. Final integration and documentation
  - [ ] 11.1 Wire all components together
    - Verify all imports and dependencies are correct
    - Test complete workflow from user input to response
    - Ensure AWS credentials and configuration work correctly
    - _Design: Architecture diagram and sequence diagrams_
  
  - [ ] 11.2 Add configuration and environment setup
    - Create config.py for environment variables
    - Add AWS credential validation
    - Add model ID validation
    - Document required IAM permissions
    - _Design: Security Considerations, AWS Requirements_
  
  - [ ] 11.3 Update documentation
    - Complete README.md with usage examples
    - Add docstrings to all public functions and classes
    - Document tool creation process
    - Add troubleshooting section
    - _Design: Example Usage section_

- [ ] 12. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Implementation uses Python with boto3 for AWS Bedrock integration
- All property tests validate correctness properties from the design document
- Integration tests demonstrate the three required question types for the workshop
- Error handling ensures robust operation with clear error messages
- The agent supports iterative tool execution with a maximum of 10 iterations
