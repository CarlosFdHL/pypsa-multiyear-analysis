"""Entry point of the download. All settings come from sync_config.yaml (run sync.bat or ./sync.sh)."""

from multiyear_analysis.config import load_sync_config
from multiyear_analysis.io.index import build_index
from multiyear_analysis.sync.changed_files import changed_files
from multiyear_analysis.sync.remote_listing import list_remote_files
from multiyear_analysis.sync.transfer import download


def main():
    cfg = load_sync_config()
    local = cfg["local_data_dir"]
    local.mkdir(parents=True, exist_ok=True)

    print(f"Listing {cfg['host']}:{cfg['remote_data_dir']} (runs: {cfg['runs']})")
    remote = list_remote_files(cfg["host"], cfg["remote_data_dir"], cfg["runs"])
    todo = changed_files(remote, local)
    print(f"{len(remote)} files on Sophia, {len(todo)} new or changed")

    if todo:
        n_files = download(cfg["host"], cfg["remote_data_dir"], todo, local)
        print(f"Downloaded {n_files} files")

    index = build_index(local)
    print(f"index.csv: {len(index)} networks")


if __name__ == "__main__":
    main()
