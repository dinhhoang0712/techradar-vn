"""Generate dependency-free SVG figures from the offline evaluation CSVs."""

import csv
import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)

COLORS = {
    "CORRECT": "#2e8b57",
    "CORRECT_REFUSAL": "#377eb8",
    "PARTIAL": "#e6ab02",
    "INCORRECT": "#d73027",
    "FALSE_ABSTENTION": "#984ea3",
}


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def svg_start(width, height, title, description):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<style>text{font-family:Arial,sans-serif;fill:#222}.small{font-size:12px}.axis{stroke:#555;stroke-width:1}.grid{stroke:#ddd;stroke-width:1}</style>",
        f"<title>{html.escape(title)}</title>",
        f"<desc>{html.escape(description)}</desc>",
        f'<text x="{width / 2:.0f}" y="28" text-anchor="middle" font-size="18" font-weight="bold">{html.escape(title)}</text>',
    ]


def save_svg(filename, elements, width, height):
    elements.append("</svg>")
    (FIGURES / filename).write_text("\n".join(elements), encoding="utf-8")


def outcome_chart():
    rows = read_csv("ANSWER-ASSESSMENT.csv")
    variants = "ABCDEF"
    categories = list(COLORS)
    width, height = 780, 430
    left, top, chart_h = 110, 75, 270
    scale = chart_h / 6
    e = svg_start(
        width,
        height,
        "Rubric outcomes by experimental variant",
        "Counts among six questions per variant; AI-assisted assessment, not human scores.",
    )
    for tick in range(7):
        y = top + chart_h - tick * scale
        e.append(f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="730" y2="{y:.1f}"/>')
        e.append(f'<text class="small" x="{left - 15}" y="{y + 4:.1f}" text-anchor="end">{tick}</text>')
    for idx, variant in enumerate(variants):
        x = left + 45 + idx * 92
        base = top + chart_h
        for category in categories:
            count = sum(
                row["variant"] == variant and row["assessment_result"] == category
                for row in rows
            )
            if count:
                bar_h = count * scale
                base -= bar_h
                e.append(
                    f'<rect x="{x}" y="{base:.1f}" width="48" height="{bar_h:.1f}" '
                    f'fill="{COLORS[category]}"/>'
                )
        e.append(f'<text class="small" x="{x + 24}" y="{top + chart_h + 22}" text-anchor="middle">{variant}</text>')
    e.append(f'<text class="small" x="{left + 310}" y="420" text-anchor="middle">Variant (n=6 questions each)</text>')
    e.append(f'<text class="small" transform="translate(22 {top + chart_h / 2}) rotate(-90)" text-anchor="middle">Observation count</text>')
    legend_x, legend_y = 120, 55
    for i, category in enumerate(categories):
        x = legend_x + i * 128
        e.append(f'<rect x="{x}" y="{legend_y}" width="11" height="11" fill="{COLORS[category]}"/>')
        label = category.replace("_", " ").title()
        e.append(f'<text class="small" x="{x + 15}" y="{legend_y + 10}">{html.escape(label)}</text>')
    save_svg("assessment-outcomes-by-variant.svg", e, width, height)


def latency_token_chart():
    raw_path = ROOT.parent / "live-pilot" / "RAW-PILOT-RESULTS.jsonl"
    with raw_path.open(encoding="utf-8") as stream:
        raw = [json.loads(line) for line in stream]
    assessed = {
        (row["question_id"], row["variant"]): row["assessment_result"]
        for row in read_csv("ANSWER-ASSESSMENT.csv")
    }
    width, height = 850, 490
    left, top, right, bottom = 85, 65, 815, 410
    x_max, y_max = 7500, 55
    e = svg_start(
        width,
        height,
        "Observed token use versus recorded processing stages",
        "36 saved observations. Y is recorded retrieval plus generation stage time; excludes end-to-end RPM waiting and is not production parallel latency.",
    )
    for tick in range(0, 8):
        value = tick * 1000
        x = left + value / x_max * (right - left)
        e.append(f'<line class="grid" x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{bottom}"/>')
        e.append(f'<text class="small" x="{x:.1f}" y="{bottom + 20}" text-anchor="middle">{value}</text>')
    for tick in range(0, 6):
        value = tick * 10
        y = bottom - value / y_max * (bottom - top)
        e.append(f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}"/>')
        e.append(f'<text class="small" x="{left - 10}" y="{y + 4:.1f}" text-anchor="end">{value}</text>')
    for row in raw:
        usage = row.get("usage") or {}
        latency = row.get("latency_seconds") or {}
        result = assessed[(row["question_id"], row["variant"])]
        x = left + usage["total_tokens"] / x_max * (right - left)
        stage = latency.get("retrieval_total", 0) + latency.get("generation", 0)
        y = bottom - min(stage, y_max) / y_max * (bottom - top)
        color = COLORS[result]
        e.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.3" fill="{color}" fill-opacity="0.82"/>')
    e.append(f'<text class="small" x="{(left + right) / 2:.1f}" y="466" text-anchor="middle">Provider-reported total tokens</text>')
    e.append(f'<text class="small" transform="translate(22 {(top + bottom) / 2:.1f}) rotate(-90)" text-anchor="middle">Retrieval + generation stages (seconds)</text>')
    legend_x, legend_y = 105, 440
    for i, (category, color) in enumerate(COLORS.items()):
        x = legend_x + i * 145
        label = category.replace("_", " ").title()
        e.append(f'<circle cx="{x}" cy="{legend_y}" r="5" fill="{color}"/>')
        e.append(f'<text class="small" x="{x + 9}" y="{legend_y + 4}">{html.escape(label)}</text>')
    save_svg("tokens-vs-processing-stages.svg", e, width, height)


def reranker_range_chart():
    rows = read_csv("RETRIEVAL-DIAGNOSTICS.csv")
    width, height = 850, 370
    left, right, top, gap = 220, 810, 85, 40
    x_min, x_max = -11, 1
    e = svg_start(
        width,
        height,
        "Offline replay reranker-logit ranges",
        "Each range spans five article candidate logits for one question in an offline replay; the vertical reference is the raw 0.40 threshold. Not original-run scores.",
    )
    for tick in range(-10, 2, 2):
        x = left + (tick - x_min) / (x_max - x_min) * (right - left)
        e.append(f'<line class="grid" x1="{x:.1f}" y1="{top - 15}" x2="{x:.1f}" y2="{top + gap * 6 - 15}"/>')
        e.append(f'<text class="small" x="{x:.1f}" y="{top + gap * 6 + 5}" text-anchor="middle">{tick}</text>')
    threshold_x = left + (0.4 - x_min) / (x_max - x_min) * (right - left)
    e.append(f'<line x1="{threshold_x:.1f}" y1="{top - 18}" x2="{threshold_x:.1f}" y2="{top + gap * 6 - 15}" stroke="#d73027" stroke-width="2" stroke-dasharray="6 4"/>')
    e.append(f'<text class="small" x="{threshold_x:.1f}" y="{top - 24}" text-anchor="middle" fill="#d73027">threshold 0.40</text>')
    for i, row in enumerate(rows):
        y = top + i * gap
        lo = float(row["offline_replay_reranker_logit_min"])
        hi = float(row["offline_replay_reranker_logit_max"])
        x1 = left + (lo - x_min) / (x_max - x_min) * (right - left)
        x2 = left + (hi - x_min) / (x_max - x_min) * (right - left)
        e.append(f'<text class="small" x="{left - 12}" y="{y + 4}" text-anchor="end">{row["question_id"]}</text>')
        e.append(f'<line x1="{x1:.1f}" y1="{y}" x2="{x2:.1f}" y2="{y}" stroke="#377eb8" stroke-width="6" stroke-linecap="round"/>')
        e.append(f'<circle cx="{x1:.1f}" cy="{y}" r="3" fill="#174a6e"/><circle cx="{x2:.1f}" cy="{y}" r="3" fill="#174a6e"/>')
    e.append(f'<text class="small" x="{(left + right) / 2:.1f}" y="{height - 18}" text-anchor="middle">Raw reranker logit (offline replay only)</text>')
    save_svg("offline-reranker-logit-ranges.svg", e, width, height)


def sql_row_loss_chart():
    row = next(x for x in read_csv("RETRIEVAL-DIAGNOSTICS.csv") if x["question_id"] == "SQL-01")
    before, after = [int(x) for x in row["offline_replay_sql_rows_before_after"].split("/")]
    width, height = 650, 330
    left, top, chart_h = 100, 75, 185
    e = svg_start(
        width,
        height,
        "SQL-01 historical-row loss in retrieval and prompt formatting",
        "Read-only replay returned two SQL rows; reranking retained one and formatting emitted only December, dropping the July row from the prompt.",
    )
    scale = chart_h / 2.5
    for idx, (label, value, color) in enumerate(
        [("SQL rows before rerank", before, "#377eb8"), ("After unified rerank", after, "#e6ab02")]
    ):
        x = 170 + idx * 220
        bar_h = value * scale
        e.append(f'<rect x="{x}" y="{top + chart_h - bar_h:.1f}" width="90" height="{bar_h:.1f}" fill="{color}"/>')
        e.append(f'<text class="small" x="{x + 45}" y="{top + chart_h + 20}" text-anchor="middle">{html.escape(label)}</text>')
        e.append(f'<text x="{x + 45}" y="{top + chart_h - bar_h - 8:.1f}" text-anchor="middle" font-weight="bold">{value}</text>')
    e.append(f'<text x="325" y="310" text-anchor="middle" font-size="13">Prompt line shows Dec 2026 only; July row is omitted.</text>')
    save_svg("sql-01-row-loss.svg", e, width, height)


if __name__ == "__main__":
    outcome_chart()
    latency_token_chart()
    reranker_range_chart()
    sql_row_loss_chart()
    print("Generated four SVG figures from saved pilot/evaluation data.")
