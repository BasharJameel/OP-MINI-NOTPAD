from pathlib import Path


def create_backup(file_path, content, backup_folder="Backups"):
    backup_folder = Path(backup_folder)
    backup_folder.mkdir(exist_ok=True)
    backup_path = backup_folder / (Path(file_path).stem + ".autosave.txt")
    with open(backup_path, "w", encoding="utf-8") as file:
        file.write(content)