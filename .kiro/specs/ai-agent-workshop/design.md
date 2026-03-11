# Design Document: AI Agent Workshop

## Overview

This design document describes an AI agent system built for a workshop demonstrating integration with Kiro, Amazon Bedrock, and Strands Agents. The system consists of a main agent with a configurable system prompt and at least three custom tools that extend the agent's capabilities. The agent will be capable of answering diverse questions by leveraging its integrated tools, providing a practical demonstration of AI agent architecture and tool-based extensibility.

The implementation follows a modular architecture where tools are defined separately using decorators and integrated into the main agent. The system will include evidence of functionality through test cases demonstrating the agent's ability to handle at least three different types of questions.

## Architecture

```mermaid
graph TD
    A[User Input] --> B[Main Agent]
    B --> C[System Prompt]
    B --> D[Tool Registry]
    D --> E[Tool 1: Calculator]
    D --> F[Tool 2: Web Search]
    D --> G[Tool 3: File Operations]
    D --> H[Additional Tools]
    E --> I[Tool Execution Engine]
    F --> I
    G --> I
    H --> I
    I --> J[Amazon Bedrock LLM]
    J --> K[Response Generator]
    K --> L[User Output]
    C --> J
```

## Sequence Diagrams

### Main Agent Workflow

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant ToolRegistry
    participant Tool
    participant Bedrock
    
    User->>Agent: Submit question
    Agent->>Bedrock: Send prompt + available tools
    Bedrock->>Agent: Request tool execution
    Agent->>ToolRegistry: Lookup tool
    ToolRegistry->>Tool: Execute with parameters
    Tool->>ToolRegistry: Return result
    ToolRegistry->>Agent: Tool result
    Agent->>Bedrock: Send tool result
    Bedrock->>Agent: Generate final response
    Agent->>User: Return answer
```

### Tool Registration Flow

```mermaid
sequenceDiagram
    participant Module
    participant Decorator
    participant Registry
    participant Agent
    
    Module->>Decorator: @tool decorator applied
    Decorator->>Registry: Register tool metadata
    Registry->>Registry: Store tool signature
    Agent->>Registry: Request available tools
    Registry->>Agent: Return tool list
    Agent->>Agent: Initialize with tools
```

## Components and Interfaces

### Component 1: Main Agent

**Purpose**: Orchestrates the interaction between user input, LLM, and tools

**Interface**:
```python
class Agent:
    def __init__(self, system_prompt: str, tools: List[Tool], model_id: str)
    def run(self, user_input: str) -> str
    def _format_tools_for_llm(self) -> List[Dict]
    def _execute_tool(self, tool_name: str, parameters: Dict) -> Any
    def _generate_response(self, messages: List[Dict]) -> str
```

**Responsibilities**:
- Initialize agent with system prompt and tools
- Format tools for LLM consumption
- Execute tool calls requested by LLM
- Generate final responses using Amazon Bedrock
- Manage conversation state and message history

### Component 2: Tool Registry

**Purpose**: Manages tool registration, discovery, and execution

**Interface**:
```python
class ToolRegistry:
    def register(self, func: Callable, metadata: ToolMetadata) -> None
    def get_tool(self, name: str) -> Optional[Tool]
    def list_tools(self) -> List[ToolMetadata]
    def execute(self, name: str, parameters: Dict) -> Any
```

**Responsibilities**:
- Register tools with metadata
- Provide tool discovery interface
- Validate tool parameters
- Execute tools with error handling

### Component 3: Tool Decorator

**Purpose**: Simplifies tool creation with declarative syntax

**Interface**:
```python
def tool(name: str, description: str, parameters: Dict[str, ParameterSpec]) -> Callable:
    """
    Decorator that registers a function as an agent tool
    
    Args:
        name: Tool identifier
        description: Human-readable tool description
        parameters: Parameter specifications with types and descriptions
    
    Returns:
        Decorated function registered in tool registry
    """
```

**Responsibilities**:
- Extract function metadata
- Validate parameter specifications
- Register tool in global registry
- Preserve original function behavior

### Component 4: Bedrock Client

**Purpose**: Interfaces with Amazon Bedrock for LLM inference

**Interface**:
```python
class BedrockClient:
    def __init__(self, model_id: str, region: str)
    def invoke(self, messages: List[Dict], tools: List[Dict]) -> Dict
    def _format_request(self, messages: List[Dict], tools: List[Dict]) -> Dict
    def _parse_response(self, response: Dict) -> Tuple[str, Optional[ToolCall]]
```

**Responsibilities**:
- Initialize Bedrock client with credentials
- Format requests according to Bedrock API
- Parse responses including tool calls
- Handle API errors and retries

## Data Models

### Model 1: Tool

```python
class Tool:
    name: str
    description: str
    parameters: Dict[str, ParameterSpec]
    function: Callable
    
    def execute(self, **kwargs) -> Any
    def to_dict(self) -> Dict
```

**Validation Rules**:
- name must be non-empty and alphanumeric with underscores
- description must be non-empty string
- parameters must be valid JSON schema
- function must be callable

### Model 2: ParameterSpec

```python
class ParameterSpec:
    type: str  # "string", "number", "boolean", "array", "object"
    description: str
    required: bool
    enum: Optional[List[Any]]
    default: Optional[Any]
```

**Validation Rules**:
- type must be valid JSON schema type
- description must be non-empty
- enum values must match specified type
- default value must match specified type

### Model 3: Message

```python
class Message:
    role: str  # "user", "assistant", "tool"
    content: str
    tool_calls: Optional[List[ToolCall]]
    tool_call_id: Optional[str]
```

**Validation Rules**:
- role must be one of: "user", "assistant", "tool"
- content must be string (can be empty for tool calls)
- tool_calls only valid for assistant role
- tool_call_id only valid for tool role

### Model 4: ToolCall

```python
class ToolCall:
    id: str
    name: str
    parameters: Dict[str, Any]
```

**Validation Rules**:
- id must be unique identifier
- name must match registered tool
- parameters must match tool's parameter schema

## Algorithmic Pseudocode

### Main Agent Processing Algorithm

```pascal
ALGORITHM processUserInput(userInput)
INPUT: userInput of type String
OUTPUT: response of type String

BEGIN
  ASSERT userInput IS NOT NULL AND userInput IS NOT EMPTY
  
  // Step 1: Initialize message history
  messages ← [
    {role: "system", content: systemPrompt},
    {role: "user", content: userInput}
  ]
  
  // Step 2: Iterative tool execution loop
  maxIterations ← 10
  iteration ← 0
  
  WHILE iteration < maxIterations DO
    ASSERT messages IS VALID AND messages IS NOT EMPTY
    
    // Step 2a: Get LLM response
    llmResponse ← bedrockClient.invoke(messages, formattedTools)
    
    // Step 2b: Check if tool call requested
    IF llmResponse.toolCalls IS EMPTY THEN
      // Final response ready
      ASSERT llmResponse.content IS NOT EMPTY
      RETURN llmResponse.content
    END IF
    
    // Step 2c: Execute tool calls
    FOR each toolCall IN llmResponse.toolCalls DO
      ASSERT toolCall.name IN registeredTools
      
      toolResult ← toolRegistry.execute(toolCall.name, toolCall.parameters)
      
      messages.append({
        role: "tool",
        content: JSON.stringify(toolResult),
        tool_call_id: toolCall.id
      })
    END FOR
    
    // Add assistant message with tool calls
    messages.append({
      role: "assistant",
      content: llmResponse.content,
      tool_calls: llmResponse.toolCalls
    })
    
    iteration ← iteration + 1
  END WHILE
  
  // Max iterations reached
  RETURN "Unable to complete request within iteration limit"
END
```

**Preconditions**:
- userInput is non-null and non-empty string
- systemPrompt is configured
- toolRegistry contains at least one tool
- bedrockClient is initialized and authenticated

**Postconditions**:
- Returns non-empty response string
- All tool calls have been executed successfully
- Message history is properly formatted
- No more than maxIterations loops executed

**Loop Invariants**:
- messages list maintains valid conversation structure
- All tool calls in messages have corresponding tool results
- iteration counter increases monotonically
- bedrockClient remains connected throughout execution

### Tool Registration Algorithm

```pascal
ALGORITHM registerTool(function, name, description, parameters)
INPUT: function of type Callable, name of type String, 
       description of type String, parameters of type Dict
OUTPUT: registeredTool of type Tool

BEGIN
  ASSERT function IS CALLABLE
  ASSERT name IS NOT EMPTY AND name MATCHES "^[a-zA-Z0-9_]+$"
  ASSERT description IS NOT EMPTY
  ASSERT parameters IS VALID_JSON_SCHEMA
  
  // Step 1: Create tool metadata
  toolMetadata ← {
    name: name,
    description: description,
    parameters: parameters
  }
  
  // Step 2: Validate parameter specifications
  FOR each paramName, paramSpec IN parameters DO
    ASSERT paramSpec.type IN ["string", "number", "boolean", "array", "object"]
    ASSERT paramSpec.description IS NOT EMPTY
    
    IF paramSpec.enum IS NOT NULL THEN
      ASSERT paramSpec.enum IS NOT EMPTY
    END IF
  END FOR
  
  // Step 3: Create tool wrapper
  toolWrapper ← CREATE Tool(
    name: name,
    description: description,
    parameters: parameters,
    function: function
  )
  
  // Step 4: Register in global registry
  globalRegistry.register(name, toolWrapper)
  
  ASSERT globalRegistry.contains(name)
  
  RETURN toolWrapper
END
```

**Preconditions**:
- function is a valid callable
- name is non-empty alphanumeric string with underscores
- description is non-empty string
- parameters conform to JSON schema specification
- globalRegistry is initialized

**Postconditions**:
- Tool is registered in globalRegistry
- Tool can be retrieved by name
- Tool metadata is properly formatted for LLM
- Original function behavior is preserved

**Loop Invariants**:
- All validated parameters conform to JSON schema
- Parameter specifications remain consistent throughout validation

### Tool Execution Algorithm

```pascal
ALGORITHM executeTool(toolName, parameters)
INPUT: toolName of type String, parameters of type Dict
OUTPUT: result of type Any

BEGIN
  ASSERT toolName IS NOT EMPTY
  ASSERT parameters IS NOT NULL
  
  // Step 1: Retrieve tool from registry
  tool ← toolRegistry.get(toolName)
  
  IF tool IS NULL THEN
    RAISE ToolNotFoundException(toolName)
  END IF
  
  // Step 2: Validate parameters against schema
  FOR each requiredParam IN tool.parameters WHERE requiredParam.required = true DO
    IF requiredParam.name NOT IN parameters THEN
      RAISE MissingParameterException(requiredParam.name)
    END IF
  END FOR
  
  // Step 3: Type check and coerce parameters
  validatedParams ← {}
  FOR each paramName, paramValue IN parameters DO
    paramSpec ← tool.parameters[paramName]
    
    IF paramSpec IS NULL THEN
      RAISE UnknownParameterException(paramName)
    END IF
    
    coercedValue ← coerceType(paramValue, paramSpec.type)
    validatedParams[paramName] ← coercedValue
  END FOR
  
  // Step 4: Execute tool function with error handling
  TRY
    result ← tool.function(**validatedParams)
    ASSERT result IS NOT NULL
    RETURN result
  CATCH exception AS e
    RETURN {
      error: true,
      message: e.message,
      type: e.type
    }
  END TRY
END
```

**Preconditions**:
- toolName is non-empty string
- parameters is valid dictionary
- toolRegistry is initialized and contains tools
- Tool function is callable

**Postconditions**:
- Returns result from tool execution or error object
- All required parameters are provided
- All parameters match expected types
- Exceptions are caught and formatted as error objects

**Loop Invariants**:
- All validated parameters conform to tool schema
- Parameter validation state remains consistent
- No side effects on original parameters dictionary

## Key Functions with Formal Specifications

### Function 1: Agent.__init__()

```python
def __init__(self, system_prompt: str, tools: List[Tool], model_id: str, region: str = "us-east-1") -> None
```

**Preconditions:**
- system_prompt is non-empty string
- tools is list containing at least one Tool object
- model_id is valid Bedrock model identifier
- region is valid AWS region string

**Postconditions:**
- Agent instance is fully initialized
- bedrockClient is connected and authenticated
- toolRegistry contains all provided tools
- systemPrompt is stored and accessible
- Agent is ready to process user input

**Loop Invariants:** N/A

### Function 2: Agent.run()

```python
def run(self, user_input: str) -> str
```

**Preconditions:**
- user_input is non-empty string
- Agent is initialized with valid configuration
- bedrockClient is connected
- At least one tool is registered

**Postconditions:**
- Returns non-empty response string
- All tool calls have been executed
- Message history is updated
- No exceptions propagated to caller

**Loop Invariants:**
- Message list maintains valid conversation structure
- Tool execution count does not exceed maximum iterations
- Bedrock client remains connected

### Function 3: tool() decorator

```python
def tool(name: str, description: str, parameters: Dict[str, Dict]) -> Callable
```

**Preconditions:**
- name is non-empty alphanumeric string with underscores
- description is non-empty string
- parameters is valid JSON schema dictionary
- Decorated function is callable

**Postconditions:**
- Function is registered in global tool registry
- Function behavior is unchanged
- Tool metadata is properly formatted
- Tool can be discovered and executed by agent

**Loop Invariants:** N/A

### Function 4: ToolRegistry.execute()

```python
def execute(self, name: str, parameters: Dict[str, Any]) -> Any
```

**Preconditions:**
- name matches registered tool
- parameters dictionary is not null
- All required parameters are provided
- Parameter types match tool schema

**Postconditions:**
- Returns result from tool execution or error object
- No unhandled exceptions
- Tool state is not corrupted
- Original parameters are not modified

**Loop Invariants:**
- Parameter validation state remains consistent
- All validated parameters conform to schema

### Function 5: BedrockClient.invoke()

```python
def invoke(self, messages: List[Dict], tools: List[Dict]) -> Dict
```

**Preconditions:**
- messages is non-empty list of valid message dictionaries
- tools is list of properly formatted tool definitions
- Client is authenticated with valid credentials
- Model ID is valid and accessible

**Postconditions:**
- Returns valid response dictionary
- Response contains either content or tool_calls
- API errors are caught and handled
- Connection state is maintained

**Loop Invariants:** N/A

## Example Usage

```python
# Example 1: Initialize agent with custom tools
from agent import Agent
from tools import calculator, web_search, file_reader

agent = Agent(
    system_prompt="You are a helpful AI assistant with access to tools.",
    tools=[calculator, web_search, file_reader],
    model_id="anthropic.claude-3-sonnet-20240229-v1:0"
)

# Example 2: Simple calculation question
response = agent.run("What is 15 * 23 + 47?")
# Agent uses calculator tool and returns: "The result is 392."

# Example 3: Web search question
response = agent.run("What is the current weather in Seattle?")
# Agent uses web_search tool and returns weather information

# Example 4: File operation question
response = agent.run("Read the contents of data.txt and summarize it")
# Agent uses file_reader tool and provides summary

# Example 5: Multi-tool question
response = agent.run("Search for Python tutorials and save the top 3 URLs to a file")
# Agent uses web_search tool, then file_writer tool

# Example 6: Tool definition with decorator
@tool(
    name="calculator",
    description="Performs basic arithmetic operations",
    parameters={
        "operation": {
            "type": "string",
            "description": "The operation to perform",
            "enum": ["add", "subtract", "multiply", "divide"],
            "required": True
        },
        "a": {
            "type": "number",
            "description": "First operand",
            "required": True
        },
        "b": {
            "type": "number",
            "description": "Second operand",
            "required": True
        }
    }
)
def calculator(operation: str, a: float, b: float) -> float:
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
```

## Correctness Properties

### Property 1: Tool Registration Uniqueness
```python
# For all tools t1, t2 in registry:
# t1.name == t2.name implies t1 is t2
assert all(
    registry.get_tool(t1.name) is registry.get_tool(t2.name)
    for t1 in registry.list_tools()
    for t2 in registry.list_tools()
    if t1.name == t2.name
)
```

### Property 2: Message History Validity
```python
# For all messages in conversation history:
# Messages alternate between user/assistant/tool roles properly
def is_valid_conversation(messages):
    for i, msg in enumerate(messages):
        if msg.role == "tool":
            # Tool message must follow assistant message with tool_calls
            assert i > 0
            assert messages[i-1].role == "assistant"
            assert messages[i-1].tool_calls is not None
    return True
```

### Property 3: Tool Execution Determinism
```python
# For all tools t and parameters p:
# t.execute(p) == t.execute(p) when called with same parameters
# (assuming no external state changes)
def test_tool_determinism(tool, params):
    result1 = tool.execute(**params)
    result2 = tool.execute(**params)
    assert result1 == result2
```

### Property 4: Parameter Validation Completeness
```python
# For all tools t and parameter sets p:
# If p is missing required parameter, execution raises exception
def test_required_parameters(tool, params):
    for required_param in tool.get_required_parameters():
        incomplete_params = {k: v for k, v in params.items() if k != required_param}
        with pytest.raises(MissingParameterException):
            tool.execute(**incomplete_params)
```

### Property 5: Tool Call Iteration Termination
```python
# For all user inputs u:
# Agent.run(u) terminates within MAX_ITERATIONS
def test_termination(agent, user_input):
    start_time = time.time()
    result = agent.run(user_input)
    elapsed = time.time() - start_time
    # Assuming reasonable time per iteration
    assert elapsed < MAX_ITERATIONS * 30  # 30 seconds per iteration max
    assert result is not None
```

## Error Handling

### Error Scenario 1: Tool Not Found

**Condition**: Agent requests tool that doesn't exist in registry
**Response**: Raise ToolNotFoundException with tool name
**Recovery**: Return error message to LLM, allow it to retry with correct tool name

### Error Scenario 2: Invalid Tool Parameters

**Condition**: Tool called with missing or invalid parameters
**Response**: Raise ParameterValidationException with details
**Recovery**: Return parameter error to LLM with schema information, allow retry

### Error Scenario 3: Tool Execution Failure

**Condition**: Tool function raises exception during execution
**Response**: Catch exception, format as error result
**Recovery**: Return error details to LLM, allow it to handle or retry

### Error Scenario 4: Bedrock API Error

**Condition**: API call fails due to network, auth, or service issues
**Response**: Catch boto3 exceptions, implement exponential backoff retry
**Recovery**: Retry up to 3 times, then return user-friendly error message

### Error Scenario 5: Maximum Iterations Exceeded

**Condition**: Agent exceeds MAX_ITERATIONS without final response
**Response**: Break loop, return iteration limit message
**Recovery**: Log conversation history for debugging, inform user of limitation

### Error Scenario 6: Invalid Model ID

**Condition**: Bedrock model ID is invalid or inaccessible
**Response**: Raise ModelNotFoundException during initialization
**Recovery**: Fail fast during agent initialization with clear error message

## Testing Strategy

### Unit Testing Approach

Test each component in isolation with mocked dependencies:

1. **Tool Registry Tests**
   - Test tool registration with valid/invalid metadata
   - Test tool retrieval by name
   - Test tool execution with valid/invalid parameters
   - Test duplicate tool name handling

2. **Tool Decorator Tests**
   - Test decorator application to functions
   - Test metadata extraction
   - Test parameter schema validation
   - Test function behavior preservation

3. **Agent Tests**
   - Test initialization with valid/invalid configuration
   - Test message formatting
   - Test tool call parsing
   - Test conversation history management
   - Mock Bedrock client to test agent logic independently

4. **Bedrock Client Tests**
   - Test request formatting
   - Test response parsing
   - Test error handling and retries
   - Use moto or localstack for AWS mocking

**Coverage Goals**: Minimum 85% code coverage, 100% for critical paths

### Property-Based Testing Approach

Use property-based testing to verify invariants across wide input ranges:

**Property Test Library**: hypothesis (Python)

1. **Tool Parameter Validation Properties**
   - Generate random parameter combinations
   - Verify required parameters are always enforced
   - Verify type coercion works for all valid types
   - Verify invalid types are rejected

2. **Message History Properties**
   - Generate random message sequences
   - Verify conversation structure invariants hold
   - Verify tool call/result pairing is maintained

3. **Tool Execution Properties**
   - Generate random tool inputs within schema
   - Verify deterministic tools produce same output
   - Verify error handling is consistent

4. **Agent Iteration Properties**
   - Generate various tool call sequences
   - Verify termination within iteration limit
   - Verify no infinite loops occur

### Integration Testing Approach

Test complete workflows with real or simulated external services:

1. **End-to-End Agent Tests**
   - Test agent with real Bedrock API (in staging environment)
   - Verify complete question-answer workflows
   - Test multi-tool scenarios
   - Verify error recovery paths

2. **Tool Integration Tests**
   - Test tools with real external services (when applicable)
   - Verify tool outputs match expected formats
   - Test error scenarios with external services

3. **Workshop Demo Tests**
   - Test all three required demo questions
   - Verify evidence of functionality
   - Ensure reproducible results

## Performance Considerations

1. **Latency Optimization**
   - Cache tool metadata formatting to avoid repeated serialization
   - Use connection pooling for Bedrock client
   - Implement parallel tool execution when tools are independent

2. **Token Usage Optimization**
   - Minimize system prompt length while maintaining clarity
   - Truncate long tool results before sending to LLM
   - Implement conversation history pruning for long sessions

3. **Rate Limiting**
   - Implement exponential backoff for Bedrock API calls
   - Add request throttling to avoid quota exhaustion
   - Monitor and log API usage metrics

4. **Memory Management**
   - Limit conversation history size
   - Clear tool execution results after processing
   - Avoid storing large objects in memory

## Security Considerations

1. **Input Validation**
   - Sanitize all user inputs before processing
   - Validate tool parameters against strict schemas
   - Prevent injection attacks in tool execution

2. **Credential Management**
   - Use AWS IAM roles instead of hardcoded credentials
   - Store sensitive configuration in environment variables
   - Never log credentials or API keys

3. **Tool Sandboxing**
   - Limit file system access for file operation tools
   - Implement timeouts for tool execution
   - Validate and sanitize tool outputs before returning to LLM

4. **API Security**
   - Use least-privilege IAM policies for Bedrock access
   - Implement request signing for API calls
   - Monitor for unusual usage patterns

5. **Data Privacy**
   - Don't log sensitive user inputs
   - Implement data retention policies
   - Ensure compliance with privacy regulations

## Dependencies

### Core Dependencies
- **boto3** (>=1.28.0): AWS SDK for Bedrock API access
- **botocore** (>=1.31.0): Low-level AWS service access
- **pydantic** (>=2.0.0): Data validation and settings management
- **typing-extensions** (>=4.7.0): Enhanced type hints for Python <3.11

### Development Dependencies
- **pytest** (>=7.4.0): Testing framework
- **pytest-cov** (>=4.1.0): Coverage reporting
- **hypothesis** (>=6.82.0): Property-based testing
- **moto** (>=4.1.0): AWS service mocking
- **black** (>=23.7.0): Code formatting
- **mypy** (>=1.4.0): Static type checking
- **ruff** (>=0.0.280): Fast Python linter

### Optional Dependencies
- **requests** (>=2.31.0): For web search tool implementation
- **beautifulsoup4** (>=4.12.0): For web scraping in tools
- **python-dotenv** (>=1.0.0): Environment variable management

### AWS Requirements
- AWS account with Bedrock access enabled
- IAM permissions for bedrock:InvokeModel
- Access to Claude 3 or other supported models
