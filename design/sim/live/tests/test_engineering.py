from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit, unquote

SIM = Path(__file__).resolve().parents[4] / "web/sim"

class Anchors(HTMLParser):
    def handle_starttag(self, tag, attributes):
        if tag == "a":
            href = dict(attributes).get("href", "")
            assert ".md" not in unquote(urlsplit(href).path).lower(), href

def test_all_released_anchors_and_library():
    parser = Anchors()
    for page in SIM.rglob("*.html"):
        parser.feed(page.read_text())
    data = json.loads((SIM / "data/engineering.json").read_text())
    assert {s["key"] for s in data["sections"]} == {
        "sun", "pole", "collector", "relay", "receiver", "planets", "shepherd"}
    docs = dict(data["documents"])
    for path in (SIM / "data").glob("reading-*.json"):
        docs.update(json.loads(path.read_text()))
    for doc in docs.values():
        parser.feed(doc["html"])
    assert all(key in docs for key in data["index"].values())
    assert "https://doi.org/" in docs[data["index"]["papers"]]["html"]
    assert len(docs[data["index"]["design"]]["html"]) > 65000
    assert all(s["equation"] and s["readings"] and s["ledgers"] for s in data["sections"])
