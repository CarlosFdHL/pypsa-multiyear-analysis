"""Select the remote files that are missing or different locally."""

from pathlib import Path


def changed_files(remote_files, local_data_dir, mtime_tolerance=1.0):
    """Remote paths whose local copy is missing, has another size or is older."""
    local_data_dir = Path(local_data_dir)
    todo = []
    for path, (size, mtime) in sorted(remote_files.items()):
        local = local_data_dir / path
        if not local.exists():
            todo.append(path)
            continue
        stat = local.stat()
        if stat.st_size != size or stat.st_mtime < mtime - mtime_tolerance:
            todo.append(path)
    return todo
