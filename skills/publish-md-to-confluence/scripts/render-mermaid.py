"""Draw a Markdown file's Mermaid blocks as PNGs, because Confluence shows only their source.

Usage: python render-mermaid.py INPUT.md OUTPUT_DIR

Writes a copy of the file and its diagram-N.png images to OUTPUT_DIR; publish that
copy. Needs `npx`, which downloads mermaid-cli on the first run.
"""

import re
import subprocess
import sys
from pathlib import Path

_MERMAID_BLOCK = re.compile(
    r"^[ \t]*```mermaid[ \t]*\n(.*?)^[ \t]*```[ \t]*$", re.MULTILINE | re.DOTALL
)


def main() -> None:
    """Replace each block with an image of its diagram."""
    if len(sys.argv) != 3:
        sys.exit("usage: render-mermaid.py INPUT.md OUTPUT_DIR")
    source, folder = Path(sys.argv[1]), Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    count = 0

    def draw(block: re.Match[str]) -> str:
        nonlocal count
        name = f"diagram-{count}"
        count += 1
        diagram = folder / f"{name}.mmd"
        diagram.write_text(block.group(1), encoding="utf-8")
        # White background and 2x scale keep the labels readable on the page.
        subprocess.run(
            ["npx", "-y", "@mermaid-js/mermaid-cli", "-i", diagram]
            + ["-o", folder / f"{name}.png", "-b", "white", "-s", "2"],
            check=True,
        )
        return f"![{name}]({name}.png)"

    text = _MERMAID_BLOCK.sub(draw, source.read_text(encoding="utf-8"))
    (folder / source.name).write_text(text, encoding="utf-8")
    print(f"drew {count} diagrams, wrote {folder / source.name}")


if __name__ == "__main__":
    main()
