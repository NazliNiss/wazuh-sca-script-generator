#!/usr/bin/env python3
"""Render terminal-style PNG screenshots for README."""

from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    raise SystemExit("pillow required: python -m pip install pillow")

OUT = Path(__file__).parent / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)

BG = (30, 30, 30)
FG = (220, 220, 220)
GREEN = (80, 200, 120)
CYAN = (100, 180, 255)
YELLOW = (230, 200, 80)
PROMPT = (120, 200, 120)


def load_font(size: int):
    for name in ("consola.ttf", "cour.ttf", "CascadiaMono.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render_terminal(lines, out_path: Path, title: str = "PowerShell"):
    font = load_font(16)
    line_h = 22
    pad = 20
    width = 920
    height = pad * 2 + line_h * len(lines) + 28

    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, width, 28), fill=(45, 45, 45))
    draw.ellipse((12, 10, 22, 20), fill=(255, 95, 86))
    draw.ellipse((30, 10, 40, 20), fill=(255, 189, 46))
    draw.ellipse((48, 10, 58, 20), fill=(39, 201, 63))
    draw.text((70, 6), title, fill=(180, 180, 180), font=load_font(14))

    y = pad + 28
    for text, color in lines:
        draw.text((pad, y), text, fill=color, font=font)
        y += line_h

    img.save(out_path)
    print(f"Saved {out_path}")


def main():
    executor_lines = [
        (r"$ python compliance_script_executor.py --max-scripts 3", PROMPT),
        ("", FG),
        ("CSV file: compliance_analysis_detailed.csv", FG),
        ("Detected OS: Windows", FG),
        ("", FG),
        ("Compliance Script Executor starting...", CYAN),
        ("Mode: DRY RUN", YELLOW),
        ("CSV loaded: 609 scripts found", GREEN),
        ("269 compatible scripts for Windows", GREEN),
        ("Running first 3 scripts", FG),
        ("", FG),
        ("DRY RUN - Check 36500: Enforce password history...", FG),
        ("DRY RUN - Check 36501: Maximum password age...", FG),
        ("DRY RUN - Check 36502: Minimum password age...", FG),
        ("", FG),
        ("EXECUTION SUMMARY:", CYAN),
        ("  Total scripts: 3", FG),
        ("  Successful (exit code 0): 3", GREEN),
        ("  Errors: 0", GREEN),
        ("  Dry run: 3", YELLOW),
    ]
    render_terminal(
        executor_lines,
        OUT / "executor-dry-run.png",
        "compliance_script_executor.py",
    )

    pipeline_lines = [
        (r"$ python main.py", PROMPT),
        ("", FG),
        ("Processing URL: cis_win2025.yml", FG),
        ("Processing URL: cis_rhel10_linux.yml", FG),
        ("Processing URL: cis_debian12.yml", FG),
        ("", FG),
        ("Pre-generated dataset (outputs/):", CYAN),
        ("  Windows (PowerShell): 269 scripts", GREEN),
        ("  Linux (Bash):         340 scripts", GREEN),
        ("  Total:                609 scripts", GREEN),
        ("", FG),
        ("Frameworks: PCI DSS, GDPR, ISO 27001, SOC 2, HIPAA", YELLOW),
    ]
    render_terminal(
        pipeline_lines,
        OUT / "sca-fetch.png",
        "main.py - SCA fetch",
    )


if __name__ == "__main__":
    main()
