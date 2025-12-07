"""
Book Loader for Physical AI Textbook
Loads and processes textbook content from markdown files
"""

import os
import glob
from typing import List, Dict, Any
from pathlib import Path
import re

class BookLoader:
    def __init__(self):
        self.chunk_size = 1000  # words
        self.overlap = 200  # words

    def load_book(self, docs_path: str = "docs") -> List[Dict[str, Any]]:
        """
        Load all markdown files from the docs directory and chunk them
        """
        chunks = []

        # Find all markdown files
        md_files = glob.glob(os.path.join(docs_path, "**/*.md"), recursive=True)
        md_files.extend(glob.glob(os.path.join(docs_path, "**/*.mdx"), recursive=True))

        print(f"Found {len(md_files)} markdown files")

        for file_path in md_files:
            try:
                chunks.extend(self._process_file(file_path))
            except Exception as e:
                print(f"Error processing {file_path}: {e}")
                continue

        return chunks

    def _process_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Process a single markdown file and split into chunks
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract metadata from file path and content
        metadata = self._extract_metadata(file_path, content)

        # Clean the content (remove frontmatter, etc.)
        clean_content = self._clean_content(content)

        # Split into chunks
        chunks = self._chunk_text(clean_content, metadata)

        return chunks

    def _extract_metadata(self, file_path: str, content: str) -> Dict[str, Any]:
        """
        Extract metadata from file path and content
        """
        path = Path(file_path)

        # Extract module from path
        parts = path.parts
        module = "general"
        section = ""

        # Try to determine module from path structure
        if "tutorial-basics" in str(path):
            module = "basics"
            section = path.stem
        elif "tutorial-extras" in str(path):
            module = "advanced"
            section = path.stem
        elif "intro" in str(path):
            module = "introduction"
            section = "overview"

        # Extract title from first heading
        title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        title = title_match.group(1).strip() if title_match else path.stem

        return {
            "source": str(path),
            "module": module,
            "section": section,
            "title": title,
            "file_path": file_path
        }

    def _clean_content(self, content: str) -> str:
        """
        Clean markdown content by removing frontmatter and unwanted elements
        """
        # Remove frontmatter
        content = re.sub(r'^---\n.*?\n---\n', '', content, flags=re.DOTALL)

        # Remove code blocks (optional - you might want to keep them)
        # content = re.sub(r'```.*?```', '', content, flags=re.DOTALL)

        # Remove HTML tags
        content = re.sub(r'<[^>]+>', '', content)

        # Remove extra whitespace
        content = re.sub(r'\n\s*\n', '\n\n', content)

        return content.strip()

    def _chunk_text(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Split text into overlapping chunks
        """
        words = text.split()
        chunks = []

        if not words:
            return chunks

        start = 0
        chunk_index = 0
        total_chunks = max(1, (len(words) + self.chunk_size - self.overlap - 1) // (self.chunk_size - self.overlap))

        while start < len(words):
            end = min(start + self.chunk_size, len(words))
            chunk_words = words[start:end]
            chunk_text = ' '.join(chunk_words)

            chunk = {
                "content": chunk_text,
                "source": metadata["source"],
                "chunk_index": chunk_index,
                "total_chunks": total_chunks,
                "module": metadata["module"],
                "section": metadata["section"],
                "title": metadata["title"],
                "metadata": metadata
            }

            chunks.append(chunk)
            chunk_index += 1

            # Move start position with overlap
            start = end - self.overlap
            if start >= len(words):
                break

        return chunks

    def get_module_structure(self, docs_path: str = "docs") -> Dict[str, List[str]]:
        """
        Get the structure of modules and their sections
        """
        structure = {}

        md_files = glob.glob(os.path.join(docs_path, "**/*.md"), recursive=True)
        md_files.extend(glob.glob(os.path.join(docs_path, "**/*.mdx"), recursive=True))

        for file_path in md_files:
            path = Path(file_path)
            parts = path.parts

            # Determine module
            module = "general"
            if "tutorial-basics" in str(path):
                module = "basics"
            elif "tutorial-extras" in str(path):
                module = "advanced"
            elif "intro" in str(path):
                module = "introduction"

            if module not in structure:
                structure[module] = []

            structure[module].append(str(path))

        return structure

    def load_specific_module(self, module_name: str, docs_path: str = "docs") -> List[Dict[str, Any]]:
        """
        Load content for a specific module
        """
        all_chunks = self.load_book(docs_path)
        return [chunk for chunk in all_chunks if chunk["module"] == module_name]
