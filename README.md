# repo2txt

Convert an entire repository into a single text file for easy analysis, sharing, or processing with LLMs.

## Features

- 📁 **Tree Structure**: Generates a clear directory tree at the beginning of the output
- 🔍 **Smart Filtering**: Automatically ignores binary files, caches, and common non-code files
- ⚙️ **Customizable**: Use `.repo2txt_ignore` file to define custom ignore patterns
- 📊 **Progress Tracking**: Shows real-time progress and statistics during conversion
- 🎯 **Code-Focused**: Default configuration optimized for source code files

## Installation

### From source

```bash
git clone https://github.com/Idate96/repo2txt.git
cd repo2txt
pip install -e .
```

### System-wide installation

```bash
cd repo2txt
sudo pip install .
```

## Usage

### Command Line

```bash
# Convert current directory
repo2txt

# Convert specific repository
repo2txt --input /path/to/repo

# Specify output file
repo2txt --input /path/to/repo --output output.txt

# Use custom ignore file
repo2txt --input /path/to/repo --ignore-file custom.ignore
```

### Python Script

```bash
python repo2txt.py --input /path/to/repo --output output.txt
```

## Ignore Patterns

Create a `.repo2txt_ignore` file in your repository or working directory to customize which files to exclude:

```
# Example .repo2txt_ignore
*.pyc
__pycache__/
.git/
node_modules/
*.log
```

### Default Ignore Patterns

The tool comes with sensible defaults that exclude:
- Binary and compiled files (`.pyc`, `.so`, `.dll`, etc.)
- Cache directories (`__pycache__/`, `.cache/`, etc.)
- Version control (`.git/`, `.svn/`, etc.)
- IDE files (`.vscode/`, `.idea/`, etc.)
- Package managers (`node_modules/`, `venv/`, etc.)
- Media files (images, videos, audio)
- Archives (`.zip`, `.tar.gz`, etc.)

## Output Format

The generated text file contains:

1. **Repository Structure**: A tree view of all non-ignored files and directories
2. **File Contents**: Each file's content with clear separators showing the file path

```
REPOSITORY STRUCTURE:
my_project/
├── src/
│   ├── main.py
│   └── utils.py
└── README.md

================================================================================
FILE CONTENTS:
================================================================================

================================================================================
FILE: src/main.py
================================================================================
[file contents here]

================================================================================
FILE: src/utils.py
================================================================================
[file contents here]
```

## Use Cases

- 📝 **Code Review**: Share entire codebases for review
- 🤖 **LLM Analysis**: Prepare code for analysis by language models
- 📚 **Documentation**: Create searchable text versions of code
- 🔄 **Migration**: Easy code transfer between systems
- 🎓 **Learning**: Study complete project structures

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License