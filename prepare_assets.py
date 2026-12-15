"""One-time asset helper: crop flyer photos and fetch local images."""
from __future__ import annotations

import io
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
IMG = ROOT / "static" / "images"
JS = ROOT / "static" / "js"
IMG.mkdir(parents=True, exist_ok=True)
JS.mkdir(parents=True, exist_ok=True)

FLYER = IMG / "admission-flyer.jpg"

# Approximate crops on the 723x1024 admission flyer
CROPS = {
    "hero-student.jpg": (8, 130, 250, 410),
    "campus-building.jpg": (248, 118, 530, 268),
    "campus-entrance.jpg": (248, 268, 530, 360),
    "campus-front.jpg": (248, 360, 530, 410),
    "event-assembly.jpg": (8, 412, 242, 545),
    "yoga-performance.jpg": (246, 412, 478, 545),
    "certificate-day.jpg": (482, 412, 715, 545),
    "class-photo.jpg": (8, 552, 248, 700),
    "students-group.jpg": (8, 702, 248, 820),
    "award-ceremony.jpg": (8, 822, 200, 930),
    "director.jpg": (210, 830, 360, 960),
    "secretary.jpg": (370, 830, 520, 960),
    "founder.jpg": (530, 830, 680, 960),
    "star-logo.jpg": (8, 8, 120, 120),
}

DOWNLOADS = {
    # Freely licensed Unsplash photos, saved locally so the site never hotlinks.
    "classroom.jpg": "https://images.unsplash.com/photo-1588072432836-e10032774350?auto=format&fit=crop&w=1600&q=80",
    "reading-corner.jpg": "https://images.unsplash.com/photo-1503676260728-1c00da094a0b?auto=format&fit=crop&w=1600&q=80",
    "school-corridor.jpg": "https://images.unsplash.com/photo-1580582932707-520aed937b7b?auto=format&fit=crop&w=1600&q=80",
    "kids-learning.jpg": "https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=1600&q=80",
    "art-class.jpg": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?auto=format&fit=crop&w=1600&q=80",
    "playground.jpg": "https://images.unsplash.com/photo-1567057419565-4349c49d8a04?auto=format&fit=crop&w=1600&q=80",
    "library.jpg": "https://images.unsplash.com/photo-1481627834876-b7833e8f5570?auto=format&fit=crop&w=1600&q=80",
    "teacher-students.jpg": "https://images.unsplash.com/photo-1577896851231-70ef18881754?auto=format&fit=crop&w=1600&q=80",
    "abacus-math.jpg": "https://images.unsplash.com/photo-1509228468518-180dd4864904?auto=format&fit=crop&w=1600&q=80",
    "school-bus.jpg": "https://images.unsplash.com/photo-1544620341-11cb2cd49c40?auto=format&fit=crop&w=1600&q=80",
    "welcome-kids.jpg": "https://images.unsplash.com/photo-1544717297-fa95b6ee9643?auto=format&fit=crop&w=1600&q=80",
    "science-fun.jpg": "https://images.unsplash.com/photo-1567427017947-545c5f8d16ad?auto=format&fit=crop&w=1600&q=80",
    "music-dance.jpg": "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?auto=format&fit=crop&w=1600&q=80",
    "computer-lab.jpg": "https://images.unsplash.com/photo-1588702547919-26089e690ecc?auto=format&fit=crop&w=1600&q=80",
    "warangal-sky.jpg": "https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05?auto=format&fit=crop&w=1600&q=80",
}

THREE_URL = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"


def crop_flyer() -> None:
    flyer = Image.open(FLYER).convert("RGB")
    w, h = flyer.size
    print(f"Flyer {w}x{h}")
    for name, (l, t, r, b) in CROPS.items():
        box = (max(0, l), max(0, t), min(w, r), min(h, b))
        crop = flyer.crop(box)
        if crop.width < 20 or crop.height < 20:
            print("skip tiny", name, box)
            continue
        dest = IMG / name
        crop.save(dest, quality=92)
        print("saved", dest.name, crop.size)


def fetch(url: str, dest: Path, timeout: int = 40) -> bool:
    if dest.exists() and dest.stat().st_size > 2000:
        print("exists", dest.name)
        return True
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (StarkidsSchoolSite/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
        dest.write_bytes(data)
        print("downloaded", dest.name, len(data))
        return True
    except Exception as exc:
        print("FAIL", dest.name, exc)
        return False


def main() -> None:
    crop_flyer()
    for name, url in DOWNLOADS.items():
        fetch(url, IMG / name)
    fetch(THREE_URL, JS / "three.min.js")


if __name__ == "__main__":
    main()
