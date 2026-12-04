"""Check the profile, shared documents and local link targets offline."""
import re
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).resolve().parents[1]
required = ["README", "CONTRIBUTING", "CODE_OF_CONDUCT", "GOVERNANCE",
            "SUPPORT", "SECURITY", "profile/README", "docs/ACCESSIBILITY",
            "docs/LICENSING", "docs/REPOSITORY_STANDARDS"]
errors = []
for name in required:
    path = root / (name + ".md")
    text = path.read_text(encoding="utf-8")
    levels = [len(h) for h in re.findall(r"^(#+) ", text, re.M)]
    if levels.count(1) != 1 or any(b > a + 1 for a, b in zip([0] + levels, levels)):
        errors.append(f"{name}: check heading hierarchy")
    for link in re.findall(r'\]\(([^)]+)\)|(?:href|src)="([^"]+)"', text):
        url = urlsplit(link[0] or link[1])
        if url.scheme == "mailto":
            continue
        if url.netloc:
            if url.scheme != "https":
                errors.append(f"{name}: use HTTPS for {url.netloc}")
            prefix = {"github.com": "/xezom-labs/.github/blob/main/",
                      "raw.githubusercontent.com": "/xezom-labs/.github/main/"}.get(url.netloc)
            if not prefix or not url.path.startswith(prefix):
                continue
            target = root / url.path[len(prefix):]
        else:
            target = path.parent / url.path if url.path else path
        if root not in target.resolve().parents or not target.is_file():
            errors.append(f"{name}: invalid target {url.path}")
    for tag in re.findall(r'<img\b[^>]*>', text, re.I):
        if not re.search(r'\balt="[^"]+"', tag):
            errors.append(f"{name}: name the linked image")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Checked {len(required)} documents.")
