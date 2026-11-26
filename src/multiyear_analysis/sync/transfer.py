"""Download a list of files in one ssh connection, streamed as a tar archive."""

import subprocess
import tarfile
import threading
from pathlib import PurePosixPath

# Python >= 3.12 (and recent patch releases) refuse unsafe archive entries with filter="data"
EXTRACT_FILTER = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}


def _send_file_list(stream, paths):
    try:
        stream.write("".join(f"{p}\n" for p in paths).encode())
    finally:
        stream.close()


def _is_safe(member):
    path = PurePosixPath(member.name)
    return member.isfile() and not path.is_absolute() and ".." not in path.parts


def download(host, remote_data_dir, paths, local_data_dir):
    """Copy `paths` (relative to remote_data_dir) into local_data_dir, keeping modification times."""
    cmd = ["ssh", host, f"cd {remote_data_dir} && tar cf - -T -"]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    sender = threading.Thread(target=_send_file_list, args=(proc.stdin, paths))
    sender.start()

    extracted = 0
    with tarfile.open(fileobj=proc.stdout, mode="r|") as archive:
        for member in archive:
            if not _is_safe(member):
                print(f"  [WARNING] skipped unexpected archive entry: {member.name}")
                continue
            archive.extract(member, local_data_dir, set_attrs=True, **EXTRACT_FILTER)
            extracted += 1
            print(f"  {member.name}")

    sender.join()
    if proc.wait() != 0:
        raise RuntimeError(f"Download failed:\n{proc.stderr.read().decode(errors='replace')}")
    return extracted
