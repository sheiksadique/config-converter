# Config Converter

A Python utility for converting between JSON and YAML formats with intelligent multi-line string handling. This tool is particularly useful for editing LLM prompts and other multi-line strings that are more comfortable to work with in YAML format.

## Features

- **Smart Multi-line String Formatting**: Automatically converts multi-line strings to YAML literal block scalars (`|-` and `|`)
- **Jinja2 Template Support**: Properly handles Jinja2 templates with `{{` and `{%` syntax
- **Convert JSON to YAML**: With proper multi-line string formatting for easier editing
- **Convert YAML back to JSON**: Preserving all data structure and content
- **Global Executable**: Available system-wide via `json-yaml-converter` command
- **Command-line Interface**: Easy-to-use CLI with multiple options
- **Roundtrip Validation**: Ensures data integrity with `--validate` flag
- **Auto-detection**: Automatically detects input file format
- **Pretty Printing**: Preview output with `--pretty` flag

## Installation

This project uses UV for dependency management and includes a global executable.

### Installation Steps

1. **Navigate to the project directory:**
   ```bash
   cd config-converter
   ```

2. **Install dependencies:**
   ```bash
   uv sync
   ```

3. **Add to your shell configuration:**

   Add the path to the config-converter script (not the directory) to your shell configuration.
   
   **For Zsh (macOS/Linux):**
   ```bash
   echo 'export PATH="$PATH:/path/to/config-converter"' >> ~/.zshrc
   source ~/.zshrc
   ```
   
   **For Bash (Linux):**
   ```bash
   echo 'export PATH="$PATH:/path/to/config-converter"' >> ~/.bashrc
   source ~/.bashrc
   ```
   
   **Note:** Replace `/path/to/config-converter` with the actual path to your config-converter script.

4. **Verify installation:**
   ```bash
   config-converter --help
   ```

### Quick Start

Once installed, simply use:

```bash
config-converter [options] input_file
```

### Development Setup

If you want to run from source or modify the code:

```bash
# Clone or download this project
cd json-yaml-converter

# Install dependencies
uv sync

# Run the converter
uv run main.py [options] input_file
```

### Global Executable

The converter is available globally via the `config-converter` command, which uses its own isolated virtual environment. No global package installation required.

## Usage

### Basic Usage

```bash
# Convert JSON to YAML (auto-detects format)
config-converter input.json

# Convert YAML to JSON (auto-detects format)
config-converter input.yaml

# Specify output file
config-converter input.json -o output.yaml
config-converter input.yaml -o output.json
```

### Advanced Usage

```bash
# Validate roundtrip conversion (ensures data integrity)
config-converter input.json --validate

# Pretty print the output
config-converter input.json --pretty

# Explicitly specify target format
config-converter input.json --to yaml
config-converter input.yaml --to json
```

### Command Line Options

- `input_file`: Input file to convert (required)
- `-o, --output`: Output file path (auto-generated if not provided)
- `--to`: Target format ('json' or 'yaml', auto-detected if not provided)
- `--validate`: Validate roundtrip conversion
- `--pretty`: Pretty print the output

## Examples

### Converting a JSON file with multi-line prompts

```bash
# Convert JSON to YAML for easier editing
config-converter config.json

# This creates config.yaml with properly formatted multi-line strings using |- and | styles
```

### Validating data integrity

```bash
# Ensure the conversion preserves all data
config-converter config.json --validate
```

### Batch conversion

```bash
# Convert multiple files
for file in *.json; do
    config-converter "$file"
done
```

### Preview output

```bash
# See a preview of the converted file
config-converter config.json --pretty
```

## Multi-line String Formatting

The converter intelligently handles multi-line strings by:

- **Automatic Detection**: Identifies strings with newlines (`\n`) or long strings (>100 characters)
- **Literal Block Scalars**: Uses YAML `|-` style for most multi-line strings (strips trailing newlines)
- **Jinja2 Template Support**: Properly formats Jinja2 templates with `{{` and `{%` syntax
- **Clean Formatting**: Removes unnecessary spaces around newlines for cleaner output

### Example

**Input JSON:**
```json
{
  "prompt": "You are a helpful assistant.\n\nPlease help the user with their question.\n\nUse this format: {{format}}"
}
```

**Output YAML:**
```yaml
prompt: |-
  You are a helpful assistant.

  Please help the user with their question.

  Use this format: {{format}}
```

## Use Cases

This tool is particularly useful for:

- **LLM Prompt Editing**: Convert JSON configuration files containing long prompts to YAML for easier editing
- **Configuration Management**: Work with complex configuration files in a more readable format
- **Data Migration**: Convert between JSON and YAML formats while preserving data integrity
- **Development Workflows**: Edit structured data in YAML and convert back to JSON for production use
- **Template Management**: Handle Jinja2 templates and other templating languages more comfortably

## Data Integrity

The converter includes built-in validation to ensure that roundtrip conversions (JSON→YAML→JSON) preserve the original data structure and content. Use the `--validate` flag to verify data integrity.

## Requirements

- Python 3.8+
- PyYAML 6.0.0+
- UV (for dependency management)

## Project Structure

```
config-converter/
├── main.py                 # Main converter script
├── config-converter        # Global executable wrapper
├── pyproject.toml          # UV project configuration
├── README.md              # This file
└── .venv/                 # Virtual environment (created by UV)
```

## License

This utility is provided as-is for internal use.
