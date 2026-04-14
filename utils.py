import os
import base64

def get_local_files(directory_path):
    """
    Recursively scans the directory and yields tuples of (relative_path, absolute_path).
    This keeps the folder structure intact when uploading to GitHub.
    """
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            absolute_path = os.path.join(root, file)
            # Create a path relative to the given directory
            relative_path = os.path.relpath(absolute_path, directory_path)
            # Standardize paths to use forward slashes for Git
            relative_path = relative_path.replace(os.sep, '/')
            yield relative_path, absolute_path

def read_file_as_base64(filepath):
    """
    Reads a file as binary and encodes it into a Base64 string.
    This works universally for both text and binary files (like images/PDFs in tests).
    """
    with open(filepath, 'rb') as f:
        file_content = f.read()
    
    return base64.b64encode(file_content).decode('utf-8')
