from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


@dataclass
class SeedSnapshot:
    state_id: str
    seed_x: float
    seed_y: float
    zoom: float
    lens: str
    timestamp: str


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_rows(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_rows(path: Path, rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


def drift(prev: Dict[str, Any], cur: SeedSnapshot) -> Dict[str, float]:
    dx = float(cur.seed_x) - float(prev.get("seed_x", 0.0))
    dy = float(cur.seed_y) - float(prev.get("seed_y", 0.0))
    dz = float(cur.zoom) - float(prev.get("zoom", 0.0))
    norm = math.sqrt(dx * dx + dy * dy + dz * dz)
    return {"dx": round(dx, 6), "dy": round(dy, 6), "dzoom": round(dz, 6), "drift_norm": round(norm, 6)}


def append_snapshot(path: Path, snap: SeedSnapshot) -> Dict[str, Any]:
    rows = load_rows(path)
    last = rows[-1] if rows else None
    rows.append(asdict(snap))
    save_rows(path, rows)
    out: Dict[str, Any] = {"count": len(rows), "snapshot": asdict(snap), "drift": None}
    if isinstance(last, dict):
        out["drift"] = drift(last, snap)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Derived Seedcube timeline engine")
    parser.add_argument("--db", default="seedcube_timeline.json")
    parser.add_argument("--state-id", default="seed-1")
    parser.add_argument("--x", type=float, required=True)
    parser.add_argument("--y", type=float, required=True)
    parser.add_argument("--zoom", type=float, default=1.0)
    parser.add_argument("--lens", default="default")
    args = parser.parse_args()

    snap = SeedSnapshot(
        state_id=args.state_id,
        seed_x=args.x,
        seed_y=args.y,
        zoom=args.zoom,
        lens=args.lens,
        timestamp=utc_now(),
    )
    result = append_snapshot(Path(args.db), snap)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
