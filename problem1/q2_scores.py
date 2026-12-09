"""Q2: fetch student test scores from an API, compute the average, draw a bar chart.

No public student-score API exists, so by default this starts a tiny local API
(Python's built-in http.server) serving data/students.json. Point --url at any
endpoint returning [{"name": ..., "score": ...}, ...] to use a real one.
Run:  python q2_scores.py            (local sample API)
      python q2_scores.py --url https://example.com/scores
"""
import argparse
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from statistics import mean

import matplotlib

matplotlib.use("Agg")  # render to file, no GUI window needed
import matplotlib.pyplot as plt
import requests

HERE = Path(__file__).parent


def start_sample_api():
    """Serve data/ on a free localhost port and return the scores URL."""
    handler = partial(SimpleHTTPRequestHandler, directory=str(HERE / "data"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}/students.json"


def clean_scores(records):
    """Keep records with a name and a numeric score in 0-100; report the rest."""
    good = []
    for r in records:
        score = r.get("score")
        valid = (
            isinstance(r.get("name"), str) and r["name"].strip()
            and isinstance(score, (int, float)) and not isinstance(score, bool)
            and 0 <= score <= 100
        )
        if valid:
            good.append((r["name"].strip(), float(score)))
        else:
            print(f"  skipped invalid record: {r}")
    return good


def draw_chart(scores, avg, out_path):
    names = [n for n, _ in scores]
    values = [s for _, s in scores]
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=150)
    ax.bar(names, values, color="#257de0", width=0.6)
    ax.axhline(avg, color="#191919", linewidth=1.5, linestyle="--")
    ax.set_xlim(-0.6, len(names) + 1.1)  # empty room on the right for the average label
    ax.text(len(names) - 0.3, avg, f"Average\n{avg:.1f}", va="center", color="#191919",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 2})
    ax.set_ylim(0, 100)
    ax.set_ylabel("Score (out of 100)", color="#666666")
    ax.set_title("Test scores by student", loc="left", fontsize=14, color="#191919")
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors="#666666", length=0)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", help="scores endpoint; defaults to the local sample API")
    ap.add_argument("--out", default=str(HERE / "scores_chart.png"))
    args = ap.parse_args()

    url = args.url or start_sample_api()
    print(f"GET {url}")
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    scores = clean_scores(resp.json())
    if not scores:
        raise SystemExit("No valid scores in the response.")

    avg = mean(s for _, s in scores)
    print(f"{len(scores)} valid scores, average = {avg:.2f}")
    top = max(scores, key=lambda x: x[1])
    low = min(scores, key=lambda x: x[1])
    print(f"Highest: {top[0]} ({top[1]:.0f})   Lowest: {low[0]} ({low[1]:.0f})")
    draw_chart(scores, avg, args.out)
    print(f"Chart saved to {args.out}")


if __name__ == "__main__":
    main()
