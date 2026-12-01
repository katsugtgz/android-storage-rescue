from __future__ import annotations

import os
import shutil
import stat
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
PS1_PATH = REPO_ROOT / "scripts" / "trim-cache.ps1"
SH_PATH = REPO_ROOT / "scripts" / "trim-cache.sh"
README_PATH = REPO_ROOT / "README.md"


def test_scripts_never_contain_destructive_commands() -> None:
    forbidden = ("pm clear", "rm -rf", "/sdcard/DCIM", "/sdcard/Documents", "msgstore")
    for script in (PS1_PATH, SH_PATH):
        assert script.exists(), f"Missing {script}"
        text = script.read_text(encoding="utf-8")
        for bad in forbidden:
            assert bad not in text, f"Forbidden token {bad!r} found in {script.name}"


def test_readme_documents_three_paths_and_verified_upstream_repos() -> None:
    assert README_PATH.exists()
    readme = README_PATH.read_text(encoding="utf-8")
    required_urls = [
        "https://github.com/bmx666/android-appcachecleaner",
        "https://github.com/qarmin/czkawka",
        "https://github.com/RikkaApps/Shizuku",
        "https://github.com/MuntashirAkon/AppManager",
        "https://github.com/samolego/Canta",
        "https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation",
    ]
    for url in required_urls:
        assert url in readme, f"Missing upstream URL: {url}"
    assert "\u2014" not in readme, "Em dash found in README.md"
    assert "pm trim-caches" in readme


def _write_fake_adb(bin_dir: Path, *, mode: str = "connected") -> Path:
    log_file = bin_dir / "adb_calls.log"
    if os.name == "nt":
        # Create fake adb.cmd for Windows pwsh testing
        adb_cmd = bin_dir / "adb.cmd"
        adb_cmd.write_text(
            f"""@echo off
echo %*>> "{log_file}"
if "%1"=="devices" (
    echo List of devices attached
    if "{mode}"=="connected" (
        echo emulator-5554	device
    )
    exit /b 0
)
if "%1"=="shell" (
    if "%2"=="df" (
        if exist "{bin_dir}\\trimmed.flag" (
            echo Filesystem      Size  Used Avail Use%% Mounted on
            echo /dev/dm-5       128G   40G   88G  31%% /data
        ) else (
            echo Filesystem      Size  Used Avail Use%% Mounted on
            echo /dev/dm-5       128G  126G    2G  99%% /data
        )
        exit /b 0
    )
    if "%2"=="pm" (
        if "%3"=="trim-caches" (
            echo trimmed > "{bin_dir}\\trimmed.flag"
            echo Success
            exit /b 0
        )
    )
)
exit /b 0
""",
            encoding="utf-8",
        )
    return log_file


@pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh not installed")
def test_trim_cache_ps1_dry_run_and_execute_with_mock_adb(tmp_path: Path) -> None:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log_file = _write_fake_adb(bin_dir, mode="connected")

    env = os.environ.copy()
    env["PATH"] = f"{bin_dir}{os.pathsep}{env.get('PATH', '')}"

    # 1. Default dry-run must NOT call pm trim-caches
    dry = subprocess.run(
        ["pwsh", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(PS1_PATH)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert dry.returncode == 0, dry.stderr
    assert "DRY-RUN" in dry.stdout.upper()
    assert "99%" in dry.stdout
    calls_dry = log_file.read_text(encoding="utf-8")
    assert "trim-caches" not in calls_dry

    # 2. -Execute must call pm trim-caches and report after usage
    exe = subprocess.run(
        ["pwsh", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(PS1_PATH), "-Execute"],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert exe.returncode == 0, exe.stderr
    assert "99%" in exe.stdout
    assert "31%" in exe.stdout
    calls_exe = log_file.read_text(encoding="utf-8")
    assert "pm trim-caches 999999999999" in calls_exe


@pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh not installed")
def test_trim_cache_ps1_exits_nonzero_when_no_device(tmp_path: Path) -> None:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    _write_fake_adb(bin_dir, mode="none")

    env = os.environ.copy()
    env["PATH"] = f"{bin_dir}{os.pathsep}{env.get('PATH', '')}"
    res = subprocess.run(
        ["pwsh", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(PS1_PATH)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert res.returncode != 0
    assert "no authorized adb device" in (res.stdout + res.stderr).lower()


def _find_real_bash() -> str | None:
    candidates = [
        r"C:\Program Files\Git\bin\bash.exe",
        r"C:\Program Files (x86)\Git\bin\bash.exe",
        shutil.which("bash"),
    ]
    for cand in candidates:
        if not cand or not Path(cand).exists():
            continue
        if cand.lower().endswith(r"\system32\bash.exe"):
            continue
        return cand
    return None


def test_trim_cache_sh_syntax_and_dry_run_guards(tmp_path: Path) -> None:
    raw = SH_PATH.read_bytes()
    assert b"\r\n" not in raw, "trim-cache.sh must use LF line endings"
    text = raw.decode("utf-8")
    assert text.startswith("#!/usr/bin/env bash")
    assert "set -euo pipefail" in text
    assert 'EXECUTE="0"' in text
    assert "--execute" in text
    assert "pm trim-caches" in text

    bash_bin = _find_real_bash()
    if bash_bin:
        syntax = subprocess.run([bash_bin, "-n", str(SH_PATH)], capture_output=True, text=True, check=False)
        assert syntax.returncode == 0, syntax.stderr

        # End-to-end mock adb test under bash
        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        log_file = bin_dir / "adb_calls.log"
        fake_adb = bin_dir / "adb"
        fake_adb.write_text(
            f"""#!/usr/bin/env bash
echo "$@" >> "{log_file.as_posix()}"
if [[ "${{1:-}}" == "devices" ]]; then
  echo "List of devices attached"
  echo "emulator-5554\tdevice"
  exit 0
fi
if [[ "${{1:-}}" == "shell" && "${{2:-}}" == "df" ]]; then
  if [[ -f "{bin_dir.as_posix()}/trimmed.flag" ]]; then
    echo "/dev/dm-5 128G 40G 88G 31% /data"
  else
    echo "/dev/dm-5 128G 126G 2G 99% /data"
  fi
  exit 0
fi
if [[ "${{1:-}}" == "shell" && "${{2:-}}" == "pm" && "${{3:-}}" == "trim-caches" ]]; then
  touch "{bin_dir.as_posix()}/trimmed.flag"
  echo "Success"
  exit 0
fi
exit 0
""",
            encoding="utf-8",
            newline="\n",
        )
        fake_adb.chmod(fake_adb.stat().st_mode | stat.S_IEXEC)

        env = os.environ.copy()
        env["PATH"] = f"{bin_dir.as_posix()}:{env.get('PATH', '')}"

        dry = subprocess.run([bash_bin, SH_PATH.as_posix()], capture_output=True, text=True, env=env, check=False)
        assert dry.returncode == 0, dry.stderr
        assert "DRY-RUN" in dry.stdout.upper()
        assert "99%" in dry.stdout
        assert "trim-caches" not in log_file.read_text(encoding="utf-8")

        exe = subprocess.run([bash_bin, SH_PATH.as_posix(), "--execute"], capture_output=True, text=True, env=env, check=False)
        assert exe.returncode == 0, exe.stderr
        assert "99%" in exe.stdout
        assert "31%" in exe.stdout
        assert "pm trim-caches 999999999999" in log_file.read_text(encoding="utf-8")
