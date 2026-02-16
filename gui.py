"""
Interfaccia grafica per il downsampler E57.
Pensata per utenti non tecnici su Windows.
"""

import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

# Supporto PyInstaller (futuro) e path relativo
if getattr(sys, 'frozen', False):
    _BASE_DIR = Path(sys._MEIPASS)
else:
    _BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(_BASE_DIR))

from core import analyze_e57, downsample_e57, E57Report, DownsampleProgress


# ── Costanti UI ───────────────────────────────────────────────────────

WINDOW_TITLE = "E57 Point Cloud Downsampler"
WINDOW_SIZE = "780x720"
BG_COLOR = "#f5f5f5"
ACCENT_COLOR = "#2563eb"
SUCCESS_COLOR = "#16a34a"
WARNING_COLOR = "#d97706"
ERROR_COLOR = "#dc2626"
CARD_BG = "#ffffff"
TEXT_COLOR = "#1e293b"
SUBTLE_COLOR = "#64748b"

PRESETS = {
    "Alta precisione (3mm) — dettagli architettonici fini": 0.003,
    "Rilievo architettonico (5mm) — consigliato per edifici": 0.005,
    "Rilievo strutturale (10mm) — dimensioni generali": 0.010,
    "Volumetrie (20mm) — solo ingombri": 0.020,
}

OUTPUT_FORMATS = {
    "LAZ (compresso, consigliato)": ".laz",
    "LAS (non compresso)": ".las",
    "E57": ".e57",
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(WINDOW_TITLE)
        self.geometry(WINDOW_SIZE)
        self.configure(bg=BG_COLOR)
        self.resizable(True, True)
        self.minsize(700, 650)

        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.preset_var = tk.StringVar()
        self.format_var = tk.StringVar()
        self.report: E57Report | None = None
        self.processing = False

        self._build_ui()

    def _build_ui(self):
        main = tk.Frame(self, bg=BG_COLOR)
        main.pack(fill="both", expand=True, padx=24, pady=16)

        # Titolo
        tk.Label(
            main, text="Point Cloud Downsampler",
            font=("Segoe UI", 18, "bold"), bg=BG_COLOR, fg=TEXT_COLOR,
        ).pack(anchor="w", pady=(0, 2))
        tk.Label(
            main,
            text="Riduci la dimensione di file E57 mantenendo la qualità necessaria",
            font=("Segoe UI", 10), bg=BG_COLOR, fg=SUBTLE_COLOR,
        ).pack(anchor="w", pady=(0, 16))

        # ── Card 1: File di input ──
        card1 = self._card(main, "1. Seleziona il file E57")
        file_frame = tk.Frame(card1, bg=CARD_BG)
        file_frame.pack(fill="x")

        self.input_entry = tk.Entry(
            file_frame, textvariable=self.input_path,
            font=("Segoe UI", 10), state="readonly",
            readonlybackground="#f8fafc", relief="solid", bd=1,
        )
        self.input_entry.pack(side="left", fill="x", expand=True, ipady=6)

        self.browse_btn = tk.Button(
            file_frame, text="Sfoglia...", command=self._browse_input,
            font=("Segoe UI", 10), bg=ACCENT_COLOR, fg="white",
            relief="flat", padx=16, pady=6, cursor="hand2",
        )
        self.browse_btn.pack(side="right", padx=(10, 0))

        self.info_frame = tk.Frame(card1, bg=CARD_BG)
        self.info_label = tk.Label(
            self.info_frame, text="", font=("Segoe UI", 9),
            bg=CARD_BG, fg=TEXT_COLOR, justify="left", anchor="w",
        )
        self.info_label.pack(fill="x", pady=(8, 0))

        # ── Card 2: Qualità ──
        card2 = self._card(main, "2. Scegli il livello di dettaglio")

        self.preset_var.set(list(PRESETS.keys())[1])
        for label in PRESETS:
            tk.Radiobutton(
                card2, text=label, variable=self.preset_var, value=label,
                font=("Segoe UI", 10), bg=CARD_BG, fg=TEXT_COLOR,
                activebackground=CARD_BG, anchor="w", padx=4, pady=2,
                selectcolor=CARD_BG,
            ).pack(fill="x")

        custom_frame = tk.Frame(card2, bg=CARD_BG)
        custom_frame.pack(fill="x", pady=(6, 0))
        tk.Radiobutton(
            custom_frame, text="Personalizzato:", variable=self.preset_var,
            value="custom", font=("Segoe UI", 10), bg=CARD_BG, fg=TEXT_COLOR,
            activebackground=CARD_BG, selectcolor=CARD_BG,
        ).pack(side="left")
        self.custom_entry = tk.Entry(
            custom_frame, font=("Segoe UI", 10), width=8,
            relief="solid", bd=1,
        )
        self.custom_entry.insert(0, "0.005")
        self.custom_entry.pack(side="left", padx=4, ipady=4)
        tk.Label(
            custom_frame, text="metri",
            font=("Segoe UI", 9), bg=CARD_BG, fg=SUBTLE_COLOR,
        ).pack(side="left")

        # ── Card 3: Formato output ──
        card3 = self._card(main, "3. Formato di output")
        self.format_var.set(list(OUTPUT_FORMATS.keys())[0])

        for label in OUTPUT_FORMATS:
            tk.Radiobutton(
                card3, text=label, variable=self.format_var, value=label,
                font=("Segoe UI", 10), bg=CARD_BG, fg=TEXT_COLOR,
                activebackground=CARD_BG, selectcolor=CARD_BG,
            ).pack(anchor="w", padx=4, pady=1)

        # ── Bottone avvio ──
        self.start_btn = tk.Button(
            main, text="Avvia downsampling", command=self._start,
            font=("Segoe UI", 12, "bold"), bg=ACCENT_COLOR, fg="white",
            relief="flat", padx=32, pady=10, cursor="hand2",
            state="disabled",
        )
        self.start_btn.pack(pady=(16, 8))

        # ── Progresso ──
        self.progress_frame = tk.Frame(main, bg=BG_COLOR)
        self.progress_bar = ttk.Progressbar(
            self.progress_frame, mode="indeterminate", length=400,
        )
        self.progress_bar.pack(fill="x", pady=(0, 6))
        self.progress_label = tk.Label(
            self.progress_frame, text="", font=("Segoe UI", 10),
            bg=BG_COLOR, fg=TEXT_COLOR, wraplength=700, justify="left",
        )
        self.progress_label.pack(fill="x")

        # ── Log ──
        self.log_frame = tk.Frame(main, bg=BG_COLOR)
        self.log_text = tk.Text(
            self.log_frame, font=("Consolas", 9), height=8,
            bg="#1e293b", fg="#e2e8f0", relief="solid", bd=1,
            wrap="word", state="disabled",
        )
        self.log_text.pack(fill="both", expand=True)

    def _card(self, parent, title):
        frame = tk.Frame(parent, bg=CARD_BG, relief="solid", bd=1,
                         highlightbackground="#e2e8f0", highlightthickness=1)
        frame.pack(fill="x", pady=(0, 10))
        inner = tk.Frame(frame, bg=CARD_BG)
        inner.pack(fill="x", padx=16, pady=12)
        tk.Label(
            inner, text=title, font=("Segoe UI", 11, "bold"),
            bg=CARD_BG, fg=TEXT_COLOR,
        ).pack(anchor="w", pady=(0, 8))
        return inner

    # ── Azioni ────────────────────────────────────────────────────

    def _browse_input(self):
        path = filedialog.askopenfilename(
            title="Seleziona file E57",
            filetypes=[("File E57", "*.e57"), ("Tutti i file", "*.*")],
        )
        if path:
            self.input_path.set(path)
            self._analyze_file(path)

    def _analyze_file(self, path):
        self.info_label.config(text="Analisi in corso...", fg=SUBTLE_COLOR)
        self.info_frame.pack(fill="x")
        self.start_btn.config(state="disabled")
        self.update_idletasks()

        def _run():
            try:
                report = analyze_e57(path)
                self.report = report
                self.after(0, lambda: self._show_report(report))
            except Exception as e:
                self.after(0, lambda: self._show_error(f"Errore nell'analisi: {e}"))

        threading.Thread(target=_run, daemon=True).start()

    def _show_report(self, r: E57Report):
        lines = [
            f"Dimensione file: {r.file_size_gb:.2f} GB",
            f"Scan: {r.scan_count}    |    Punti totali: {r.total_points:,}",
        ]

        attrs = []
        if r.has_color:
            attrs.append("colori RGB")
        if r.has_intensity:
            attrs.append("intensità")
        if attrs:
            lines.append(f"Attributi: {', '.join(attrs)}")

        if r.scan_count == 1:
            lines.append(
                f"\n⚠ Il file contiene un unico scan — verrà usata "
                f"la modalità chunked (RAM stimata: ~{r.estimated_max_ram_gb:.1f} GB)"
            )
        elif r.estimated_max_ram_gb > 8:
            lines.append(
                f"\n⚠ Scan più grande: ~{r.estimated_max_ram_gb:.1f} GB RAM → modalità chunked"
            )

        if 1 < r.scan_count <= 10:
            lines.append("")
            for s in r.scans:
                pct = s.point_count / max(r.total_points, 1) * 100
                lines.append(f"  Scan {s.index}: {s.point_count:>12,} punti ({pct:.1f}%)")

        self.info_label.config(text="\n".join(lines), fg=TEXT_COLOR)
        self.start_btn.config(state="normal")

        input_p = Path(r.file_path)
        ext = OUTPUT_FORMATS[self.format_var.get()]
        suggested = input_p.parent / f"{input_p.stem}_downsampled{ext}"
        self.output_path.set(str(suggested))

    def _show_error(self, msg):
        self.info_label.config(text=msg, fg=ERROR_COLOR)
        self.start_btn.config(state="disabled")

    def _get_voxel_size(self) -> float:
        preset = self.preset_var.get()
        if preset == "custom":
            try:
                val = float(self.custom_entry.get().replace(",", "."))
                if val <= 0:
                    raise ValueError
                return val
            except ValueError:
                raise ValueError("Valore voxel personalizzato non valido")
        return PRESETS[preset]

    def _start(self):
        if self.processing:
            return

        try:
            voxel_size = self._get_voxel_size()
        except ValueError as e:
            messagebox.showerror("Errore", str(e))
            return

        ext = OUTPUT_FORMATS[self.format_var.get()]
        ft_map = {
            ".laz": ("File LAZ", "*.laz"),
            ".las": ("File LAS", "*.las"),
            ".e57": ("File E57", "*.e57"),
        }

        default_name = Path(self.input_path.get()).stem + f"_downsampled{ext}"
        default_dir = str(Path(self.input_path.get()).parent)

        output = filedialog.asksaveasfilename(
            title="Salva file di output",
            initialdir=default_dir,
            initialfile=default_name,
            filetypes=[ft_map[ext], ("Tutti i file", "*.*")],
            defaultextension=ext,
        )
        if not output:
            return

        self.output_path.set(output)
        self.processing = True
        self.start_btn.config(state="disabled", text="Elaborazione in corso...")
        self.browse_btn.config(state="disabled")

        self.progress_frame.pack(fill="x", pady=(8, 4))
        self.log_frame.pack(fill="both", expand=True, pady=(4, 0))
        self.progress_bar.start(15)

        self.log_text.config(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.config(state="disabled")

        self._log(f"Input:      {self.input_path.get()}")
        self._log(f"Output:     {output}")
        self._log(f"Voxel size: {voxel_size}m ({voxel_size * 1000}mm)")
        self._log("")

        def _run():
            downsample_e57(
                input_path=self.input_path.get(),
                output_path=output,
                voxel_size=voxel_size,
                on_progress=lambda p: self.after(0, lambda: self._on_progress(p)),
            )

        threading.Thread(target=_run, daemon=True).start()

    def _on_progress(self, p: DownsampleProgress):
        self.progress_label.config(text=p.message)
        self._log(p.message)

        if p.finished:
            self.progress_bar.stop()
            self.processing = False
            self.browse_btn.config(state="normal")

            if p.error:
                self.progress_label.config(fg=ERROR_COLOR)
                self.start_btn.config(text="Avvia downsampling", state="normal")
                messagebox.showerror("Errore", p.error)
            else:
                self.progress_label.config(fg=SUCCESS_COLOR)
                self.start_btn.config(text="Avvia downsampling", state="normal")

                output_size = Path(self.output_path.get()).stat().st_size / (1024 ** 3)
                ratio = (1 - p.points_result / max(p.points_original, 1)) * 100

                msg = (
                    f"Downsampling completato!\n\n"
                    f"Punti: {p.points_original:,} → {p.points_result:,} (-{ratio:.1f}%)\n"
                    f"Dimensione output: {output_size:.2f} GB\n\n"
                    f"File salvato in:\n{self.output_path.get()}"
                )

                result = messagebox.askokcancel(
                    "Completato",
                    msg + "\n\nVuoi aprire la cartella del file?",
                    icon="info",
                )
                if result:
                    folder = str(Path(self.output_path.get()).parent)
                    if sys.platform == "win32":
                        os.startfile(folder)

    def _log(self, text):
        self.log_text.config(state="normal")
        self.log_text.insert("end", text + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")


def main():
    def handle_exception(exc_type, exc_value, exc_tb):
        import traceback
        error_msg = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        try:
            messagebox.showerror(
                "Errore imprevisto",
                f"Si è verificato un errore:\n\n{exc_value}\n\n"
                f"Dettagli tecnici copiati negli appunti."
            )
            root = tk.Tk()
            root.withdraw()
            root.clipboard_clear()
            root.clipboard_append(error_msg)
            root.destroy()
        except Exception:
            pass
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = handle_exception

    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
