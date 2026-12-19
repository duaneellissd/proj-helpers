#!/usr/bin/env python3

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

C_TEMPLATE = """#include <stdio.h>

int main(void)
{
    printf("Hello from Xcode-generated C project!\\n");
    return 0;
}
"""

PBXPROJ_TEMPLATE = """// !$*UTF8*$!
// Minimal Xcode project placeholder
"""

class XcodeProjectGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Xcode C Project Generator")

        tk.Label(root, text="Project Name").pack(pady=5)

        self.project_name = tk.Entry(root, width=40)
        self.project_name.pack(pady=5)
        self.project_name.insert(0, "MyCProject")

        tk.Button(
            root,
            text="Create Xcode Project",
            command=self.create_project
        ).pack(pady=10)

    def create_project(self):
        name = self.project_name.get().strip()

        if not name:
            messagebox.showerror("Error", "Enter a project name.")
            return

        destination = filedialog.askdirectory(
            title="Select Project Location"
        )

        if not destination:
            return

        project_dir = Path(destination) / name
        xcodeproj_dir = project_dir / f"{name}.xcodeproj"

        xcodeproj_dir.mkdir(parents=True, exist_ok=True)

        (project_dir / "main.c").write_text(
            C_TEMPLATE,
            encoding="utf-8"
        )

        (xcodeproj_dir / "project.pbxproj").write_text(
            PBXPROJ_TEMPLATE,
            encoding="utf-8"
        )

        messagebox.showinfo(
            "Success",
            f"Project created:\\n{project_dir}"
        )

if __name__ == "__main__":
    root = tk.Tk()
    app = XcodeProjectGenerator(root)
    root.mainloop()
