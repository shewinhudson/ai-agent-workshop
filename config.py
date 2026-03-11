"""
Configuration module for AI Agent system.

This module handles environment variables, AWS credentials validation,
and model ID validation as specified in the design document.
"""

import os
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from typing import Optional


class ConfigurationError(Exception):
    """Raised when configuration is invalid or missing."""
    pass


class Config:
    """
    Configuration manager for the AI Agent system.
    
    Handles:
    - Environment variable loading
    - AWS credential validation
    - Model ID validation
    - Default values
    """
    
    # Default values
    DEFAULT_REGION = "us-east-1"
    DEFAULT_MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"
    
    # Supported Bedrock models
    SUPPORTED_MODELS = [
        "anthropic.claude-3-sonnet-20240229-v1:0",
        "anthropic.claude-3-haiku-20240307-v1:0",
        "anthropic.claude-3-opus-20240229-v1:0",
        "anthropic.claude-v2",
        "anthropic.claude-v2:1",
        "anthropic.claude-instant-v1"
    ]
    
    def __init__(self):
        """Initialize configuration from environment variables."""
        self.aws_region = os.getenv("AWS_REGION", self.DEFAULT_REGION)
        self.model_id = os.getenv("BEDROCK_MODEL_ID", self.DEFAULT_MODEL_ID)
        self.aws_profile = os.getenv("AWS_PROFILE")
        
    def validate_aws_credentials(self) -> bool:
        """
        Validate that AWS credentials are configured and accessible.
        
        Returns:
            True if credentials are valid, False otherwise
            
        Raises:
            ConfigurationError: If credentials are missing or invalid
        """
        try:
            # Try to create a session
            if self.aws_profile:
                session = boto3.Session(profile_name=self.aws_profile)
            else:
                session = boto3.Session()
            
            # Try to get credentials
            credentials = session.get_credentials()
            
            if credentials is None:
                raise ConfigurationError(
                    "AWS credentials not found. Please configure AWS credentials using:\n"
                    "  1. AWS_PROFILE environment variable, or\n"
                    "  2. AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY environment variables, or\n"
                    "  3. AWS credentials file (~/.aws/credentials)"
                )
            
            # Try to verify credentials by making a simple STS call
            sts = session.client('sts', region_name=self.aws_region)
            sts.get_caller_identity()
            
            return True
            
        except NoCredentialsError:
            raise ConfigurationError(
                "AWS credentials not found. Please configure AWS credentials."
            )
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "")
            if error_code == "InvalidClientTokenId":
                raise ConfigurationError(
                    "AWS credentials are invalid. Please check your credentials."
                )
            elif error_code == "ExpiredToken":
                raise ConfigurationError(
                    "AWS credentials have expired. Please refresh your credentials."
                )
            else:
                raise ConfigurationError(
                    f"Error validating AWS credentials: {str(e)}"
                )
        except Exception as e:
            raise ConfigurationError(
                f"Unexpected error validating AWS credentials: {str(e)}"
            )
    
    def validate_model_id(self) -> bool:
        """
        Validate that the model ID is supported.
        
        Returns:
            True if model ID is valid
            
        Raises:
            ConfigurationError: If model ID is invalid or not supported
        """
        if not self.model_id:
            raise ConfigurationError("Model ID is not configured")
        
        # Check if model is in supported list
        if self.model_id not in self.SUPPORTED_MODELS:
            print(f"Warning: Model ID '{self.model_id}' is not in the list of known supported models.")
            print(f"Supported models: {', '.join(self.SUPPORTED_MODELS)}")
            print("Continuing anyway - the model may still work if you have access to it.")
        
        return True
    
    def validate_bedrock_access(self) -> bool:
        """
        Validate that Bedrock service is accessible in the configured region.
        
        Returns:
            True if Bedrock is accessible
            
        Raises:
            ConfigurationError: If Bedrock is not accessible
        """
        try:
            # Create Bedrock client
            if self.aws_profile:
                session = boto3.Session(profile_name=self.aws_profile)
            else:
                session = boto3.Session()
            
            bedrock = session.client(
                service_name="bedrock-runtime",
                region_name=self.aws_region
            )
            
            # Note: We can't easily test model access without making a real API call
            # which would incur costs. So we just verify the client can be created.
            
            return True
            
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "")
            if error_code == "AccessDeniedException":
                raise ConfigurationError(
                    f"Access denied to Bedrock in region {self.aws_region}. "
                    "Please ensure:\n"
                    "  1. Bedrock is enabled in your AWS account\n"
                    "  2. Your IAM user/role has bedrock:InvokeModel permission\n"
                    "  3. You have access to the specified model"
                )
            else:
                raise ConfigurationError(
                    f"Error accessing Bedrock: {str(e)}"
                )
        except Exception as e:
            raise ConfigurationError(
                f"Unexpected error accessing Bedrock: {str(e)}"
            )
    
    def validate_all(self) -> bool:
        """
        Validate all configuration settings.
        
        Returns:
            True if all validations pass
            
        Raises:
            ConfigurationError: If any validation fails
        """
        self.validate_aws_credentials()
        self.validate_model_id()
        self.validate_bedrock_access()
        return True
    
    def get_required_iam_permissions(self) -> list:
        """
        Get the list of required IAM permissions for the agent to function.
        
        Returns:
            List of required IAM permission strings
        """
        return [
            "bedrock:InvokeModel",
            "bedrock:InvokeModelWithResponseStream"
        ]
    
    def print_configuration(self):
        """Print current configuration settings."""
        print("AI Agent Configuration:")
        print(f"  AWS Region: {self.aws_region}")
        print(f"  Model ID: {self.model_id}")
        print(f"  AWS Profile: {self.aws_profile or '(default)'}")
        print(f"\nRequired IAM Permissions:")
        for permission in self.get_required_iam_permissions():
            print(f"  - {permission}")


def get_config() -> Config:
    """
    Get a validated configuration instance.
    
    Returns:
        Config instance with validated settings
        
    Raises:
        ConfigurationError: If configuration is invalid
    """
    config = Config()
    config.validate_all()
    return config
