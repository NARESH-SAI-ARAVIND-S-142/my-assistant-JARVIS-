"""
JARVIS File Operations — Open files/folders, list directories, find files.
Uses xdg-open (Linux standard) to open files with the default application.
"""

import os
import subprocess


def open_file(path: str) -> str:
    """Open a file or folder with the system default application."""
    if not path or not path.strip():
        return "No file path provided, sir."

    path = os.path.expanduser(path.strip())

    if not os.path.exists(path):
        return f"Path '{path}' not found, sir."

    try:
        subprocess.Popen(
            ["xdg-open", path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        name = os.path.basename(path) or path
        kind = "folder" if os.path.isdir(path) else "file"
        return f"Opening {kind} '{name}', sir."
    except FileNotFoundError:
        return "xdg-open is not available, sir."
    except Exception as e:
        print(f"[FILE_OPS] ✗ Error opening file: {e}")
        return f"Couldn't open '{path}', sir."


def list_directory(path: str = "~") -> str:
    """List the contents of a directory."""
    if not path or not path.strip():
        path = "~"

    path = os.path.expanduser(path.strip())

    if not os.path.exists(path):
        return f"Directory '{path}' not found, sir."

    if not os.path.isdir(path):
        return f"'{path}' is a file, not a directory, sir."

    try:
        entries = os.listdir(path)
    except PermissionError:
        return f"Permission denied to read '{path}', sir."
    except Exception as e:
        print(f"[FILE_OPS] ✗ Error listing directory: {e}")
        return f"Couldn't list '{path}', sir."

    if not entries:
        name = os.path.basename(path) or path
        return f"Directory '{name}' is empty, sir."

    dirs = [e for e in entries if os.path.isdir(os.path.join(path, e)) and not e.startswith(".")]
    files = [e for e in entries if os.path.isfile(os.path.join(path, e)) and not e.startswith(".")]

    total = len(dirs) + len(files)
    name = os.path.basename(path) or path

    parts = [f"'{name}' has {total} item{'s' if total != 1 else ''}:"]

    if dirs:
        sample_dirs = dirs[:4]
        dirs_str = ", ".join(sample_dirs)
        if len(dirs) > 4:
            dirs_str += f" and {len(dirs) - 4} more"
        parts.append(f"{len(dirs)} folder{'s' if len(dirs) != 1 else ''}: {dirs_str}")

    if files:
        sample_files = files[:4]
        files_str = ", ".join(sample_files)
        if len(files) > 4:
            files_str += f" and {len(files) - 4} more"
        parts.append(f"{len(files)} file{'s' if len(files) != 1 else ''}: {files_str}")

    return ". ".join(parts)


def find_file(filename: str, search_path: str = "~") -> str:
    """
    Search for a file by name in the given directory tree.
    Returns the path(s) found or a not-found message.
    """
    if not filename or not filename.strip():
        return "No filename to search for, sir."

    filename = filename.strip()
    search_path = os.path.expanduser(search_path.strip() if search_path else "~")

    if not os.path.isdir(search_path):
        search_path = os.path.expanduser("~")

    try:
        result = subprocess.run(
            ["find", search_path, "-maxdepth", "5", "-iname", f"*{filename}*", "-not", "-path", "*/.*"],
            capture_output=True, text=True, timeout=10
        )
        found = [line.strip() for line in result.stdout.strip().split("\n") if line.strip()]

        if not found:
            return f"Couldn't find '{filename}' in {search_path}, sir."

        if len(found) == 1:
            return f"Found it: {found[0]}"

        # Show up to 5 results
        shown = found[:5]
        reply = f"Found {len(found)} matches: " + ", ".join(shown)
        if len(found) > 5:
            reply += f" and {len(found) - 5} more"
        return reply

    except subprocess.TimeoutExpired:
        return "File search took too long, sir."
    except Exception as e:
        print(f"[FILE_OPS] ✗ Find error: {e}")
        return f"Search failed, sir."


def open_found_file(filename: str, search_path: str = "~") -> str:
    """Find a file and open it if found."""
    if not filename or not filename.strip():
        return "No filename specified, sir."

    filename = filename.strip()
    search_path = os.path.expanduser(search_path.strip() if search_path else "~")

    try:
        result = subprocess.run(
            ["find", search_path, "-maxdepth", "5", "-iname", f"*{filename}*", "-not", "-path", "*/.*"],
            capture_output=True, text=True, timeout=10
        )
        found = [line.strip() for line in result.stdout.strip().split("\n") if line.strip()]

        if not found:
            return f"Couldn't find '{filename}', sir."

        # Open the first match
        path = found[0]
        subprocess.Popen(
            ["xdg-open", path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        return f"Found and opening '{os.path.basename(path)}' from {os.path.dirname(path)}"

    except subprocess.TimeoutExpired:
        return "Search took too long, sir."
    except Exception as e:
        print(f"[FILE_OPS] ✗ Error: {e}")
        return "Failed to find and open that file, sir."


def get_home_contents() -> str:
    """Shortcut: list home directory contents."""
    return list_directory("~")


if __name__ == "__main__":
    print("Testing JARVIS File Operations...")
    print(list_directory("~"))
    print(find_file("final.pdf"))
