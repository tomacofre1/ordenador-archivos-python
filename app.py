"""Interfaz gráfica sencilla para el Ordenador Automático de Archivos."""

from __future__ import annotations

import tkinter as tk
from collections import Counter
from pathlib import Path
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

from organizer import (
    apply_organization,
    detect_default_folders,
    history_count,
    plan_organization,
    undo_last,
)


class OrganizerApp:
    """Ventana principal con botones de vista previa, ordenamiento y deshacer."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Ordenador Automático de Archivos")
        self.root.geometry("680x500")
        self.root.minsize(580, 420)
        self.root.configure(bg="#0f172a")

        self.defaults = detect_default_folders()
        self.folder_var = tk.StringVar(value=str(self.defaults["Descargas"]))
        self.status_var = tk.StringVar()

        self._build_ui()
        self._refresh_status()

    def _build_ui(self) -> None:
        pad = {"padx": 18}

        header = tk.Frame(self.root, bg="#0f172a")
        header.pack(fill="x", pady=(16, 8), **pad)

        tk.Label(
            header,
            text="🧹 Ordenador Automático de Archivos",
            font=("Segoe UI", 16, "bold"),
            fg="#f8fafc",
            bg="#0f172a",
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Clasifica tus archivos en carpetas por tipo, sin borrar nada y con botón para deshacer.",
            font=("Segoe UI", 10),
            fg="#94a3b8",
            bg="#0f172a",
        ).pack(anchor="w", pady=(2, 0))

        # Selector de carpeta
        folder_frame = tk.Frame(self.root, bg="#1e293b", bd=0, highlightthickness=1, highlightbackground="#334155")
        folder_frame.pack(fill="x", pady=8, **pad)

        tk.Label(
            folder_frame,
            text="Carpeta elegida:",
            font=("Segoe UI", 9, "bold"),
            fg="#cbd5e1",
            bg="#1e293b",
        ).pack(anchor="w", padx=12, pady=(10, 4))

        row = tk.Frame(folder_frame, bg="#1e293b")
        row.pack(fill="x", padx=12, pady=(0, 8))

        entry = tk.Entry(
            row,
            textvariable=self.folder_var,
            font=("Consolas", 10),
            bg="#0f172a",
            fg="#f8fafc",
            insertbackground="#f8fafc",
            relief="flat",
        )
        entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 8))

        self._btn(row, "📂 Otra carpeta...", self._choose_folder, "#334155", "#f8fafc").pack(side="right")

        presets = tk.Frame(folder_frame, bg="#1e293b")
        presets.pack(fill="x", padx=12, pady=(0, 10))
        tk.Label(presets, text="Accesos rápidos:", font=("Segoe UI", 9), fg="#94a3b8", bg="#1e293b").pack(
            side="left", padx=(0, 8)
        )
        self._btn(presets, "📥 Descargas", lambda: self._set_folder("Descargas"), "#334155", "#e2e8f0").pack(
            side="left", padx=(0, 6)
        )
        self._btn(presets, "🖥️ Escritorio", lambda: self._set_folder("Escritorio"), "#334155", "#e2e8f0").pack(
            side="left"
        )

        # Botones de acción
        actions = tk.Frame(self.root, bg="#0f172a")
        actions.pack(fill="x", pady=8, **pad)

        self._btn(actions, "👁️ Vista previa (no mueve nada)", self._preview, "#2563eb", "#ffffff").pack(
            side="left", padx=(0, 8)
        )
        self._btn(actions, "✨ Ordenar ahora", self._organize, "#16a34a", "#ffffff").pack(side="left", padx=(0, 8))
        self._btn(actions, "↩️ Deshacer último orden", self._undo, "#d97706", "#ffffff").pack(side="right")

        # Cuadro de resultados
        self.log = ScrolledText(
            self.root,
            font=("Consolas", 10),
            bg="#020617",
            fg="#e2e8f0",
            insertbackground="#e2e8f0",
            relief="flat",
            padx=10,
            pady=10,
            wrap="word",
        )
        self.log.pack(fill="both", expand=True, pady=(4, 8), **pad)
        self._write_log(
            "Consejo: presiona primero 'Vista previa' para ver qué se moverá antes de hacer cambios.\n"
            "• Nunca se borran archivos.\n"
            "• No se tocan carpetas existentes ni accesos directos (.lnk).\n"
        )

        # Barra de estado
        tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Segoe UI", 9),
            fg="#94a3b8",
            bg="#0f172a",
        ).pack(anchor="w", pady=(0, 12), **pad)

    def _btn(self, parent: tk.Widget, text: str, command: object, bg: str, fg: str) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=bg,
            activeforeground=fg,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6,
        )

    def _set_folder(self, key: str) -> None:
        self.folder_var.set(str(self.defaults[key]))
        self._refresh_status()

    def _choose_folder(self) -> None:
        chosen = filedialog.askdirectory(initialdir=self.folder_var.get(), title="Elige una carpeta")
        if chosen:
            self.folder_var.set(chosen)
            self._refresh_status()

    def _get_valid_folder(self) -> Path | None:
        folder = Path(self.folder_var.get().strip())
        if not folder.is_dir():
            messagebox.showerror("Carpeta no válida", f"No encontré la carpeta:\n{folder}")
            return None
        return folder

    def _write_log(self, text: str) -> None:
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.insert("1.0", text)
        self.log.configure(state="disabled")

    def _refresh_status(self) -> None:
        folder = Path(self.folder_var.get().strip())
        if not folder.is_dir():
            self.status_var.set("⚠️ La carpeta escrita no existe.")
            return
        count = history_count(folder)
        if count == 0:
            self.status_var.set(f"Carpeta lista: {folder} · Sin ordenamientos previos para deshacer.")
        else:
            self.status_var.set(f"Carpeta lista: {folder} · {count} ordenamiento(s) disponible(s) para deshacer.")

    def _preview(self) -> None:
        folder = self._get_valid_folder()
        if not folder:
            return
        moves = plan_organization(folder)
        if not moves:
            self._write_log("✅ Esta carpeta ya está limpia: no hay archivos sueltos para mover.")
            self._refresh_status()
            return

        counts = Counter(m.category for m in moves)
        lines = [f"👁️ VISTA PREVIA en {folder}", f"Se moverían {len(moves)} archivo(s) así:\n"]
        for cat, qty in sorted(counts.items()):
            lines.append(f"  📁 {cat}: {qty} archivo(s)")
        lines.append("\nDetalle:")
        for m in moves:
            lines.append(f"  • {m.source.name}  →  {m.category}/{m.destination.name}")
        self._write_log("\n".join(lines))
        self._refresh_status()

    def _organize(self) -> None:
        folder = self._get_valid_folder()
        if not folder:
            return
        moves = plan_organization(folder)
        if not moves:
            messagebox.showinfo("Ya está ordenada", "No hay archivos sueltos para mover en esta carpeta.")
            return

        if not messagebox.askyesno(
            "Confirmar ordenamiento",
            f"¿Mover {len(moves)} archivo(s) a sus carpetas dentro de:\n{folder}?\n\n(Siempre podrás volver atrás con 'Deshacer').",
        ):
            return

        result = apply_organization(folder)
        lines = [f"✅ ¡Listo! Se ordenaron {result['moved']} archivo(s) en {folder}:\n"]
        for cat, qty in sorted(result["by_category"].items()):
            lines.append(f"  📁 {cat}: {qty} archivo(s)")
        if result["errors"]:
            lines.append("\n⚠️ Algunos archivos no se pudieron mover (puede que estén abiertos):")
            for err in result["errors"]:
                lines.append(f"  • {err}")
        self._write_log("\n".join(lines))
        self._refresh_status()

    def _undo(self) -> None:
        folder = self._get_valid_folder()
        if not folder:
            return
        if history_count(folder) == 0:
            messagebox.showinfo("Nada que deshacer", "No hay ningún ordenamiento guardado en esta carpeta.")
            return

        if not messagebox.askyesno("Confirmar", "¿Devolver los archivos del último ordenamiento a su lugar original?"):
            return

        result = undo_last(folder)
        lines = [f"↩️ Se devolvieron {result['restored']} archivo(s) a su posición original."]
        if result["errors"]:
            lines.append("\n⚠️ Avisos:")
            for err in result["errors"]:
                lines.append(f"  • {err}")
        self._write_log("\n".join(lines))
        self._refresh_status()


def main() -> None:
    root = tk.Tk()
    OrganizerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
