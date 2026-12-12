import shutil
from pathlib import Path


class FileManager:
    @staticmethod
    def save(path, content):
        with open(path, "w", encoding="utf-8") as file:
            file.write(content)

    @staticmethod
    def load(path):
        with open(path, "r", encoding="utf-8") as file:
            return file.read()

    @staticmethod
    def rename(source, destination):
        return Path(source).rename(destination)

    @staticmethod
    def copy(source, destination):
        return shutil.copy2(source, destination)

    @staticmethod
    def move(source, destination):
        return Path(shutil.move(str(source), str(destination)))

    @staticmethod
    def delete(path):
        Path(path).unlink()