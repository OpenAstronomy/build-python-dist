"""Verify the artifacts produced by the action's integration-test fixtures."""

import argparse
import tarfile
import zipfile
from pathlib import Path


def verify_dist(dist, package, wheel=False):
    sdists = list(dist.glob("*.tar.gz"))
    wheels = list(dist.glob("*.whl"))
    if len(sdists) != 1 or len(wheels) != int(wheel):
        raise SystemExit(
            f"Expected 1 sdist and {int(wheel)} wheel(s), "
            f"found {len(sdists)} sdist(s) and {len(wheels)} wheel(s)."
        )
    if set(dist.iterdir()) != set(sdists + wheels):
        raise SystemExit("Unexpected files in the distribution directory.")

    module = f"{package}/__init__.py"
    sdist = sdists[0]
    root = sdist.name.removesuffix(".tar.gz")
    if not root.startswith(f"{package}-"):
        raise SystemExit(f"Unexpected source distribution: {sdist.name}")
    with tarfile.open(sdist, "r:gz") as archive:
        if f"{root}/{module}" not in archive.getnames():
            raise SystemExit(f"Missing {module} in {sdist.name}")

    if wheel:
        candidate = wheels[0]
        if not candidate.name.startswith(f"{package}-") or not candidate.name.endswith(
            "-none-any.whl"
        ):
            raise SystemExit(f"Unexpected pure Python wheel: {candidate.name}")
        with zipfile.ZipFile(candidate) as archive:
            if module not in archive.namelist():
                raise SystemExit(f"Missing {module} in {candidate.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package")
    parser.add_argument("--wheel", action="store_true")
    parser.add_argument("--dist-dir", type=Path, default=Path("dist"))
    args = parser.parse_args()
    verify_dist(args.dist_dir, args.package, args.wheel)
