"""Output helpers shared by the logo scripts."""
import re
from pathlib import Path

HERE = Path(__file__).parent


def save(project, name, text):
    out = HERE / "dist" / project / name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text if text.endswith("\n") else text + "\n")


def add_title(svg, title):
    return re.sub(r"(<svg[^>]*>)", rf"\1<title>{title}</title>", svg, count=1)


def social_card(project, wordmark, tagline, detail, height=170):
    """A 1280x640 page: screenshot it to get social-card.png."""
    page = (HERE / "social.html").read_text()
    mark = re.sub(r"<title>.*?</title>", "", wordmark).strip()
    for key, value in {"MARK": mark, "TAGLINE": tagline, "DETAIL": detail, "HEIGHT": str(height)}.items():
        page = page.replace("{{" + key + "}}", value)
    save(project, "social.html", page)
