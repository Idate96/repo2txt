#!/usr/bin/env python3
"""
repo2txt - Convert a repository into a single text file

Usage:
    python repo2txt.py [repo_path] [-o output.txt]
    
Default output: repo_contents.txt
"""

import os
import sys
import argparse
import fnmatch
from pathlib import Path
from typing import List, Set, Tuple
import mimetypes

class Repo2Txt:
    def __init__(self, repo_path: str, output_file: str = "repo_contents.txt", ignore_file: str = ".repo2txt_ignore"):
        self.repo_path = Path(repo_path).resolve()
        self.output_file = output_file
        self.ignore_file = ignore_file
        self.ignore_patterns = self._load_ignore_patterns()
        self.stats = {
            'files_processed': 0,
            'files_skipped': 0,
            'total_size': 0,
            'errors': 0
        }
        
    def _load_ignore_patterns(self) -> Set[str]:
        """Load ignore patterns from .repo2txt_ignore file"""
        patterns = set()
        
        # Check for ignore file in repo directory
        repo_ignore = self.repo_path / self.ignore_file
        if repo_ignore.exists():
            patterns.update(self._read_ignore_file(repo_ignore))
        
        # Check for ignore file in current directory
        local_ignore = Path(self.ignore_file)
        if local_ignore.exists() and local_ignore != repo_ignore:
            patterns.update(self._read_ignore_file(local_ignore))
            
        # Add default patterns if no ignore file found
        if not patterns:
            patterns = self._get_default_patterns()
            
        return patterns
    
    def _read_ignore_file(self, file_path: Path) -> Set[str]:
        """Read patterns from an ignore file"""
        patterns = set()
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    # Skip empty lines and comments
                    if line and not line.startswith('#'):
                        patterns.add(line)
        except Exception as e:
            print(f"Warning: Could not read ignore file {file_path}: {e}")
        return patterns
    
    def _get_default_patterns(self) -> Set[str]:
        """Return default ignore patterns for non-code files"""
        return {
            # Binary and compiled files
            '*.pyc', '*.pyo', '*.so', '*.dll', '*.exe', '*.o', '*.a', '*.lib', '*.dylib',
            '*.class', '*.jar', '*.war', '*.ear',
            
            # Cache and temporary
            '__pycache__/', '*.cache', '.pytest_cache/', '.coverage', '*.log', '*.tmp',
            '.mypy_cache/', '.ruff_cache/', '.tox/',
            
            # Version control
            '.git/', '.svn/', '.hg/', '.bzr/',
            
            # IDE and editor files
            '.vscode/', '.idea/', '*.swp', '*.swo', '*~', '.DS_Store', 'Thumbs.db',
            '*.sublime-*', '.project', '.classpath', '.settings/',
            
            # Package managers
            'node_modules/', 'venv/', 'env/', '.env', '*.egg-info/', 'dist/', 'build/',
            'vendor/', 'bower_components/', '.bundle/', 'target/',
            
            # Media files
            '*.jpg', '*.jpeg', '*.png', '*.gif', '*.svg', '*.ico', '*.bmp', '*.tiff',
            '*.mp4', '*.mp3', '*.wav', '*.avi', '*.mov', '*.mkv', '*.flac',
            
            # Data files (can be commented out if needed)
            '*.db', '*.sqlite', '*.sqlite3',
            
            # Archives
            '*.zip', '*.tar', '*.gz', '*.rar', '*.7z', '*.bz2', '*.xz',
            
            # Documents (uncomment if you want code documentation)
            # '*.pdf', '*.doc', '*.docx', '*.xls', '*.xlsx', '*.ppt', '*.pptx',
            
            # Other
            '*.min.js', '*.min.css', 'package-lock.json', 'yarn.lock', 'Gemfile.lock',
        }
    
    def _should_ignore(self, file_path: Path) -> bool:
        """Check if a file should be ignored based on patterns"""
        # Get relative path from repo root
        try:
            rel_path = file_path.relative_to(self.repo_path)
        except ValueError:
            rel_path = file_path
            
        rel_str = str(rel_path).replace(os.sep, '/')
        
        for pattern in self.ignore_patterns:
            # Handle directory patterns
            if pattern.endswith('/'):
                # Check if any parent directory matches
                for parent in rel_path.parents:
                    parent_str = str(parent).replace(os.sep, '/') + '/'
                    if fnmatch.fnmatch(parent_str, pattern):
                        return True
                # Check current directory
                if rel_path.is_dir() and fnmatch.fnmatch(rel_str + '/', pattern):
                    return True
            else:
                # File pattern matching
                if fnmatch.fnmatch(rel_str, pattern):
                    return True
                if fnmatch.fnmatch(file_path.name, pattern):
                    return True
                    
        return False
    
    def _is_binary(self, file_path: Path) -> bool:
        """Check if a file is binary"""
        # First check by extension
        mime_type, _ = mimetypes.guess_type(str(file_path))
        if mime_type:
            if mime_type.startswith('text/') or mime_type in ['application/json', 'application/xml']:
                return False
            elif not mime_type.startswith('application/'):
                return True
                
        # Check by reading first bytes
        try:
            with open(file_path, 'rb') as f:
                chunk = f.read(512)
                if b'\0' in chunk:
                    return True
                # High ratio of non-printable characters
                text_chars = bytes(range(32, 127)) + b'\n\r\t\b'
                non_text = sum(1 for byte in chunk if byte not in text_chars)
                if non_text / len(chunk) > 0.3:
                    return True
        except:
            return True
            
        return False
    
    def _generate_tree(self, start_path: Path, prefix: str = "", is_last: bool = True) -> List[str]:
        """Generate tree structure of directory"""
        tree_lines = []
        
        # Current item
        if start_path == self.repo_path:
            tree_lines.append(f"{start_path.name}/")
        else:
            connector = "└── " if is_last else "├── "
            tree_lines.append(f"{prefix}{connector}{start_path.name}{'/' if start_path.is_dir() else ''}")
        
        # If it's a directory, process children
        if start_path.is_dir() and not self._should_ignore(start_path):
            try:
                # Get and sort children
                children = sorted(start_path.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))
                
                # Filter out ignored items
                children = [c for c in children if not self._should_ignore(c)]
                
                for i, child in enumerate(children):
                    is_last_child = (i == len(children) - 1)
                    
                    if start_path == self.repo_path:
                        child_prefix = ""
                    else:
                        extension = "    " if is_last else "│   "
                        child_prefix = prefix + extension
                    
                    child_tree = self._generate_tree(child, child_prefix, is_last_child)
                    tree_lines.extend(child_tree)
            except PermissionError:
                pass
                
        return tree_lines
    
    def _process_file(self, file_path: Path) -> Tuple[bool, str]:
        """Process a single file and return its content"""
        if self._should_ignore(file_path):
            self.stats['files_skipped'] += 1
            return False, ""
            
        if self._is_binary(file_path):
            self.stats['files_skipped'] += 1
            return False, ""
            
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'ascii']
            content = None
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except UnicodeDecodeError:
                    continue
                    
            if content is None:
                self.stats['errors'] += 1
                return False, ""
                
            self.stats['files_processed'] += 1
            self.stats['total_size'] += len(content)
            
            # Format the content with clear separators
            rel_path = file_path.relative_to(self.repo_path)
            separator = "=" * 80
            formatted = f"\n{separator}\nFILE: {rel_path}\n{separator}\n{content}\n"
            
            return True, formatted
            
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            self.stats['errors'] += 1
            return False, ""
    
    def convert(self):
        """Main conversion function"""
        if not self.repo_path.exists():
            print(f"Error: Repository path '{self.repo_path}' does not exist")
            return False
            
        if not self.repo_path.is_dir():
            print(f"Error: '{self.repo_path}' is not a directory")
            return False
            
        print(f"Converting repository: {self.repo_path}")
        print(f"Output file: {self.output_file}")
        print(f"Ignore patterns loaded: {len(self.ignore_patterns)}")
        print("-" * 50)
        
        # Generate tree structure
        print("Generating directory tree...")
        tree_lines = self._generate_tree(self.repo_path)
        tree_content = "REPOSITORY STRUCTURE:\n" + "\n".join(tree_lines) + "\n"
        
        # Process files
        print("Processing files...")
        all_files = []
        for root, dirs, files in os.walk(self.repo_path):
            root_path = Path(root)
            
            # Filter out ignored directories
            dirs[:] = [d for d in dirs if not self._should_ignore(root_path / d)]
            
            for file in files:
                file_path = root_path / file
                all_files.append(file_path)
        
        # Write output
        with open(self.output_file, 'w', encoding='utf-8') as out:
            # Write tree structure
            out.write(tree_content)
            out.write("\n" + "=" * 80 + "\n")
            out.write("FILE CONTENTS:\n")
            out.write("=" * 80 + "\n")
            
            # Process and write each file
            for i, file_path in enumerate(all_files, 1):
                # Show progress
                if i % 10 == 0:
                    print(f"Processing file {i}/{len(all_files)}...")
                    
                success, content = self._process_file(file_path)
                if success:
                    out.write(content)
        
        # Print statistics
        print("\n" + "=" * 50)
        print("CONVERSION COMPLETE")
        print("=" * 50)
        print(f"Files processed: {self.stats['files_processed']}")
        print(f"Files skipped: {self.stats['files_skipped']}")
        print(f"Errors: {self.stats['errors']}")
        print(f"Total size: {self.stats['total_size']:,} bytes")
        print(f"Output saved to: {self.output_file}")
        
        return True

def main():
    parser = argparse.ArgumentParser(
        description='Convert a repository into a single text file',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  repo2txt                                      # Convert current directory
  repo2txt --input /path/to/repo                # Convert specific repository
  repo2txt --input . --output output.txt        # Specify input and output
  repo2txt /path/to/repo                        # Legacy: positional argument
        """
    )
    
    parser.add_argument(
        'repo_path',
        nargs='?',
        default=None,
        help='Path to the repository (legacy positional argument)'
    )
    
    parser.add_argument(
        '--input',
        dest='input_path',
        default=None,
        help='Path to the repository to convert'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='repo_contents.txt',
        help='Output file path (default: repo_contents.txt)'
    )
    
    parser.add_argument(
        '-i', '--ignore-file',
        default='.repo2txt_ignore',
        help='Ignore file name (default: .repo2txt_ignore)'
    )
    
    args = parser.parse_args()
    
    # Determine the repository path
    repo_path = args.input_path if args.input_path else args.repo_path
    if not repo_path:
        repo_path = '.'
    
    # Create converter and run
    converter = Repo2Txt(repo_path, args.output, args.ignore_file)
    success = converter.convert()
    
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()