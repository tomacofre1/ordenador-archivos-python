"""Lógica principal del Ordenador Automático de Archivos."""

from __future__ import annotations

import argparse
import json
import shutil
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

CATEGORIES: dict[str, tuple[str, ...]] = {
    "Imágenes": (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp", ".ico", ".heic"),
    "Documentos": (".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx", ".csv", ".ppt", ".pptx", ".md"),
    "Videos": (".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm"),
    "Música": (".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"),
    "Comprimidos": (".zip", ".rar", ".7z", ".tar", ".gz"),
    "Instaladores": (".exe", ".msi", ".msix", ".bat"),
    "Código": (".py", ".pyw", ".js", ".ts", ".html", ".css", ".json", ".sql"),
}

OTHER_CATEGORY = "Otros"
HISTORY_FILENAME = ".ordenador_historial.json"
IGNORED_EXTENSIONS = {".lnk", ".url", ".tmp", ".crdownload", ".part"}
IGNORED_NAMES = {"desktop.ini", "thumbs.db", ".ds_store", HISTORY_FILENAME}

_EXT_TO_CATEGORY: dict[str, str] = {
    ext: category for category, extensions in CATEGORIES.items() for ext in extensions
}


@dataclass(frozen=True)
class PlannedMove:
    """Representa un movimiento planeado de un archivo hacia su carpeta destino."""

    source: Path
    destination: Path
    category: str


def classify_file(path: Path) -> str:
    """Devuelve la categoría correspondiente según la extensión del archivo."""
    return _EXT_TO_CATEGORY.get(path.suffix.lower(), OTHER_CATEGORY)


def should_ignore(path: Path) -> bool:
    """Indica si un elemento debe omitirse por seguridad o por no ser un archivo regular."""
    if path.is_symlink() or not path.is_file():
        return True
    name_lower = path.name.lower()
    if name_lower.startswith(".") or name_lower in IGNORED_NAMES:
        return True
    if path.suffix.lower() in IGNORED_EXTENSIONS:
        return True
    return False


def unique_destination(dest: Path, reserved: set[Path] | None = None) -> Path:
    """Genera una ruta única añadiendo (1), (2), etc. si el destino ya existe."""
    taken = reserved if reserved is not None else set()
    if not dest.exists() and dest not in taken:
        return dest

    counter = 1
    while True:
        candidate = dest.with_name(f"{dest.stem} ({counter}){dest.suffix}")
        if not candidate.exists() and candidate not in taken:
            return candidate
        counter += 1


def plan_organization(target_dir: Path) -> list[PlannedMove]:
    """Calcula qué archivos se moverían en target_dir sin modificar nada en disco."""
    target_dir = Path(target_dir)
    if not target_dir.is_dir():
        raise FileNotFoundError(f"La carpeta no existe: {target_dir}")

    moves: list[PlannedMove] = []
    reserved: set[Path] = set()

    for item in sorted(target_dir.iterdir(), key=lambda p: p.name.lower()):
        if should_ignore(item):
            continue
        category = classify_file(item)
        raw_dest = target_dir / category / item.name
        dest = unique_destination(raw_dest, reserved)
        reserved.add(dest)
        moves.append(PlannedMove(source=item, destination=dest, category=category))

    return moves


def _history_path(target_dir: Path) -> Path:
    return Path(target_dir) / HISTORY_FILENAME


def _load_history(target_dir: Path) -> list[list[dict[str, str]]]:
    hist_file = _history_path(target_dir)
    if not hist_file.exists():
        return []
    try:
        data = json.loads(hist_file.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def _save_history(target_dir: Path, batches: list[list[dict[str, str]]]) -> None:
    hist_file = _history_path(target_dir)
    if not batches:
        hist_file.unlink(missing_ok=True)
        return
    hist_file.write_text(json.dumps(batches, ensure_ascii=False, indent=2), encoding="utf-8")


def history_count(target_dir: Path) -> int:
    """Devuelve cuántos ordenamientos guardados se pueden deshacer en target_dir."""
    return len(_load_history(target_dir))


def apply_organization(target_dir: Path) -> dict[str, object]:
    """Ejecuta el ordenamiento en target_dir y guarda historial para poder deshacer."""
    target_dir = Path(target_dir)
    moves = plan_organization(target_dir)
    if not moves:
        return {"moved": 0, "by_category": {}, "errors": []}

    batch: list[dict[str, str]] = []
    by_category: Counter[str] = Counter()
    errors: list[str] = []

    for move in moves:
        try:
            move.destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(move.source), str(move.destination))
            batch.append({"from": str(move.source), "to": str(move.destination), "category": move.category})
            by_category[move.category] += 1
        except OSError as exc:
            errors.append(f"{move.source.name}: {exc}")

    if batch:
        batches = _load_history(target_dir)
        batches.append(batch)
        _save_history(target_dir, batches)

    return {"moved": len(batch), "by_category": dict(by_category), "errors": errors}


def undo_last(target_dir: Path) -> dict[str, object]:
    """Revierte el último ordenamiento registrado en target_dir."""
    target_dir = Path(target_dir)
    batches = _load_history(target_dir)
    if not batches:
        return {"restored": 0, "errors": [], "empty": True}

    last_batch = batches.pop()
    restored = 0
    errors: list[str] = []
    touched_dirs: set[Path] = set()
    remaining_items: list[dict[str, str]] = []

    for entry in reversed(last_batch):
        src = Path(entry["to"])
        orig = Path(entry["from"])
        if not src.exists():
            errors.append(f"No se encontró: {src.name}")
            continue
        try:
            dest = unique_destination(orig)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
            touched_dirs.add(src.parent)
            restored += 1
        except OSError as exc:
            errors.append(f"{src.name}: {exc}")
            remaining_items.append(entry)

    # Limpia carpetas de categoría que quedaron vacías tras deshacer
    for folder in touched_dirs:
        if folder != target_dir and folder.is_dir():
            try:
                folder.rmdir()
            except OSError:
                pass

    if remaining_items:
        batches.append(list(reversed(remaining_items)))
    _save_history(target_dir, batches)

    return {"restored": restored, "errors": errors, "empty": False}


def detect_default_folders() -> dict[str, Path]:
    """Detecta las carpetas estándar de Descargas y Escritorio del usuario en Windows."""
    home = Path.home()
    downloads = home / "Downloads"
    desktop_candidates = [
        home / "OneDrive" / "Escritorio",
        home / "OneDrive" / "Desktop",
        home / "Desktop",
        home / "Escritorio",
    ]
    desktop = next((p for p in desktop_candidates if p.is_dir()), home)
    return {
        "Descargas": downloads if downloads.is_dir() else home,
        "Escritorio": desktop,
    }


def main() -> None:
    """Permite usar el ordenador también desde la consola."""
    parser = argparse.ArgumentParser(description="Ordena archivos de una carpeta por categoría.")
    parser.add_argument("--carpeta", type=Path, default=detect_default_folders()["Descargas"], help="Carpeta a ordenar")
    parser.add_argument("--simular", action="store_true", help="Muestra qué se movería sin hacer cambios")
    parser.add_argument("--deshacer", action="store_true", help="Revierte el último ordenamiento")
    args = parser.parse_args()

    if args.deshacer:
        result = undo_last(args.carpeta)
        if result["empty"]:
            print("No hay ningún ordenamiento previo para deshacer.")
        else:
            print(f"Archivos devueltos: {result['restored']}")
            for err in result["errors"]:
                print(f"Error: {err}")
        return

    if args.simular:
        moves = plan_organization(args.carpeta)
        if not moves:
            print("La carpeta ya está ordenada (no hay archivos sueltos para mover).")
            return
        print(f"Vista previa en {args.carpeta} ({len(moves)} archivos):")
        for m in moves:
            print(f"  {m.source.name}  ->  {m.category}/")
        return

    result = apply_organization(args.carpeta)
    print(f"Archivos ordenados: {result['moved']}")
    for cat, count in result["by_category"].items():
        print(f"  {cat}: {count}")
    for err in result["errors"]:
        print(f"Error: {err}")


if __name__ == "__main__":
    main()
