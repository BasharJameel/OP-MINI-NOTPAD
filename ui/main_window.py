import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog

from core.editor import Editor
from services.backup import create_backup
from services.file_info import get_file_information
from services.file_manager import FileManager


class MiniTextEditor:
    def __init__(self, root):
        self.root = root
        self.editor = Editor()

        self.root.title("Mini Text Editor")
        self.root.geometry("900x600")
        self.root.minsize(600, 400)

        self.create_menu()
        self.create_toolbar()
        self.create_text_area()
        self.create_status_bar()

        self.root.protocol("WM_DELETE_WINDOW", self.exit_editor)
        self.root.after(60000, self.auto_backup)

        self.update_title()
        self.update_status()

    @property
    def file_path(self):
        return self.editor.file_path

    @file_path.setter
    def file_path(self, path):
        self.editor.set_file_path(path)

    @property
    def is_modified(self):
        return self.editor.is_modified

    def create_menu(self):
        menu_bar = tk.Menu(self.root)
        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="New", accelerator="Ctrl+N", command=self.new_file)
        file_menu.add_command(label="Open", accelerator="Ctrl+O", command=self.open_file)
        file_menu.add_command(label="Save", accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(label="Save As", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Rename File", command=self.rename_file)
        file_menu.add_command(label="Copy File", command=self.copy_file)
        file_menu.add_command(label="Move File", command=self.move_file)
        file_menu.add_command(label="Delete File", command=self.delete_file)
        file_menu.add_separator()
        file_menu.add_command(label="File Information", command=self.file_information)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.exit_editor)
        menu_bar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menu_bar, tearoff=0)
        edit_menu.add_command(
            label="Undo", accelerator="Ctrl+Z",
            command=lambda: self.text_area.event_generate("<<Undo>>")
        )
        edit_menu.add_command(
            label="Redo", accelerator="Ctrl+Y",
            command=lambda: self.text_area.event_generate("<<Redo>>")
        )
        edit_menu.add_separator()
        edit_menu.add_command(
            label="Cut", accelerator="Ctrl+X",
            command=lambda: self.text_area.event_generate("<<Cut>>")
        )
        edit_menu.add_command(
            label="Copy", accelerator="Ctrl+C",
            command=lambda: self.text_area.event_generate("<<Copy>>")
        )
        edit_menu.add_command(
            label="Paste", accelerator="Ctrl+V",
            command=lambda: self.text_area.event_generate("<<Paste>>")
        )
        edit_menu.add_command(
            label="Select All", accelerator="Ctrl+A", command=self.select_all
        )
        edit_menu.add_separator()
        edit_menu.add_command(label="Find", accelerator="Ctrl+F", command=self.find_text)
        menu_bar.add_cascade(label="Edit", menu=edit_menu)

        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(label="About", command=self.about)
        menu_bar.add_cascade(label="Help", menu=help_menu)
        self.root.config(menu=menu_bar)

        self.root.bind("<Control-n>", lambda event: self.new_file())
        self.root.bind("<Control-o>", lambda event: self.open_file())
        self.root.bind("<Control-s>", lambda event: self.save_file())
        self.root.bind("<Control-a>", lambda event: self.select_all())
        self.root.bind("<Control-f>", lambda event: self.find_text())

    def create_toolbar(self):
        toolbar = tk.Frame(self.root, bg="#eeeeee")
        toolbar.pack(fill=tk.X)
        buttons = [
            ("New", self.new_file),
            ("Open", self.open_file),
            ("Save", self.save_file),
            ("Save As", self.save_as),
        ]
        for name, command in buttons:
            tk.Button(toolbar, text=name, command=command, padx=10).pack(
                side=tk.LEFT, padx=3, pady=5
            )

    def create_text_area(self):
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True)
        self.text_area = tk.Text(
            frame, wrap=tk.WORD, undo=True, font=("Arial", 13), padx=10, pady=10
        )
        scrollbar = tk.Scrollbar(frame, command=self.text_area.yview)
        self.text_area.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.text_area.bind("<<Modified>>", self.on_text_modified)
        self.text_area.edit_modified(False)

    def create_status_bar(self):
        self.status_bar = tk.Label(
            self.root, text="Ready", anchor="w", bg="#eeeeee", padx=8
        )
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def get_content(self):
        return self.text_area.get("1.0", "end-1c")

    def on_text_modified(self, event=None):
        if self.text_area.edit_modified():
            self.editor.mark_modified()
            self.text_area.edit_modified(False)
            self.update_title()
            self.update_status()

    def update_title(self):
        name = self.file_path.name if self.file_path else "Untitled"
        mark = "*" if self.is_modified else ""
        self.root.title(f"{mark}{name} - Mini Text Editor")

    def update_status(self):
        content = self.get_content()
        words = len(content.split())
        characters = len(content)
        lines = int(self.text_area.index("end-1c").split(".")[0])
        state = "Modified" if self.is_modified else "Saved"
        self.status_bar.config(
            text=f"{state} | Words: {words} | Characters: {characters} | Lines: {lines}"
        )

    def set_saved_state(self):
        self.editor.mark_saved()
        self.text_area.edit_modified(False)
        self.update_title()
        self.update_status()

    def clear_editor(self):
        self.text_area.delete("1.0", tk.END)
        self.text_area.edit_modified(False)
        self.editor.mark_saved()
        self.update_title()
        self.update_status()

    def save_file(self):
        if self.file_path is None:
            return self.save_as()
        try:
            FileManager.save(self.file_path, self.get_content())
            self.set_saved_state()
            messagebox.showinfo("Saved", "File saved successfully.")
            return True
        except OSError as error:
            messagebox.showerror("Save Error", str(error))
            return False

    def save_as(self):
        path = filedialog.asksaveasfilename(
            title="Save File",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not path:
            return False
        old_path = self.file_path
        self.file_path = Path(path)
        if self.save_file():
            return True
        self.file_path = old_path
        self.update_title()
        return False

    def open_file(self):
        if not self.confirm_unsaved_changes():
            return
        path = filedialog.askopenfilename(
            title="Open File",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not path:
            return
        try:
            content = FileManager.load(path)
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert("1.0", content)
            self.file_path = Path(path)
            self.set_saved_state()
        except (OSError, UnicodeError) as error:
            messagebox.showerror("Open Error", str(error))

    def new_file(self):
        if not self.confirm_unsaved_changes():
            return
        self.clear_editor()
        self.file_path = None
        self.update_title()
        self.update_status()

    def confirm_unsaved_changes(self):
        if not self.is_modified:
            return True
        answer = messagebox.askyesnocancel(
            "Unsaved Changes", "Do you want to save your changes?"
        )
        if answer is None:
            return False
        if answer:
            return self.save_file()
        return True

    def exit_editor(self):
        if self.confirm_unsaved_changes():
            self.root.destroy()

    def delete_file(self):
        if self.file_path is None:
            messagebox.showwarning("Warning", "There is no saved file to delete.")
            return
        if not self.confirm_unsaved_changes():
            return
        if not messagebox.askyesno(
            "Delete File", f"Are you sure you want to delete:\n{self.file_path}?"
        ):
            return
        try:
            FileManager.delete(self.file_path)
            messagebox.showinfo("Deleted", "File deleted successfully.")
            self.file_path = None
            self.clear_editor()
        except OSError as error:
            messagebox.showerror("Delete Error", str(error))

    def rename_file(self):
        if self.file_path is None:
            messagebox.showwarning("Warning", "Save the file first.")
            return
        if not self.confirm_unsaved_changes():
            return
        new_path = filedialog.asksaveasfilename(
            title="Rename File",
            initialdir=self.file_path.parent,
            initialfile=self.file_path.name,
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt")],
        )
        if not new_path:
            return
        new_path = Path(new_path)
        if new_path == self.file_path:
            return
        if new_path.exists():
            messagebox.showerror("Error", "A file with this name already exists.")
            return
        try:
            self.file_path = FileManager.rename(self.file_path, new_path)
            self.update_title()
            messagebox.showinfo("Renamed", "File renamed successfully.")
        except OSError as error:
            messagebox.showerror("Rename Error", str(error))

    def copy_file(self):
        if self.file_path is None:
            messagebox.showwarning("Warning", "Save the file first.")
            return
        if not self.confirm_unsaved_changes():
            return
        folder = filedialog.askdirectory(title="Choose Destination Folder")
        if not folder:
            return
        destination = Path(folder) / self.file_path.name
        if destination.exists():
            messagebox.showerror(
                "Error", "A file with this name already exists in that folder."
            )
            return
        try:
            FileManager.copy(self.file_path, destination)
            messagebox.showinfo("Copied", f"File copied to:\n{destination}")
        except OSError as error:
            messagebox.showerror("Copy Error", str(error))

    def move_file(self):
        if self.file_path is None:
            messagebox.showwarning("Warning", "Save the file first.")
            return
        if not self.confirm_unsaved_changes():
            return
        folder = filedialog.askdirectory(title="Choose Destination Folder")
        if not folder:
            return
        destination = Path(folder) / self.file_path.name
        if destination.exists():
            messagebox.showerror(
                "Error", "A file with this name already exists in that folder."
            )
            return
        try:
            self.file_path = FileManager.move(self.file_path, destination)
            self.update_title()
            messagebox.showinfo("Moved", "File moved successfully.")
        except OSError as error:
            messagebox.showerror("Move Error", str(error))

    def file_information(self):
        if self.file_path is None or not self.file_path.exists():
            messagebox.showwarning("Information", "Save the document first.")
            return
        try:
            details = get_file_information(self.file_path)
            messagebox.showinfo("File Information", details)
        except OSError as error:
            messagebox.showerror("Information Error", str(error))

    def select_all(self):
        self.text_area.tag_add("sel", "1.0", "end-1c")
        self.text_area.mark_set("insert", "1.0")
        self.text_area.see("insert")
        return "break"

    def find_text(self):
        word = simpledialog.askstring("Find", "Enter text to search:")
        if not word:
            return
        self.text_area.tag_remove("search", "1.0", tk.END)
        position = self.text_area.search(word, "1.0", stopindex=tk.END)
        if position:
            end = f"{position}+{len(word)}c"
            self.text_area.tag_add("search", position, end)
            self.text_area.tag_config("search", background="yellow")
            self.text_area.mark_set("insert", end)
            self.text_area.see(position)
        else:
            messagebox.showinfo("Find", "Text not found.")

    def auto_backup(self):
        if self.is_modified and self.file_path:
            try:
                create_backup(self.file_path, self.get_content())
            except OSError:
                pass
        self.root.after(60000, self.auto_backup)

    def about(self):
        messagebox.showinfo(
            "About",
            "Mini Text Editor\n"
            "Created using Python and Tkinter\n"
            "Operating Systems Course Project",
        )