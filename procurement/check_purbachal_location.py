import json
import urllib.parse
import urllib.request

Q = """
[out:json][timeout:30];
(
  way["highway"]["name"~"107"](23.835,90.490,23.850,90.512);
  way["highway"]["name"~"Road No\\. 1"](23.838,90.495,23.848,90.508);
  way["highway"]["name"~"210"](23.838,90.495,23.848,90.508);
  way["highway"]["name"~"206"](23.838,90.495,23.848,90.508);
);
out tags center;
"""


def run(query):
    data = urllib.parse.urlencode({"data": query}).encode()
    req = urllib.request.Request(
        "https://overpass-api.de/api/interpreter",
        data=data,
        headers={"User-Agent": "rfq-location-check/1.0"},
    )
    raw = urllib.request.urlopen(req, timeout=45).read().decode()
    return json.loads(raw)


if __name__ == "__main__":
    try:
        j = run(Q)
        for e in j["elements"]:
            c = e.get("center", {})
            print(
                e.get("id"),
                "|",
                e["tags"].get("name"),
                "|",
                round(c.get("lat", 0), 6),
                round(c.get("lon", 0), 6),
                "|",
                e["tags"].get("highway"),
            )
        print("count", len(j["elements"]))
    except Exception as ex:
        print("ERR", type(ex).__name__, ex)
