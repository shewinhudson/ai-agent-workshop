"""
Unit tests for ParameterSpec model.
"""

import pytest
from pydantic import ValidationError
from agent.models import ParameterSpec


class TestParameterSpecValidation:
    """Tests for ParameterSpec validation rules."""
    
    def test_valid_string_parameter(self):
        """Test creating a valid string parameter."""
        param = ParameterSpec(
            type="string",
            description="A test string parameter",
            required=True
        )
        assert param.type == "string"
        assert param.description == "A test string parameter"
        assert param.required is True
        assert param.enum is None
        assert param.default is None
    
    def test_valid_number_parameter(self):
        """Test creating a valid number parameter."""
        param = ParameterSpec(
            type="number",
            description="A test number parameter",
            required=False,
            default=42
        )
        assert param.type == "number"
        assert param.default == 42
    
    def test_valid_boolean_parameter(self):
        """Test creating a valid boolean parameter."""
        param = ParameterSpec(
            type="boolean",
            description="A test boolean parameter",
            default=True
        )
        assert param.type == "boolean"
        assert param.default is True
    
    def test_valid_array_parameter(self):
        """Test creating a valid array parameter."""
        param = ParameterSpec(
            type="array",
            description="A test array parameter",
            default=[]
        )
        assert param.type == "array"
        assert param.default == []
    
    def test_valid_object_parameter(self):
        """Test creating a valid object parameter."""
        param = ParameterSpec(
            type="object",
            description="A test object parameter",
            default={}
        )
        assert param.type == "object"
        assert param.default == {}
    
    def test_invalid_type(self):
        """Test that invalid type raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="invalid_type",
                description="Test parameter"
            )
        assert "Invalid type 'invalid_type'" in str(exc_info.value)
    
    def test_empty_description(self):
        """Test that empty description raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="string",
                description=""
            )
        assert "Description must be a non-empty string" in str(exc_info.value)
    
    def test_whitespace_only_description(self):
        """Test that whitespace-only description raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="string",
                description="   "
            )
        assert "Description must be a non-empty string" in str(exc_info.value)


class TestParameterSpecEnum:
    """Tests for enum validation."""
    
    def test_valid_string_enum(self):
        """Test creating parameter with valid string enum."""
        param = ParameterSpec(
            type="string",
            description="Operation type",
            enum=["add", "subtract", "multiply", "divide"]
        )
        assert param.enum == ["add", "subtract", "multiply", "divide"]
    
    def test_valid_number_enum(self):
        """Test creating parameter with valid number enum."""
        param = ParameterSpec(
            type="number",
            description="Priority level",
            enum=[1, 2, 3, 4, 5]
        )
        assert param.enum == [1, 2, 3, 4, 5]
    
    def test_valid_boolean_enum(self):
        """Test creating parameter with valid boolean enum."""
        param = ParameterSpec(
            type="boolean",
            description="Yes or no",
            enum=[True, False]
        )
        assert param.enum == [True, False]
    
    def test_empty_enum(self):
        """Test that empty enum raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="string",
                description="Test parameter",
                enum=[]
            )
        assert "Enum must not be empty" in str(exc_info.value)
    
    def test_enum_type_mismatch_string(self):
        """Test that enum values must match parameter type (string)."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="string",
                description="Test parameter",
                enum=["valid", 123, "another"]
            )
        assert "does not match type 'string'" in str(exc_info.value)
    
    def test_enum_type_mismatch_number(self):
        """Test that enum values must match parameter type (number)."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="number",
                description="Test parameter",
                enum=[1, 2, "three"]
            )
        assert "does not match type 'number'" in str(exc_info.value)
    
    def test_enum_with_boolean_as_number(self):
        """Test that boolean values are not accepted as numbers."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="number",
                description="Test parameter",
                enum=[1, 2, True]
            )
        assert "does not match type 'number'" in str(exc_info.value)


class TestParameterSpecDefault:
    """Tests for default value validation."""
    
    def test_valid_string_default(self):
        """Test creating parameter with valid string default."""
        param = ParameterSpec(
            type="string",
            description="Test parameter",
            default="default_value"
        )
        assert param.default == "default_value"
    
    def test_valid_number_default(self):
        """Test creating parameter with valid number default."""
        param = ParameterSpec(
            type="number",
            description="Test parameter",
            default=42.5
        )
        assert param.default == 42.5
    
    def test_valid_boolean_default(self):
        """Test creating parameter with valid boolean default."""
        param = ParameterSpec(
            type="boolean",
            description="Test parameter",
            default=False
        )
        assert param.default is False
    
    def test_valid_array_default(self):
        """Test creating parameter with valid array default."""
        param = ParameterSpec(
            type="array",
            description="Test parameter",
            default=[1, 2, 3]
        )
        assert param.default == [1, 2, 3]
    
    def test_valid_object_default(self):
        """Test creating parameter with valid object default."""
        param = ParameterSpec(
            type="object",
            description="Test parameter",
            default={"key": "value"}
        )
        assert param.default == {"key": "value"}
    
    def test_default_type_mismatch_string(self):
        """Test that default value must match parameter type (string)."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="string",
                description="Test parameter",
                default=123
            )
        assert "does not match type 'string'" in str(exc_info.value)
    
    def test_default_type_mismatch_number(self):
        """Test that default value must match parameter type (number)."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="number",
                description="Test parameter",
                default="not a number"
            )
        assert "does not match type 'number'" in str(exc_info.value)
    
    def test_default_type_mismatch_boolean(self):
        """Test that default value must match parameter type (boolean)."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="boolean",
                description="Test parameter",
                default="true"
            )
        assert "does not match type 'boolean'" in str(exc_info.value)
    
    def test_default_not_in_enum(self):
        """Test that default value must be in enum if enum is specified."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="string",
                description="Test parameter",
                enum=["option1", "option2", "option3"],
                default="invalid_option"
            )
        assert "must be one of the enum values" in str(exc_info.value)
    
    def test_valid_default_in_enum(self):
        """Test that default value can be in enum."""
        param = ParameterSpec(
            type="string",
            description="Test parameter",
            enum=["option1", "option2", "option3"],
            default="option2"
        )
        assert param.default == "option2"
    
    def test_boolean_not_accepted_as_number(self):
        """Test that boolean is not accepted as number type."""
        with pytest.raises(ValidationError) as exc_info:
            ParameterSpec(
                type="number",
                description="Test parameter",
                default=True
            )
        assert "does not match type 'number'" in str(exc_info.value)


class TestParameterSpecEdgeCases:
    """Tests for edge cases and special scenarios."""
    
    def test_required_defaults_to_false(self):
        """Test that required defaults to False."""
        param = ParameterSpec(
            type="string",
            description="Test parameter"
        )
        assert param.required is False
    
    def test_integer_as_number(self):
        """Test that integers are valid for number type."""
        param = ParameterSpec(
            type="number",
            description="Test parameter",
            default=42
        )
        assert param.default == 42
    
    def test_float_as_number(self):
        """Test that floats are valid for number type."""
        param = ParameterSpec(
            type="number",
            description="Test parameter",
            default=3.14
        )
        assert param.default == 3.14
    
    def test_negative_number(self):
        """Test that negative numbers are valid."""
        param = ParameterSpec(
            type="number",
            description="Test parameter",
            default=-42
        )
        assert param.default == -42
    
    def test_zero_as_number(self):
        """Test that zero is valid for number type."""
        param = ParameterSpec(
            type="number",
            description="Test parameter",
            default=0
        )
        assert param.default == 0
    
    def test_empty_string_in_enum(self):
        """Test that empty string is valid in enum."""
        param = ParameterSpec(
            type="string",
            description="Test parameter",
            enum=["", "option1", "option2"]
        )
        assert "" in param.enum
    
    def test_none_enum_and_default(self):
        """Test that None is valid for both enum and default."""
        param = ParameterSpec(
            type="string",
            description="Test parameter",
            enum=None,
            default=None
        )
        assert param.enum is None
        assert param.default is None
