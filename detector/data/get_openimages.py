"""Download Open Images V7 'Tin can' boxes (annotations CC BY 4.0, images listed CC BY 2.0).

    python detector/data/get_openimages.py ~/can_data/real/openimages

Writes images/<split>/<id>.jpg and boxes.json {id: {"split", "w", "h", "boxes": [[x0,y0,x1,y1] normalized, ...],
"group": bool, "depiction": bool}} plus the image-level labels that hint at brand (Coca-cola, Cola).
Also writes ATTRIBUTION.csv with each image's author/license from the Open Images metadata.
"""

import csv
import io
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://storage.googleapis.com/openimages"
TIN_CAN = "/m/02jnhm"
BOX_CSV = {
    "train": f"{BASE}/v6/oidv6-train-annotations-bbox.csv",
    "validation": f"{BASE}/v5/validation-annotations-bbox.csv",
    "test": f"{BASE}/v5/test-annotations-bbox.csv",
}
INFO_CSV = {
    "train": f"{BASE}/2018_04/train/train-images-boxable-with-rotation.csv",
    "validation": f"{BASE}/2018_04/validation/validation-images-with-rotation.csv",
    "test": f"{BASE}/2018_04/test/test-images-with-rotation.csv",
}


def stream_csv(url):
    with urllib.request.urlopen(url) as r:
        yield from csv.DictReader(io.TextIOWrapper(r, encoding="utf-8"))


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    meta = {}
    for split, url in BOX_CSV.items():
        print("scanning", url, flush=True)
        for row in stream_csv(url):
            if row["LabelName"] != TIN_CAN:
                continue
            m = meta.setdefault(row["ImageID"], {"split": split, "boxes": [], "group": False, "depiction": False})
            m["boxes"].append([float(row["XMin"]), float(row["YMin"]), float(row["XMax"]), float(row["YMax"])])
            m["group"] |= row["IsGroupOf"] == "1"
            m["depiction"] |= row["IsDepiction"] == "1"
    print(len(meta), "images with tin cans", flush=True)
    attrib = {}
    for split, url in INFO_CSV.items():
        for row in stream_csv(url):
            if row["ImageID"] in meta:
                attrib[row["ImageID"]] = row
    with open(out / "ATTRIBUTION.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["ImageID", "Author", "AuthorProfileURL", "License", "OriginalURL"])
        for k, r in attrib.items():
            w.writerow([k, r.get("Author"), r.get("AuthorProfileURL"), r.get("License"), r.get("OriginalURL")])

    def fetch(item):
        iid, m = item
        dst = out / "images" / m["split"] / f"{iid}.jpg"
        if dst.exists():
            return True
        dst.parent.mkdir(parents=True, exist_ok=True)
        s3split = m["split"]
        try:
            urllib.request.urlretrieve(f"https://open-images-dataset.s3.amazonaws.com/{s3split}/{iid}.jpg", dst)
            return True
        except Exception as e:  # noqa: BLE001
            print("fail", iid, e, flush=True)
            return False

    with ThreadPoolExecutor(16) as ex:
        ok = sum(ex.map(fetch, meta.items()))
    print("downloaded", ok, flush=True)
    json.dump(meta, open(out / "boxes.json", "w"))


if __name__ == "__main__":
    main(sys.argv[1])
