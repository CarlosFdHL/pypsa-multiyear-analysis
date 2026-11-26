"""List the files of the remote data folder with their size and modification time."""

import subprocess


def remote_command(remote_data_dir, runs):
    starts = "." if runs == "all" else " ".join(f"'{r}'" for r in runs)
    return f"cd {remote_data_dir} && find {starts} -type f -printf '%p\\t%s\\t%T@\\n'"


def parse_listing(text):
    """{relative path: (size, mtime)} from the output of find -printf '%p\\t%s\\t%T@\\n'."""
    files = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        path, size, mtime = line.rsplit("\t", 2)
        path = path[2:] if path.startswith("./") else path
        files[path] = (int(size), float(mtime))
    return files


def list_remote_files(host, remote_data_dir, runs):
    result = subprocess.run(["ssh", host, remote_command(remote_data_dir, runs)],
                            capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Listing remote files failed:\n{result.stderr}")
    return parse_listing(result.stdout)
