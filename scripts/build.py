"""Generate the eagle review status images: a stepper per review state and a progress bar per
step and time left. Run: python3 scripts/build.py svg"""
import pathlib
import sys

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "svg")
OUT.mkdir(parents=True, exist_ok=True)

COLOR = {
    "done": "#1a7f37",
    "now": "#0969da",
    "todo": "#818b98",
    "attention": "#bc4c00",
    "aside": "#8250df",
}
HEIGHT = 24
FONT = '600 12px ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif'
CSS = (
    f".l{{font:{FONT};fill:#24292f}}.d{{fill:#57606a}}"
    "@media (prefers-color-scheme:dark){.l{fill:#f0f6fc}.d{fill:#8d96a0}}"
)


def text_width(s):
    """Rough pixel width of s at 12px, good enough to size chips without a font engine."""
    total = 0.0
    for ch in s:
        if ch in " .,:;'!|()·":
            total += 3.6
        elif ch.isupper() or ch in "mw":
            total += 8.4
        elif ch.isdigit():
            total += 7.0
        else:
            total += 6.6
    return total


def document(width, label, inner):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{HEIGHT}" '
        f'viewBox="0 0 {width} {HEIGHT}" role="img" aria-label="{label}">'
        f"<style>{CSS}</style>{inner}</svg>\n"
    )


def eagle(x):
    return f'<text x="{x}" y="19" font-size="18">🦅</text>', 24


def chip(x, label, state):
    width = round(text_width(label) + 20)
    dash = ' stroke-dasharray="4 2"' if state == "todo" else ""
    fill = COLOR[state] + "1a" if state != "todo" else "none"
    shape = (
        f'<rect x="{x + 1}" y="3" width="{width - 2}" height="{HEIGHT - 6}" rx="9" '
        f'fill="{fill}" stroke="{COLOR[state]}" stroke-width="1.5"{dash}/>'
        f'<text x="{x + width / 2:.1f}" y="16.2" text-anchor="middle" class="l">{label}</text>'
    )
    return shape, width


def chevron(x):
    return (
        f'<path d="M{x + 4} 8l4 4l-4 4" fill="none" stroke="{COLOR["todo"]}" '
        'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
    ), 12


def stepper(name, chips):
    parts, x = [], 0
    piece, w = eagle(x)
    parts.append(piece)
    x += w + 4
    for i, (label, state) in enumerate(chips):
        if i:
            piece, w = chevron(x)
            parts.append(piece)
            x += w
        piece, w = chip(x, label, state)
        parts.append(piece)
        x += w + 2
    label = "eagle review: " + ", ".join(label for label, _ in chips)
    (OUT / f"{name}.svg").write_text(document(x + 1, label, "".join(parts)))


STEP_NAMES = ["checking the build", "reviewing", "verifying findings", "posting"]
MINUTES_LEFT = [45, 40, 35, 30, 25, 20, 15, 10, 5, 3, 1]
BAR_W, BAR_GAP, BAR_H = 28, 3, 6


def progress(name, step, when):
    y = (HEIGHT - BAR_H) / 2
    parts = [
        "<style>.p{animation:p 1.4s ease-in-out infinite alternate}"
        "@keyframes p{from{opacity:.35}to{opacity:1}}"
        "@media (prefers-reduced-motion:reduce){.p{animation:none}}</style>"
    ]
    x = 0
    for i in range(1, len(STEP_NAMES) + 1):
        if i < step:
            parts.append(f'<rect x="{x}" y="{y}" width="{BAR_W}" height="{BAR_H}" rx="3" fill="{COLOR["done"]}"/>')
        elif i == step:
            parts.append(f'<rect class="p" x="{x}" y="{y}" width="{BAR_W}" height="{BAR_H}" rx="3" fill="{COLOR["now"]}"/>')
        else:
            parts.append(
                f'<rect x="{x + 0.5}" y="{y + 0.5}" width="{BAR_W - 1}" height="{BAR_H - 1}" rx="2.5" '
                f'fill="none" stroke="{COLOR["todo"]}"/>'
            )
        x += BAR_W + BAR_GAP
    x += 6
    label = f"Step {step} of {len(STEP_NAMES)} · {STEP_NAMES[step - 1]}"
    parts.append(f'<text x="{x}" y="16.2" class="l">{label}<tspan class="d">  ·  {when}</tspan></text>')
    width = round(x + text_width(f"{label}  ·  {when}") + 8)
    (OUT / f"{name}.svg").write_text(document(width, f"{label}, {when}", "".join(parts)))


START = ("Start", "done")
stepper("reviewing", [START, ("Reviewing", "now"), ("Verdict", "todo")])
stepper("approved", [START, ("Reviewed", "done"), ("Approved", "done")])
for n in range(1, 10):
    stepper(f"address-{n}", [START, ("Reviewed", "done"), (f"{n} to address", "attention")])
stepper("address-9plus", [START, ("Reviewed", "done"), ("9+ to address", "attention")])
stepper("commented", [START, ("Reviewed", "done"), ("Commented", "attention")])
stepper("head-moved", [START, ("Head moved", "aside"), ("Next pass", "todo")])
stepper("merged-first", [START, ("Merged first", "aside")])
stepper("closed-first", [START, ("Closed first", "aside")])
stepper("skipped", [START, ("Skipped", "aside")])

progress("progress-1-10-20", 1, "back in 10-20 min")
progress("progress-1-30-45", 1, "back in 30-45 min")
for step in range(2, len(STEP_NAMES) + 1):
    for minutes in MINUTES_LEFT:
        progress(f"progress-{step}-{minutes}", step, f"~{minutes} min left")

(OUT / "eagle.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" role="img" '
    'aria-label="eagle"><text x="12" y="19" font-size="18" text-anchor="middle">🦅</text></svg>\n'
)
print(len(list(OUT.glob("*.svg"))), "images in", OUT)
