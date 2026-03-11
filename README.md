# AI Agent Workshop

An AI agent system demonstrating integration with Amazon Bedrock and custom tool capabilities. This workshop project showcases how to build an extensible agent with a configurable system prompt and custom tools.

## Features

- Main agent with configurable system prompt
- Tool registry for managing custom tools
- Integration with Amazon Bedrock (Claude 3)
- Three custom tools: calculator, web search, and file operations
- Property-based testing for correctness validation

## Project Structure

```
.
├── agent/              # Main agent implementation
├── tools/              # Custom tool implementations
├── tests/              # Unit, property, and integration tests
├── requirements.txt    # Python dependencies
├── .env.example        # Environment configuration template
└── README.md          # This file
```

## Prerequisites

- Python 3.9 or higher
- AWS account with Bedrock access enabled
- IAM permissions for `bedrock:InvokeModel`
- Access to Claude 3 or other supported models

## Setup Instructions

### 1. Clone and Navigate to Project

```bash
cd ai-agent-workshop
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure AWS Credentials

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and add your AWS credentials:

```
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
```

**Alternative**: Use AWS CLI configuration or IAM roles (recommended for production).

### 5. Verify AWS Access

Ensure your AWS account has:
- Bedrock service enabled in your region
- IAM policy with `bedrock:InvokeModel` permission
- Access to the specified model ID

## Usage

### Basic Agent Usage

```python
from agent import Agent
from agent.decorator import get_global_registry
from tools import calculator, web_search, file_reader

# Get all registered tools from the global registry
registry = get_global_registry()
tools = registry.list_tools()

# Initialize agent with tools
agent = Agent(
    system_prompt="You are a helpful AI assistant with access to tools.",
    tools=tools,
    model_id="anthropic.claude-3-sonnet-20240229-v1:0",
    region="us-east-1"
)

# Ask a question
response = agent.run("What is 15 * 23 + 47?")
print(response)
```

### Using Configuration Module

```python
from config import get_config, Config

# Validate configuration before creating agent
try:
    config = get_config()
    config.print_configuration()
    
    # Now create agent with validated config
    agent = Agent(
        system_prompt="You are a helpful AI assistant.",
        tools=tools,
        model_id=config.model_id,
        region=config.aws_region
    )
except ConfigurationError as e:
    print(f"Configuration error: {e}")
```

### Creating Custom Tools

```python
from agent import tool

@tool(
    name="my_custom_tool",
    description="Description of what the tool does",
    parameters={
        "param1": {
            "type": "string",
            "description": "Parameter description",
            "required": True
        },
        "param2": {
            "type": "number",
            "description": "Optional numeric parameter",
            "required": False,
            "default": 10
        }
    }
)
def my_custom_tool(param1: str, param2: int = 10) -> str:
    # Tool implementation
    return f"Result: {param1} with value {param2}"
```

### Error Handling

```python
from agent import Agent, ToolNotFoundException, ParameterValidationException

try:
    response = agent.run("Your question here")
    print(response)
except ToolNotFoundException as e:
    print(f"Tool not found: {e}")
except ParameterValidationException as e:
    print(f"Invalid parameters: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Running Tests

### Run All Tests

```bash
pytest
```

### Run with Coverage

```bash
pytest --cov=. --cov-report=html
```

### Run Property-Based Tests Only

```bash
pytest -k "property"
```

### Run Integration Tests

```bash
pytest tests/test_integration.py
```

## Workshop Demo

Run the demo script to see the agent in action:

```bash
python demo.py
```

This will demonstrate:
1. Calculator tool usage
2. Web search capabilities
3. File operation handling
4. Multi-tool scenarios

## Architecture

The system consists of:

- **Agent**: Orchestrates LLM interactions and tool execution
- **Tool Registry**: Manages tool registration and execution
- **Bedrock Client**: Interfaces with Amazon Bedrock API
- **Custom Tools**: Extensible tools for various capabilities
- **Configuration Module**: Validates AWS credentials and settings
- **Exception Handling**: Comprehensive error handling for all scenarios

### Exception Classes

The system provides specific exception classes for different error scenarios:

- `AgentException`: Base exception for all agent errors
- `ToolNotFoundException`: Tool not found in registry
- `ParameterValidationException`: Invalid tool parameters
- `MissingParameterException`: Required parameter missing
- `UnknownParameterException`: Unknown parameter provided
- `ToolExecutionException`: Tool execution failed
- `ModelNotFoundException`: Invalid Bedrock model ID
- `BedrockAPIException`: Bedrock API call failed
- `MaxIterationsExceededException`: Agent exceeded iteration limit
- `ConfigurationError`: Configuration validation failed

## Security Considerations

- Never commit `.env` file with real credentials
- Use IAM roles instead of access keys when possible
- Implement least-privilege IAM policies
- Validate and sanitize all tool inputs
- Monitor API usage and costs

## Troubleshooting

### Configuration Validation

Use the config module to diagnose issues:

```bash
python -c "from config import get_config; config = get_config(); config.print_configuration()"
```

### "Access Denied" Error

Ensure your IAM user/role has the required permissions. The config module will help identify missing permissions.

Required IAM policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "*"
    }
  ]
}
```

### "Model Not Found" Error

Verify:
1. Bedrock is enabled in your AWS region
2. The model ID is correct and available
3. Your account has access to the model

Use the config module to validate:

```python
from config import Config
config = Config()
config.validate_model_id()
config.validate_bedrock_access()
```

### Import Errors

Ensure all dependencies are installed:

```bash
pip install -r requirements.txt
```

### Tool Execution Errors

If a tool fails during execution:
1. Check tool parameter types match the schema
2. Verify required parameters are provided
3. Review tool implementation for bugs
4. Check error messages in agent response

The agent will catch tool errors and return them to the LLM for handling.

## Development

### Code Formatting

```bash
black .
```

### Type Checking

```bash
mypy agent/ tools/
```

### Linting

```bash
ruff check .
```

## License

This project is for educational purposes as part of the AI Agent Workshop.

## Contributing

This is a workshop project. Feel free to extend it with additional tools and capabilities!
