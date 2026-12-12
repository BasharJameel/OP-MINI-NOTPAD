import tkinter as tk

from ui.main_window import MiniTextEditor


def main():
    root = tk.Tk()
    MiniTextEditor(root)
    root.mainloop()


if __name__ == "__main__":
    main()