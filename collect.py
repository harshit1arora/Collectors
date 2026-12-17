"""Build a public status index from official RSS and Atom endpoints."""
from concurrent.futures import ThreadPoolExecutor
import json
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from pathlib import Path

AGENT = "HyperprobeProspector/2.0"


def read(url):
    with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=12) as response:
        return response.read(4000000)


def check(source):
    name, domain, url = source
    try:
        robots = RobotFileParser()
        try:
            rules = read("https://" + urlsplit(url).netloc + "/robots.txt")
        except OSError as exc:
            if getattr(exc, "code", None) != 404:
                raise
        else:
            robots.parse(rules.decode(errors="replace").splitlines())
            if not robots.can_fetch(AGENT, url):
                return {"company": name, "feed": url, "status": "restricted"}
        root = ET.fromstring(read(url))
        entries = root.findall(".//{*}entry") or root.findall(".//{*}item")
        if not entries:
            return {"company": name, "feed": url, "status": "empty"}
        entry = entries[0]
        link = entry.find("{*}link")
        return {"company": name, "feed": url, "entries": len(entries),
                "latest": entry.findtext("{*}title"),
                "source": (link.get("href") or link.text) if link is not None else url}
    except (OSError, ET.ParseError, ValueError) as exc:
        return {"company": name, "feed": url, "status": type(exc).__name__}


if __name__ == "__main__":
    with ThreadPoolExecutor(6) as pool:
        index = list(pool.map(check, json.loads(Path("feeds.json").read_text())))
    count = sum("entries" in row for row in index)
    print(count, "feeds with entries out of", len(index))
    if not count:
        raise SystemExit(1)
    Path("status.json").write_text(json.dumps(index, indent=2, ensure_ascii=True))
