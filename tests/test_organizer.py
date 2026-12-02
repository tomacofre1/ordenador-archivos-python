"""Pruebas unitarias para organizer.py."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from organizer import (
    HISTORY_FILENAME,
    apply_organization,
    classify_file,
    history_count,
    plan_organization,
    undo_last,
)


class OrganizerTests(unittest.TestCase):
    """Verifica clasificación, vista previa, colisiones y deshacer."""

    def test_classify_extensions_case_insensitive(self) -> None:
        self.assertEqual(classify_file(Path("foto.PNG")), "Imágenes")
        self.assertEqual(classify_file(Path("tarea.Pdf")), "Documentos")
        self.assertEqual(classify_file(Path("clip.mp4")), "Videos")
        self.assertEqual(classify_file(Path("tema.mp3")), "Música")
        self.assertEqual(classify_file(Path("archivo.zip")), "Comprimidos")
        self.assertEqual(classify_file(Path("setup.exe")), "Instaladores")
        self.assertEqual(classify_file(Path("script.py")), "Código")
        self.assertEqual(classify_file(Path("desconocido.xyz")), "Otros")

    def test_ignores_folders_shortcuts_and_hidden_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Subcarpeta").mkdir()
            (root / "Acceso directo.lnk").write_text("shortcut", encoding="utf-8")
            (root / "desktop.ini").write_text("sys", encoding="utf-8")
            (root / ".oculto.txt").write_text("hidden", encoding="utf-8")
            (root / "nota.txt").write_text("hola", encoding="utf-8")

            moves = plan_organization(root)
            self.assertEqual(len(moves), 1)
            self.assertEqual(moves[0].source.name, "nota.txt")
            self.assertEqual(moves[0].category, "Documentos")
            # La vista previa no debe mover nada todavía
            self.assertTrue((root / "nota.txt").exists())

    def test_collision_renames_safely_and_undo_restores(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            images_dir = root / "Imágenes"
            images_dir.mkdir()
            (images_dir / "foto.png").write_text("existente", encoding="utf-8")
            (root / "foto.png").write_text("nueva", encoding="utf-8")
            (root / "resumen.pdf").write_text("pdf", encoding="utf-8")

            res = apply_organization(root)
            self.assertEqual(res["moved"], 2)
            self.assertEqual(res["errors"], [])
            self.assertEqual((images_dir / "foto.png").read_text(encoding="utf-8"), "existente")
            self.assertEqual((images_dir / "foto (1).png").read_text(encoding="utf-8"), "nueva")
            self.assertTrue((root / "Documentos" / "resumen.pdf").exists())
            self.assertEqual(history_count(root), 1)

            undo = undo_last(root)
            self.assertFalse(undo["empty"])
            self.assertEqual(undo["restored"], 2)
            self.assertEqual((root / "foto.png").read_text(encoding="utf-8"), "nueva")
            self.assertTrue((root / "resumen.pdf").exists())
            self.assertFalse((root / "Documentos").exists())
            self.assertFalse((root / HISTORY_FILENAME).exists())
            self.assertEqual(history_count(root), 0)


if __name__ == "__main__":
    unittest.main()
