"""Build the SPA and package tracked project files for a field-test release."""

import argparse
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend-web"
OUTPUT_DIR = ROOT / "release-artifacts"
FORBIDDEN_FILES = {
    ".env",
    "config/credentials.json",
    "config/secrets.local.toml",
    "config/secrets.toml",
    "config/token.json",
    "data/unython.db",
}


def repository_files() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
    )
    deleted_result = subprocess.run(
        ["git", "ls-files", "--deleted", "-z"],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
    )
    deleted_files = {
        path for path in deleted_result.stdout.decode().split("\0") if path
    }
    files = [
        path
        for path in result.stdout.decode().split("\0")
        if path and path not in deleted_files
    ]
    included_forbidden = {
        path
        for path in files
        if path in FORBIDDEN_FILES
        or (path.startswith(".env.") and path != ".env.example")
    }
    if included_forbidden:
        raise RuntimeError(
            "Refusing to package local secrets or data: "
            + ", ".join(sorted(included_forbidden))
        )
    return files


def build_frontend() -> None:
    commands = (
        ["npm.cmd ci", "npm.cmd run build"]
        if sys.platform == "win32"
        else ["npm ci", "npm run build"]
    )
    for command in commands:
        subprocess.run(command, cwd=FRONTEND, check=True, shell=True)

    if not (FRONTEND / "dist" / "index.html").is_file():
        raise RuntimeError("Frontend build did not produce frontend-web/dist/index.html.")


def create_archive(version: str) -> Path:
    files = repository_files()
    build_frontend()

    OUTPUT_DIR.mkdir(exist_ok=True)
    output = OUTPUT_DIR / f"unython-{version}.zip"
    with tempfile.NamedTemporaryFile(
        prefix="unython-release-", suffix=".zip", dir=OUTPUT_DIR, delete=False
    ) as temporary:
        temporary_path = Path(temporary.name)

    try:
        with zipfile.ZipFile(
            temporary_path, "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for relative in files:
                source = ROOT / Path(relative)
                if not source.is_file():
                    raise RuntimeError(f"Repository file is missing: {relative}")
                archive.write(
                    source,
                    f"Unython/{Path(relative).as_posix()}",
                )

            for source in (FRONTEND / "dist").rglob("*"):
                if source.is_file():
                    relative = source.relative_to(ROOT).as_posix()
                    archive.write(source, f"Unython/{relative}")

        temporary_path.replace(output)
    finally:
        temporary_path.unlink(missing_ok=True)

    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="Release version, for example 0.1.0-beta.2")
    args = parser.parse_args()

    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?", args.version):
        parser.error("version must look like 0.1.0-beta.2 (without a leading v)")

    try:
        output = create_archive(args.version)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Release packaging failed: {exc}", file=sys.stderr)
        return 1

    print(f"Release archive created: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
