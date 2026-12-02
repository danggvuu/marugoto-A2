"""Download and validate the offline KanjiVG stroke snapshot for A2.2.

Normal execution is offline: it validates the checked-in JSON snapshot and
regenerates the browser JavaScript from it.  Network access is deliberately
limited to an explicit ``--refresh`` invocation.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "data/reference/kanji_characters_a2_2.json"
SNAPSHOT = ROOT / "data/reference/kanji_strokes_a2_2.json"
JAVASCRIPT = ROOT / "assets/data/kanjivg_a2_2_data.js"

SOURCE = "KanjiVG"
SOURCE_URL = "https://raw.githubusercontent.com/KanjiVG/kanjivg/master/kanji/{hex5}.svg"
FALLBACK_URL = "https://cdn.jsdelivr.net/gh/KanjiVG/kanjivg/kanji/{hex5}.svg"
LICENSE = "CC BY-SA 3.0"
LICENSE_URL = "https://creativecommons.org/licenses/by-sa/3.0/"
USER_AGENT = "Mozilla/5.0"
MAX_WORKERS = 8
RETRIES = 3


def load_reference(root=ROOT):
    """Read the dictionary snapshot used for the stroke-count comparison."""
    reference = json.loads((Path(root) / REFERENCE.relative_to(ROOT)).read_text(encoding="utf-8"))
    characters = reference.get("characters")
    if not isinstance(characters, dict) or not characters:
        raise ValueError("Dictionary reference must contain Kanji characters")
    for char, item in characters.items():
        if len(char) != 1 or not isinstance(item.get("stroke_count"), int) or item["stroke_count"] < 1:
            raise ValueError(f"Invalid reference entry: {char!r}")
    return reference


def load_snapshot(root=ROOT):
    """Load and validate the checked-in KanjiVG snapshot without network access."""
    snapshot_path = Path(root) / SNAPSHOT.relative_to(ROOT)
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    characters = snapshot.get("characters")
    if not isinstance(characters, dict):
        raise ValueError("KanjiVG snapshot has no characters object")
    for char, item in characters.items():
        paths = item.get("paths")
        numbers = item.get("numbers")
        if not isinstance(paths, list) or not isinstance(numbers, list):
            raise ValueError(f"Invalid KanjiVG snapshot entry: {char}")
        if len(paths) != len(numbers):
            raise ValueError(f"{char}: path/number count mismatch ({len(paths)} != {len(numbers)})")
    return snapshot


def _url(char, template):
    return template.format(hex5=f"{ord(char):05x}")


def _download(url):
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=30) as response:
        return response.read()


def _fetch_svg(char):
    """Fetch one SVG, retrying both official endpoints before giving up."""
    urls = (_url(char, SOURCE_URL), _url(char, FALLBACK_URL))
    errors = []
    for attempt in range(1, RETRIES + 1):
        for url in urls:
            try:
                return _download(url), url
            except (HTTPError, URLError, TimeoutError, OSError) as error:
                errors.append(f"{url}: {error}")
        if attempt < RETRIES:
            time.sleep(0.5 * attempt)
    raise RuntimeError(f"Unable to download {char}: {'; '.join(errors)}")


def _local_name(tag):
    return tag.rsplit("}", 1)[-1]


def _group_with_id(root, marker):
    for element in root.iter():
        if marker in element.attrib.get("id", ""):
            return element
    raise ValueError(f"KanjiVG SVG is missing the {marker} group")


def parse_svg(svg_bytes, char):
    """Extract the ordered path data and stroke-number attributes verbatim."""
    try:
        root = ElementTree.fromstring(svg_bytes)
    except ElementTree.ParseError as error:
        raise ValueError(f"Invalid KanjiVG SVG for {char}: {error}") from error

    paths_group = _group_with_id(root, "StrokePaths")
    paths = []
    for element in paths_group.iter():
        if _local_name(element.tag) == "path":
            path = element.attrib.get("d")
            if path is None:
                raise ValueError(f"{char}: KanjiVG path has no d attribute")
            paths.append(path)

    numbers_group = _group_with_id(root, "StrokeNumbers")
    numbers = []
    for element in numbers_group.iter():
        if _local_name(element.tag) == "text":
            transform = element.attrib.get("transform")
            if transform is None or element.text is None:
                raise ValueError(f"{char}: incomplete KanjiVG stroke number")
            numbers.append({"text": element.text, "transform": transform})

    if not paths:
        raise ValueError(f"{char}: KanjiVG SVG has no stroke paths")
    if len(numbers) != len(paths):
        raise ValueError(f"{char}: path/number count mismatch ({len(paths)} != {len(numbers)})")
    return {"paths": paths, "numbers": numbers}


def _fetch_character(char, expected_strokes):
    svg, source_url = _fetch_svg(char)
    item = parse_svg(svg, char)
    mismatch = None
    if len(item["paths"]) != expected_strokes:
        mismatch = f"{char}: KanjiVG has {len(item['paths'])} paths, reference has {expected_strokes}"
    return char, item, source_url, mismatch


def _snapshot_payload(characters):
    return {
        "source": SOURCE,
        "sourceUrl": SOURCE_URL,
        "license": LICENSE,
        "licenseUrl": LICENSE_URL,
        "characters": characters,
    }


def write_javascript(characters, root=ROOT):
    """Write the exact characters object used by the offline browser player."""
    javascript = (
        "/* KanjiVG stroke paths and stroke numbers; CC BY-SA 3.0. */\n"
        "window.A2_2_KANJI_STROKES = "
        + json.dumps(characters, ensure_ascii=False, indent=2)
        + ";\n"
    )
    path = Path(root) / JAVASCRIPT.relative_to(ROOT)
    path.write_text(javascript, encoding="utf-8")


def refresh_snapshot(root=ROOT, missing_only=False):
    """Download all reference characters, validate them, then write both outputs."""
    reference = load_reference(root)
    expected = reference["characters"]
    cached = load_snapshot(root)["characters"] if missing_only else {}
    results = {char: item for char, item in cached.items()
               if char in expected and len(item["paths"]) == expected[char]["stroke_count"]}
    mismatches = []
    errors = []

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            executor.submit(_fetch_character, char, item["stroke_count"]): char
            for char, item in expected.items() if char not in results
        }
        for future in as_completed(futures):
            char = futures[future]
            try:
                result_char, item, _source_url, mismatch = future.result()
                results[result_char] = item
                if mismatch:
                    mismatches.append(mismatch)
            except Exception as error:  # report every failed source, not only the first
                errors.append(f"{char}: {error}")

    if errors or mismatches:
        details = errors + mismatches
        raise RuntimeError("KanjiVG refresh failed:\n" + "\n".join(sorted(details)))

    characters = {char: results[char] for char in expected}
    payload = _snapshot_payload(characters)
    snapshot_path = Path(root) / SNAPSHOT.relative_to(ROOT)
    snapshot_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_javascript(characters, root)
    print(f"Saved {len(characters)} KanjiVG characters; path-count mismatches: 0")


def validate_snapshot(root=ROOT):
    """Validate the offline snapshot and return all path-count mismatches."""
    reference = load_reference(root)["characters"]
    snapshot = load_snapshot(root)["characters"]
    missing = set(reference) - set(snapshot)
    extra = set(snapshot) - set(reference)
    if missing or extra:
        parts = []
        if missing:
            parts.append("missing: " + "".join(sorted(missing)))
        if extra:
            parts.append("extra: " + "".join(sorted(extra)))
        raise ValueError("KanjiVG snapshot character mismatch (" + "; ".join(parts) + ")")
    mismatches = [
        f"{char}: KanjiVG has {len(snapshot[char]['paths'])} paths, reference has {reference[char]['stroke_count']}"
        for char in reference
        if len(snapshot[char]["paths"]) != reference[char]["stroke_count"]
    ]
    if mismatches:
        raise ValueError("KanjiVG snapshot path-count mismatch:\n" + "\n".join(mismatches))
    return mismatches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="download official KanjiVG SVGs and replace the checked-in snapshot",
    )
    parser.add_argument("--missing-only", action="store_true", help="reuse existing strokes and download only missing characters")
    args = parser.parse_args()
    if args.refresh:
        refresh_snapshot(missing_only=args.missing_only)
    else:
        snapshot = load_snapshot()
        validate_snapshot()
        write_javascript(snapshot["characters"])
        print(f"Validated {len(snapshot['characters'])} offline KanjiVG characters; path-count mismatches: 0")


if __name__ == "__main__":
    main()
