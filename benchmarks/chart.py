"""Render a compact, dependency-free SVG from the reported measurements."""
import argparse
from html import escape
import json
from pathlib import Path


def render(folder):
    rows = json.loads((folder / "summary.json").read_text(encoding="utf8"))
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf8"))
    names = list(dict.fromkeys(r["scenario"] for r in rows))
    series = ("sequential", "full")
    by_key = {(r["scenario"], r["mode"]):r for r in rows}
    ceiling = max([1]+[r["p50"] or 0 for r in rows if r["mode"] in series])
    title = "Live vision" if manifest["live"] else "Simulated inference"
    height = 210 + 60*len(names)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" viewBox="0 0 960 {height}">',
           f'<title>{title} with synthetic speech. Median latency and task success by scenario.</title>',
           '<rect width="100%" height="100%" fill="#0c1520" rx="18"/>',
           '<g font-family="Segoe UI, sans-serif" fill="#ecf2f7">']
    def text(x,y,label,size=14,color="#e5edf6",weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(label))}</text>')
    text(34,38,f"{title.upper()}   /   SYNTHETIC SPEECH   /   {manifest['delay']} MS CONFIGURED DELAY",13,"#71ded9",600)
    text(34,78,"Time to first correct action",29,weight=600)
    text(34,111,"Scenario",14,"#96acbf")
    text(183,111,"Sequential",14,"#b1b5fa",600)
    text(298,111,"Full",14,"#4de6c4",600)
    text(696,111,"Median",14,"#96acbf")
    text(833,111,"Success",14,"#96acbf")
    for i, name in enumerate(names):
        y = 128 + i*60
        svg.append(f'<path d="M34 {y} H925" stroke="#233748"/>')
        text(34,y+34,name.capitalize(),16)
        for j,mode in enumerate(series):
            row = by_key.get((name, mode))
            if not row:
                continue
            p50 = row["p50"]
            color = ("#b1b5fa", "#4de6c4")[j]
            top = y+11+j*21
            if p50 is not None:
                width = round(485 * p50 / ceiling, 2)
                svg.append(f'<rect x="183" y="{top}" width="{width}" height="12" rx="3" fill="{color}"/>')
            text(696,top+11,"—" if p50 is None else f"{p50:.1f} ms",14,color)
            text(833,top+11,f"{round(row['success_rate']*row['n'])} / {row['n']}",14,color)
    text(34,height-45,"Medians include successful timed attempts without wrong actions. Success counts include all attempts.",14,"#aac2d4")
    text(34,height-22,"Generated challenge frames and a synthetic speech endpoint. No operating system input or microphone timing.",14,"#aac2d4")
    svg.extend(["</g>", "</svg>"])
    (folder/"latency.svg").write_text("\n".join(svg), encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=Path(__file__).parent/"results")
    render(parser.parse_args().folder)
