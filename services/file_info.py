from datetime import datetime


def get_file_information(path):
    info = path.stat()
    modified = datetime.fromtimestamp(info.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    writable = "Yes" if info.st_mode & 0o200 else "Check permissions"

    return (
        f"File Name: {path.name}\n"
        f"Full Path: {path.resolve()}\n"
        f"Size: {info.st_size} bytes\n"
        f"Extension: {path.suffix}\n"
        f"Last Modified: {modified}\n"
        f"Writable: {writable}"
    )