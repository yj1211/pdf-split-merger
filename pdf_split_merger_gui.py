from __future__ import annotations

import re
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


PART_SUFFIX_PATTERN = re.compile(r"^(?P<base>.+)\.(?P<part>\d+)$")


class SplitFileError(Exception):
    """Raised when split-file validation or merging fails."""


def parse_split_file(selected_path: str | Path) -> tuple[Path, int]:
    path = Path(selected_path).expanduser().resolve()
    match = PART_SUFFIX_PATTERN.match(path.name)
    if not match:
        raise SplitFileError("Selected file is not a numbered split file like file.pdf.1")

    base_name = match.group("base")
    part_number = int(match.group("part"))
    return path.with_name(base_name), part_number


def discover_parts(base_path: Path) -> list[Path]:
    parts: list[tuple[int, Path]] = []

    for candidate in base_path.parent.iterdir():
        if not candidate.is_file():
            continue

        match = PART_SUFFIX_PATTERN.match(candidate.name)
        if not match or match.group("base") != base_path.name:
            continue

        parts.append((int(match.group("part")), candidate))

    if not parts:
        raise SplitFileError(
            f"No split parts found for {base_path.name}. Expected files like {base_path.name}.1"
        )

    parts.sort(key=lambda item: item[0])

    if parts[0][0] != 1:
        raise SplitFileError(
            f"Split parts must start at .1, but the first part found was .{parts[0][0]}"
        )

    for expected, (part_number, _) in enumerate(parts, start=1):
        if part_number != expected:
            raise SplitFileError(
                f"Missing or out-of-order split part. Expected .{expected} but found .{part_number}"
            )

    return [path for _, path in parts]


def build_output_path(base_path: Path) -> Path:
    if base_path.suffix.lower() == ".pdf":
        return base_path.with_name(f"{base_path.stem}_merged.pdf")
    return base_path.with_name(f"{base_path.name}_merged.pdf")


def merge_parts(selected_path: str | Path, overwrite: bool) -> Path:
    base_path, _ = parse_split_file(selected_path)
    parts = discover_parts(base_path)
    output_path = build_output_path(base_path)

    if output_path.exists() and not overwrite:
        raise FileExistsError(str(output_path))

    with output_path.open("wb") as destination:
        for part in parts:
            with part.open("rb") as source:
                while True:
                    chunk = source.read(1024 * 1024)
                    if not chunk:
                        break
                    destination.write(chunk)

    return output_path


class PdfSplitMergerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("PDF Split Merger")
        self.root.resizable(False, False)

        self.selected_path = tk.StringVar()
        self.status_text = tk.StringVar(value="Choose any split file such as .pdf.1 or .pdf.2")

        self._build_ui()

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, text="Selected file").grid(row=0, column=0, sticky="w")

        path_entry = ttk.Entry(frame, textvariable=self.selected_path, width=68, state="readonly")
        path_entry.grid(row=1, column=0, columnspan=2, pady=(6, 12), sticky="we")

        browse_button = ttk.Button(frame, text="Input", command=self.choose_file)
        browse_button.grid(row=2, column=0, padx=(0, 8), sticky="we")

        transform_button = ttk.Button(frame, text="Transform", command=self.transform)
        transform_button.grid(row=2, column=1, sticky="we")

        status_label = ttk.Label(
            frame,
            textvariable=self.status_text,
            foreground="#444444",
            wraplength=460,
            justify="left",
        )
        status_label.grid(row=3, column=0, columnspan=2, pady=(12, 0), sticky="w")

        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)

    def choose_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Choose a split file",
            filetypes=[
                ("Split files", "*.*"),
                ("All files", "*.*"),
            ],
        )
        if not file_path:
            return

        self.selected_path.set(file_path)
        self.status_text.set("Ready to merge the selected split file set.")

    def transform(self) -> None:
        selected = self.selected_path.get().strip()
        if not selected:
            messagebox.showerror("No file selected", "Please choose a split file first.")
            return

        try:
            base_path, _ = parse_split_file(selected)
            output_path = build_output_path(base_path)

            overwrite = True
            if output_path.exists():
                overwrite = messagebox.askyesno(
                    "Overwrite existing file?",
                    f"{output_path.name} already exists.\n\nDo you want to overwrite it?",
                )
                if not overwrite:
                    self.status_text.set("Merge cancelled. Existing output file was kept.")
                    return

            merged_path = merge_parts(selected, overwrite=overwrite)
        except SplitFileError as exc:
            messagebox.showerror("Merge failed", str(exc))
            self.status_text.set("Merge failed. Check the split file names and order.")
        except PermissionError:
            messagebox.showerror(
                "Merge failed",
                "Cannot write the output file. It may be open in another program.",
            )
            self.status_text.set("Merge failed because the output file could not be written.")
        except OSError as exc:
            messagebox.showerror("Merge failed", f"Unexpected file error:\n{exc}")
            self.status_text.set("Merge failed because of a file system error.")
        else:
            messagebox.showinfo("Merge complete", f"Created:\n{merged_path}")
            self.status_text.set(f"Merge complete: {merged_path.name}")


def main() -> None:
    root = tk.Tk()
    PdfSplitMergerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
