"""Exercise a running localhost Streamlit test instance with the agent API enabled."""

import json
from urllib.request import Request, urlopen

from src.analysis import catalog, dimension

url = "http://127.0.0.1:8765/_stcore/agent/"
session = {}
json.load(urlopen(url + "openapi.json"))


def send(**kwargs):
    body = json.dumps({**session, **kwargs}).encode()
    state = json.load(
        urlopen(
            Request(url + "interact", body, {"Content-Type": "application/json"}),
            timeout=60,
        )
    )
    session["session_id"] = state["session_id"]

    def flatten(node):
        yield node
        for child in node.get("children", []):
            yield from flatten(child)

    nodes = list(flatten(state["tree"]))
    errors = [a for a in nodes if a["type"] in ("exception", "error")]
    assert not errors and state["status"] == "ready", errors
    print(
        state["page"]["title"],
        kwargs,
        [
            a["data"]["row_count"]
            for a in nodes
            if a.get("data") and "row_count" in a["data"]
        ],
        flush=True,
    )
    return nodes


def change(**kwargs):
    for key in ["country", "focus"]:
        if key in kwargs:
            kwargs[key] = (
                dimension("countries")
                .set_index("country_code")
                .at[kwargs[key], "country_name"]
            )
    if "peers" in kwargs:
        kwargs["peers"] = [
            dimension("countries").set_index("country_code").at[c, "country_name"]
            for c in kwargs["peers"]
        ]
    for key in ["service", "indicator"]:
        if key in kwargs:
            code = kwargs[key]
            kwargs[key] = (
                code
                + "  ·  "
                + dimension("indicators")
                .set_index("indicator_code")
                .at[code, "indicator_name"]
            )
    if "question" in kwargs:
        n = kwargs["question"]
        kwargs["question"] = f"{n:02}  ·  {catalog()[n][0]}"
    return send(widget_state=kwargs)


send()
change(rank_side="Lowest", year=2023)
change(year=2024)
send(page="country")
change(country="BRA", service="DT.INT.DECT.CD")
send(page="compare")
change(peers=[])
change(peers=["CHN", "IND", "TUR", "BRA", "MEX"])
send(page="indicator")
change(indicator="DT.DOD.DECT.GN.ZS", focus="BRA")
change(indicator="DT.DOD.DIMF.US.CD")
send(page="region")
change(regions=["South Asia"], incomes=["High income"])
change(regions=["Sub-Saharan Africa"], incomes=["Unclassified"])
send(page="sql")
for n in catalog():
    change(question=n)
    if n == 26:
        change(high=50, medium=5)
        change(high=5, medium=10)
        change(high=100, medium=10)
change(source="Local dataset", question=12)
send(page="quality")
for route in ["", "country", "compare", "region", "indicator"]:
    send(page=route)
