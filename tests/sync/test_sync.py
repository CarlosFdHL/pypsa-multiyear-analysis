import os
import stat
import sys

import pytest

from multiyear_analysis.sync.changed_files import changed_files
from multiyear_analysis.sync.remote_listing import parse_listing, remote_command


def test_parse_listing():
    text = "./run/scen/meta.json\t120\t1700000000.5\nrun/scen/design/summary.csv\t80\t1700000001.0\n"
    assert parse_listing(text) == {"run/scen/meta.json": (120, 1700000000.5),
                                   "run/scen/design/summary.csv": (80, 1700000001.0)}


def test_remote_command_selects_runs():
    assert "find . -type f" in remote_command("~/data", "all")
    assert "find 'a' 'b' -type f" in remote_command("~/data", ["a", "b"])


def test_changed_files(tmp_path):
    (tmp_path / "run").mkdir()
    same = tmp_path / "run" / "same.csv"
    same.write_text("abc")
    os.utime(same, (1000, 1000))
    older = tmp_path / "run" / "older.csv"
    older.write_text("abc")
    os.utime(older, (1000, 1000))
    remote = {"run/same.csv": (3, 1000.4), "run/older.csv": (3, 2000.0), "run/new.csv": (5, 1000.0)}
    assert changed_files(remote, tmp_path) == ["run/new.csv", "run/older.csv"]


@pytest.mark.skipif(sys.platform == "win32", reason="the fake ssh is a shell script (Linux/macOS only)")
def test_download_with_fake_ssh(tmp_path, monkeypatch):
    """Full sync against a local folder, with an 'ssh' that runs the command locally."""
    from multiyear_analysis.sync.remote_listing import list_remote_files
    from multiyear_analysis.sync.transfer import download

    remote = tmp_path / "remote"
    (remote / "run" / "scen" / "design").mkdir(parents=True)
    (remote / "run" / "scen" / "meta.json").write_text("{}")
    (remote / "run" / "scen" / "design" / "summary.csv").write_text("a,b\n1,2\n")

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake_ssh = bin_dir / "ssh"
    fake_ssh.write_text('#!/bin/sh\nshift\nexec bash -c "$*"\n')
    fake_ssh.chmod(fake_ssh.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")

    local = tmp_path / "local"
    local.mkdir()
    files = list_remote_files("host", str(remote), "all")
    todo = changed_files(files, local)
    assert sorted(todo) == ["run/scen/design/summary.csv", "run/scen/meta.json"]
    assert download("host", str(remote), todo, local) == 2
    assert (local / "run" / "scen" / "design" / "summary.csv").read_text() == "a,b\n1,2\n"
    assert changed_files(list_remote_files("host", str(remote), ["run"]), local) == []
