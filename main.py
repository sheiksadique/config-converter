#!/usr/bin/env python3
"""
JSON/YAML Converter Script

This script provides functionality to convert between JSON and YAML formats,
making it easier to edit multi-line strings (like LLM prompts) in YAML format
and then convert back to JSON for use in applications.

Features:
- Convert JSON to YAML with proper multi-line string formatting
- Convert YAML back to JSON
- Preserve data types and structure
- Command-line interface for easy usage
- Roundtrip validation to ensure data integrity
"""

import json
import yaml
import argparse
import sys
from pathlib import Path
from typing import Dict, Union


class JSONYAMLConverter:
    """A basic converter class for JSON and YAML formats."""

    def __init__(self):
        """Initialize the converter with basic YAML settings."""
        # Configure YAML loader
        self.yaml_loader = yaml.SafeLoader

        # Configure YAML dumper with custom representer
        self.yaml_dumper = yaml.SafeDumper
        self.yaml_dumper.add_representer(str, self._represent_str)

    def _represent_str(self, dumper, data):
        """Custom string representer that uses literal block scalars for multi-line strings."""
        # Convert escaped newlines to actual newlines
        processed_data = data.replace("\\n", "\n")

        # Clear any spaces before new line chars \n
        while " \n" in processed_data:
            processed_data = processed_data.replace(" \n", "\n")

        if "\n" in processed_data:
            res = dumper.represent_scalar(
                "tag:yaml.org,2002:str", processed_data, style="|"
            )
        else:
            res = dumper.represent_scalar("tag:yaml.org,2002:str", processed_data)

        return res

    def json_to_yaml(self, json_data: Union[Dict, str, Path]) -> str:
        """
        Convert JSON data to YAML format.

        Args:
            json_data: JSON data as dict, JSON string, or path to JSON file

        Returns:
            YAML string representation
        """
        # Load JSON data if it's a string or file path
        if isinstance(json_data, (str, Path)):
            json_data = self._load_json(json_data)

        # Convert to YAML with custom dumper
        yaml_str = yaml.dump(
            json_data,
            Dumper=self.yaml_dumper,
            default_flow_style=False,
            allow_unicode=True,
            width=5000,
            sort_keys=False,
        )

        return yaml_str

    def yaml_to_json(self, yaml_data: Union[Dict, str, Path]) -> str:
        """
        Convert YAML data to JSON format.

        Args:
            yaml_data: YAML data as dict, YAML string, or path to YAML file

        Returns:
            JSON string representation
        """
        # Load YAML data if it's a string or file path
        if isinstance(yaml_data, (str, Path)):
            yaml_data = self._load_yaml(yaml_data)

        # Convert to JSON with proper formatting
        json_str = json.dumps(yaml_data, indent=2, ensure_ascii=False, sort_keys=False)

        return json_str

    def _load_json(self, json_input: Union[str, Path]) -> Dict:
        """Load JSON data from string or file."""
        if isinstance(json_input, Path) or (
            isinstance(json_input, str) and Path(json_input).exists()
        ):
            with open(json_input, "r", encoding="utf-8") as f:
                return json.load(f)
        else:
            return json.loads(json_input)

    def _load_yaml(self, yaml_input: Union[str, Path]) -> Dict:
        """Load YAML data from string or file."""
        if isinstance(yaml_input, Path) or (
            isinstance(yaml_input, str) and Path(yaml_input).exists()
        ):
            with open(yaml_input, "r", encoding="utf-8") as f:
                return yaml.safe_load(f)
        else:
            return yaml.safe_load(yaml_input)

    def convert_file(
        self,
        input_file: Path,
        output_file: Path | None = None,
        to_format: str | None = None,
    ) -> Path:
        """
        Convert a file from JSON to YAML or vice versa.

        Args:
            input_file: Path to input file
            output_file: Path to output file (optional, auto-generated if not provided)
            to_format: Target format ('yaml' or 'json'), auto-detected if not provided

        Returns:
            Path to the output file
        """
        input_path = Path(input_file)

        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")

        # Auto-detect format if not specified
        if to_format is None:
            if input_path.suffix.lower() in [".json"]:
                to_format = "yaml"
            elif input_path.suffix.lower() in [".yaml", ".yml"]:
                to_format = "json"
            else:
                raise ValueError(f"Cannot auto-detect format for file: {input_path}")

        # Generate output filename if not provided
        if output_file is None:
            if to_format == "yaml":
                output_file = input_path.with_suffix(".yaml")
            else:
                output_file = input_path.with_suffix(".json")

        output_path = Path(output_file)

        # Perform conversion
        if to_format == "yaml":
            yaml_content = self.json_to_yaml(input_path)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(yaml_content)
        else:
            json_content = self.yaml_to_json(input_path)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(json_content)

        return output_path

    def validate_roundtrip(self, original_data: Union[Dict, str, Path]) -> bool:
        """
        Validate that a roundtrip conversion (JSON->YAML->JSON) preserves the original data.

        Args:
            original_data: Original JSON data

        Returns:
            True if roundtrip conversion preserves data, False otherwise
        """
        try:
            # Load original data
            if isinstance(original_data, (str, Path)):
                original = self._load_json(original_data)
            else:
                original = original_data

            # Convert to YAML and back to JSON
            yaml_str = self.json_to_yaml(original)
            yaml_data = yaml.safe_load(yaml_str)
            json_str = self.yaml_to_json(yaml_data)
            converted = json.loads(json_str)

            # Compare the data structures
            return self._deep_compare(original, converted)

        except Exception as e:
            print(f"Roundtrip validation failed: {e}")
            return False

    def _deep_compare(self, dict1: Dict, dict2: Dict) -> bool:
        """Deep compare two dictionaries."""
        if type(dict1) != type(dict2):
            return False

        if isinstance(dict1, dict):
            if set(dict1.keys()) != set(dict2.keys()):
                return False
            return all(self._deep_compare(dict1[k], dict2[k]) for k in dict1.keys())

        elif isinstance(dict1, list):
            if len(dict1) != len(dict2):
                return False
            return all(
                self._deep_compare(item1, item2) for item1, item2 in zip(dict1, dict2)
            )

        else:
            return dict1 == dict2


def main():
    """Command-line interface for the JSON/YAML converter."""
    parser = argparse.ArgumentParser(
        description="Convert between JSON and YAML formats with proper multi-line string handling",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert JSON to YAML
  config-converter input.json
  config-converter input.json -o output.yaml
  
  # Convert YAML to JSON
  config-converter input.yaml
  config-converter input.yaml -o output.json
  
  # Validate roundtrip conversion
  config-converter input.json --validate
  
  # Convert with explicit format specification
  config-converter input.json --to yaml
  config-converter input.yaml --to json
        """,
    )

    parser.add_argument("input_file", help="Input file to convert")
    parser.add_argument(
        "-o", "--output", help="Output file path (auto-generated if not provided)"
    )
    parser.add_argument(
        "--to",
        choices=["json", "yaml"],
        help="Target format (auto-detected if not provided)",
    )
    parser.add_argument(
        "--validate", action="store_true", help="Validate roundtrip conversion"
    )
    parser.add_argument("--pretty", action="store_true", help="Pretty print the output")

    args = parser.parse_args()

    try:
        converter = JSONYAMLConverter()
        input_path = Path(args.input_file)

        if not input_path.exists():
            print(f"Error: Input file not found: {input_path}")
            sys.exit(1)

        # Validate roundtrip if requested
        if args.validate:
            print("Validating roundtrip conversion...")
            if converter.validate_roundtrip(input_path):
                print("✅ Roundtrip validation passed - data integrity preserved")
            else:
                print("❌ Roundtrip validation failed - data may be corrupted")
                sys.exit(1)

        # Perform conversion
        output_path = converter.convert_file(input_path, args.output, args.to)

        print("✅ Conversion completed successfully!")
        print(f"Input:  {input_path}")
        print(f"Output: {output_path}")

        # Show file sizes
        input_size = input_path.stat().st_size
        output_size = output_path.stat().st_size
        print(f"Input size:  {input_size:,} bytes")
        print(f"Output size: {output_size:,} bytes")

        # Pretty print if requested
        if args.pretty:
            print("\n" + "=" * 50)
            print("OUTPUT PREVIEW:")
            print("=" * 50)
            with open(output_path, "r", encoding="utf-8") as f:
                content = f.read()
                # Show first 20 lines
                lines = content.split("\n")
                for i, line in enumerate(lines[:20]):
                    print(f"{i + 1:3d}: {line}")
                if len(lines) > 20:
                    print(f"... ({len(lines) - 20} more lines)")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
