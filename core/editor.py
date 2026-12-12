from pathlib import Path


class Editor:
    """Document state independent of the Tkinter interface."""

    def __init__(self):
        self.file_path = None
        self.is_modified = False

    def mark_modified(self):
        self.is_modified = True

    def mark_saved(self):
        self.is_modified = False

    def set_file_path(self, path):
        self.file_path = Path(path) if path is not None else None

    def clear(self):
        self.file_path = None
        self.is_modified = False