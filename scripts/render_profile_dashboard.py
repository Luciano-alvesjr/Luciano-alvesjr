"""Render a compact, self-hosted dashboard from the existing contribution chart."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from html import escape

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "profile-3d-contrib" / "profile-night-view.svg"
OUTPUT = ROOT / "assets" / "activity-dashboard.svg"
NS = "{http://www.w3.org/2000/svg}"
COLORS = ["#58A6FF", "#66D8C0", "#A4B6FF", "#D7A96F", "#90A4BA"]
LABELS = {
    "Commit": "Commits",
    "PullReq": "Pull requests",
    "Repo": "Repositórios",
    "Issue": "Issues",
    "Review": "Reviews",
}

def load_metrics():
    root = ET.parse(SOURCE).getroot()
    texts = list(root.iter(NS + "text"))
    values, total, period = {}, None, None
    for i, node in enumerate(texts):
        label = (node.text or "").strip()
        title = node.find(NS + "title")
        if label in LABELS and title is not None:
            values[label] = int(title.text)
        if label == "contributions" and i:
            total = int((texts[i - 1].text or "").strip())
        if re.fullmatch(r"\d{4}-\d{2}-\d{2} / \d{4}-\d{2}-\d{2}", label):
            period = label.replace(" / ", "  –  ")
    if total is None or period is None or set(values) != set(LABELS):
        raise ValueError("Contribution chart format changed; dashboard not overwritten.")
    # The language wedges in the existing chart carry actual commit counts.
    languages = []
    for node in root.iter(NS + "path"):
        title = node.find(NS + "title")
        match = re.fullmatch(r"(.+?) (\d+)", (title.text or "").strip()) if title is not None else None
        if match:
            languages.append((match.group(1), int(match.group(2))))
    if sum(count for _, count in languages) != values["Commit"]:
        languages = []
    languages.sort(key=lambda item: -item[1])
    if len(languages) > 4:
        languages = languages[:3] + [("Outras", sum(n for _, n in languages[3:]))]
    languages = [("Outras" if name.lower() == "other" else name, n) for name, n in languages]
    return total, period, values, languages

def render(total, period, values, languages):
    def text(x, y, value, size=15, fill="#B3C1D1", weight=400, anchor="start"):
        return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'
    def rect(x, y, w, h, color, r=5):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'
    def panel(x, w):
        return f'<rect x="{x}" y="72" width="{w}" height="224" rx="12" fill="#111C2C" stroke="#2C3B50"/>'
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="322" viewBox="0 0 920 322" role="img" aria-labelledby="title desc">',
        '<title id="title">Atividade no GitHub</title>',
        f'<desc id="desc">{total} contribuições; período {escape(period)}. Distribuição por tipo e linguagem nos commits.</desc>',
        '<rect x="0.5" y="0.5" width="919" height="321" rx="15" fill="#0B1220" stroke="#2C3B50"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
        text(28, 35, "Atividade no GitHub", 23, "#F0F6FC", 700),
        text(892, 35, period, 13, "#A7B6C9", anchor="end"),
        text(28, 55, "Contribuições registradas no período", 13, "#8498AE"),
        panel(24, 218), panel(254, 378), panel(644, 252),
        text(42, 103, "TOTAL", 12, "#66D8C0", 700),
        text(42, 175, total, 60, "#F0F6FC", 700),
        text(42, 203, "contribuições", 17, "#AAB9CD"),
        text(42, 267, "Histórico do GitHub", 13, "#8498AE"),
        text(270, 103, "Por tipo", 17, "#F0F6FC", 700),
        text(660, 103, "Linguagens nos commits", 15, "#F0F6FC", 700),
    ]
    max_value = max(1, *values.values())
    for i, (key, label) in enumerate(LABELS.items()):
        y = 122 + i * 34
        value = values[key]
        parts += [text(270, y + 13, label, 13), rect(373, y + 2, 205, 12, "#233247"),
                  rect(373, y + 2, round(205 * value / max_value, 1), 12, COLORS[i]),
                  text(616, y + 13, value, 14, "#F0F6FC", 700, "end")]
    if languages:
        total_commits = sum(n for _, n in languages)
        x = 660
        if total_commits:
            for i, (_, n) in enumerate(languages):
                width = 220 * n / total_commits
                parts.append(rect(round(x, 1), 120, round(width, 1), 11, COLORS[i], 2))
                x += width
        for i, (name, n) in enumerate(languages):
            y = 153 + i * 29
            label = name if len(name) <= 20 else name[:19] + "…"
            parts += [rect(660, y, 9, 9, COLORS[i], 2),
                      text(677, y + 9, label, 13),
                      text(880, y + 9, n, 14, "#F0F6FC", 700, "end")]
        parts.append(text(660, 267, "Contagem de commits", 12, "#8498AE"))
    else:
        parts += [text(660, 145, "Sem dados disponíveis", 14), text(660, 166, "neste relatório.", 14)]
    parts += ["</g>", "</svg>"]
    return "\n".join(parts) + "\n"

if __name__ == "__main__":
    rendered = render(*load_metrics())
    ET.fromstring(rendered)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(rendered, encoding="utf-8")
