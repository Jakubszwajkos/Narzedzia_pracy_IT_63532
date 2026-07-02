from __future__ import annotations

import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .conversion import ConversionError, convert_file


class ConverterUI:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Konwerter danych JSON/YAML/XML")
        self.root.geometry("720x280")
        self.root.minsize(640, 240)

        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Gotowy")

        self._result_queue: queue.Queue[tuple[bool, str]] = queue.Queue()
        self._worker: threading.Thread | None = None

        self._build_layout()
        self.root.after(100, self._process_queue)

    def _build_layout(self) -> None:
        frame = ttk.Frame(self.root, padding=16)
        frame.pack(fill="both", expand=True)

        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text="Plik wejsciowy:").grid(row=0, column=0, sticky="w", pady=(0, 8))
        ttk.Entry(frame, textvariable=self.input_var).grid(
            row=0, column=1, sticky="ew", padx=(8, 8), pady=(0, 8)
        )
        ttk.Button(frame, text="Wybierz", command=self._pick_input).grid(row=0, column=2, pady=(0, 8))

        ttk.Label(frame, text="Plik wyjsciowy:").grid(row=1, column=0, sticky="w", pady=(0, 8))
        ttk.Entry(frame, textvariable=self.output_var).grid(
            row=1, column=1, sticky="ew", padx=(8, 8), pady=(0, 8)
        )
        ttk.Button(frame, text="Zapisz jako", command=self._pick_output).grid(row=1, column=2, pady=(0, 8))

        ttk.Button(frame, text="Konwertuj", command=self._run_async_conversion).grid(
            row=2, column=1, sticky="e", pady=(8, 8)
        )

        ttk.Separator(frame, orient="horizontal").grid(row=3, column=0, columnspan=3, sticky="ew", pady=(8, 8))
        ttk.Label(frame, textvariable=self.status_var).grid(row=4, column=0, columnspan=3, sticky="w")

        ttk.Label(
            frame,
            text="Obslugiwane rozszerzenia: .json, .yml, .yaml, .xml",
            foreground="#555555",
        ).grid(row=5, column=0, columnspan=3, sticky="w", pady=(8, 0))

    def _pick_input(self) -> None:
        filename = filedialog.askopenfilename(
            title="Wybierz plik wejsciowy",
            filetypes=[
                ("Pliki danych", "*.json *.yml *.yaml *.xml"),
                ("Wszystkie pliki", "*.*"),
            ],
        )
        if filename:
            self.input_var.set(filename)

    def _pick_output(self) -> None:
        filename = filedialog.asksaveasfilename(
            title="Wybierz plik wyjsciowy",
            defaultextension=".json",
            filetypes=[
                ("JSON", "*.json"),
                ("YAML", "*.yml *.yaml"),
                ("XML", "*.xml"),
            ],
        )
        if filename:
            self.output_var.set(filename)

    def _run_async_conversion(self) -> None:
        if self._worker is not None and self._worker.is_alive():
            messagebox.showinfo("Konwerter", "Trwa juz konwersja. Poczekaj na jej zakonczenie.")
            return

        input_path = self.input_var.get().strip()
        output_path = self.output_var.get().strip()

        if not input_path or not output_path:
            messagebox.showerror("Blad", "Podaj plik wejsciowy i wyjsciowy.")
            return

        self.status_var.set("Konwersja w toku...")
        self._worker = threading.Thread(
            target=self._conversion_worker,
            args=(input_path, output_path),
            daemon=True,
        )
        self._worker.start()

    def _conversion_worker(self, input_path: str, output_path: str) -> None:
        try:
            convert_file(input_path, output_path)
            self._result_queue.put((True, f"Konwersja zakonczona: {output_path}"))
        except ConversionError as exc:
            self._result_queue.put((False, str(exc)))
        except Exception as exc:
            self._result_queue.put((False, f"Nieoczekiwany blad: {exc}"))

    def _process_queue(self) -> None:
        try:
            success, message = self._result_queue.get_nowait()
            self.status_var.set(message)
            if success:
                messagebox.showinfo("Sukces", message)
            else:
                messagebox.showerror("Blad", message)
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self._process_queue)

    def run(self) -> None:
        self.root.mainloop()


def run_ui() -> None:
    app = ConverterUI()
    app.run()
