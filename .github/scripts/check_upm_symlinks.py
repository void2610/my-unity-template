#!/usr/bin/env python3
"""UPM パッケージ（package.json を持つフォルダ）の下のシンボリックリンクを検出する。

UPM の git パッケージの中のファイルがシンボリックリンクだと、取り込み先で
本体が落ちて .meta だけが残り、警告が出る。そのため、package.json を持つ
フォルダ（その下を含む）に入っている git mode 120000 のファイルがあれば
失敗させる。パッケージの外のシンボリックリンクは対象にしない。
"""

import subprocess
import sys


def git_ls_files(*args):
    out = subprocess.run(
        ["git", "ls-files", "-z", *args],
        check=True,
        stdout=subprocess.PIPE,
    ).stdout
    return [entry for entry in out.decode("utf-8", "surrogateescape").split("\0") if entry]


def main():
    # package.json を持つフォルダの一覧。ルートのパッケージは "" で表す。
    package_dirs = []
    for path in git_ls_files():
        if path == "package.json" or path.endswith("/package.json"):
            package_dirs.append(path[: -len("package.json")].rstrip("/"))

    offenders = []
    for entry in git_ls_files("-s"):
        # 形式: "<mode> <object> <stage>\t<path>"
        meta, _, path = entry.partition("\t")
        if meta.split(" ", 1)[0] != "120000":
            continue
        for package_dir in package_dirs:
            if package_dir == "" or path == package_dir or path.startswith(package_dir + "/"):
                offenders.append(path)
                break

    if offenders:
        print("UPM パッケージの中にシンボリックリンクがあります:")
        for path in offenders:
            print(f"  {path}")
        print("実ファイルに置き換えてください（取り込み先で本体が落ち、.meta だけが残ります）。")
        return 1

    print(f"OK: UPM パッケージ（{len(package_dirs)} 件）の中にシンボリックリンクはありません。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
