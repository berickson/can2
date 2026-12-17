"""Download openly licensed can datasets from Roboflow Universe (YOLO format) for real-image box / brand data.

    python detector/data/get_roboflow.py [--out ~/can_data/real/roboflow]

Needs a Roboflow API key in ~/can_data/.roboflow_key (never printed or committed).
Only projects whose license the API reports as CC BY 4.0 are downloaded; ATTRIBUTION.csv records
project, version, license and URL for each. Each dataset is unpacked into its own directory.
"""
import argparse
import csv
import io
import json
import urllib.request
import zipfile
from pathlib import Path

# project, what it is useful for
PROJECTS = [
    ("nandine-mrpzn/coke-classification-rbzab", "coke vs diet coke cans (brand)"),
    ("shreya-sarpal/coke-product-detection", "coke / diet coke / coke zero + other drinks"),
    ("chohui/coke_can", "coke cans, 2k images"),
    ("personal-g5mzf/soda-can-object-detection", "coke / pepsi / sprite cans"),
    ("new-workspace-ihwlk/coke-cans", "cans + bottles (bottles as negatives)"),
    ("cyberwarriorstemcamp/soda-can-qr4c4", "generic soda cans"),
    ("yuki-takai/coke-can", "coke cans"),
    ("robot-arm-9em8h/soda-can-1", "soda cans for a robot arm"),
]
ALLOWED = {"CC BY 4.0", "Public Domain", "CC0 1.0"}


def get(url):
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path.home() / "can_data/real/roboflow"))
    ap.add_argument("--key-file", default=str(Path.home() / "can_data/.roboflow_key"))
    a = ap.parse_args()
    key = Path(a.key_file).read_text().strip()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rows = []
    for proj, why in PROJECTS:
        info = json.loads(get(f"https://api.roboflow.com/{proj}?api_key={key}"))
        p = info.get("project", {})
        lic = p.get("license")
        vers = sorted(int(v["id"].split("/")[-1]) for v in info.get("versions", []))
        if lic not in ALLOWED or not vers:
            print("skip", proj, lic, vers)
            continue
        ver = vers[-1]
        dest = out / proj.replace("/", "__")
        if not (dest / "data.yaml").exists():
            exp = json.loads(get(f"https://api.roboflow.com/{proj}/{ver}/yolov8?api_key={key}"))
            link = exp.get("export", {}).get("link")
            if not link:
                print("no export link", proj, str(exp)[:200].replace(key, "<key>"))
                continue
            dest.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(io.BytesIO(get(link))) as z:
                for m in z.namelist():  # refuse path traversal
                    if m.startswith("/") or ".." in Path(m).parts:
                        raise RuntimeError(f"bad path in zip: {m}")
                z.extractall(dest)
        n = sum(1 for _ in dest.rglob("*.jpg")) + sum(1 for _ in dest.rglob("*.png"))
        print(f"{proj} v{ver}  {lic}  {n} images  -> {dest.name}")
        rows.append({"project": proj, "version": ver, "license": lic, "images": n, "use": why,
                     "classes": ";".join((p.get("classes") or {}).keys()),
                     "url": f"https://universe.roboflow.com/{proj}"})
    with open(out / "ATTRIBUTION.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
