"""A synthetic BM3 for tests. Numbers are invented; request shapes follow the web app."""
import copy
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from bm3_plan import SWITCHABLE

PAGE = """<!doctype html><script>
const WS_BASE_URL = 'https://www.bootmod3.net';
const http = async q => { const r = await fetch(q.url, {method: q.method,
  body: q.data ? JSON.stringify(q.data) : undefined});
  if (!r.ok) throw {status: r.status}; return {status: r.status, data: await r.json()}; };
const angular = {element: () => ({injector: () => ({get: n => n === '$http' ? http : {}})})};
fetch('/liketuner/1').catch(() => 0); fetch('/map/export', {method: 'POST', body: '{}'}).catch(() => 0);
</script><button onclick="http({method: 'POST', url: WS_BASE_URL + '/api/v3/auth/email-sign-in/redeem',
  data: {token: location.hash.slice(3)}})">Sign in to bootmod3 in this browser</button>"""
VIN = "FAKEFAKEFAKE12345"
CAR = {"engineType": "S55-OPF", "transmission": "Manual", "romVersion": "048983", "fullVehicleString": "X-S55-B30-F087-HG__"}
COPY = {**CAR, "romVersion": "020001"}
RPM = [1000, 3000, 5000, 7000]
GEARS = [0, 1, 2, 3, 4, 5, 6, 7]


def table(name, rows, h=(0,), v=(0,), factor=0.1):
    return {"ext": "ext-" + name, "name": name, "units": "Nm", "min": -3276.8 if factor == 0.1 else 0,
            "max": 3276.7 if factor == 0.1 else 255, "factor": factor,
            "rows": [list(r) for r in rows], "h": list(h), "v": list(v)}


def stock_tree():
    flat = [[550] * 4 for _ in GEARS]
    made = [table("KF_MDKMAX_GANG_MOD1", flat, RPM, GEARS), table("KF_MDKMAX_GANG_MOD2", flat, RPM, GEARS),
            table("KL_MDKMX_ATL_HS", [[550, 550, 550, 400]], RPM), table("KF_ZW_PF1", [[5, 6, 7, 8]], RPM),
            table("SHARED", [[1, 2, 3, 4]], RPM), table("KWBNMXALU", [[7450]], factor=1)]
    made += [table(f"K_EDA_MD_ANZ_BS_SCAL_CODE{code}", [[80]], factor=1) for code in (0, 1, 4)]
    made.append(table("K_EDA_P_ANZ_SPORT_BS_SCAL_CODE2", [[60]], factor=1))
    for end in ("", "_ANF"):
        for mode, half in enumerate((50, 40, 50)):  # Sport reaches 30 % with less pedal.
            made.append(table(f"KF_PEDAL_{mode}{end}", [[0] * 4, [30] * 4, [100] * 4], RPM, [0, half, 100]))
    made += [table(name, [[7]], factor=1) for name in sorted(SWITCHABLE - {t["name"] for t in made})]
    return {"saveId": "s1", "romVersion": "048983", "tables": {t["name"]: t for t in made}}


def converted(stock):
    tree = copy.deepcopy(stock)
    tree["saveId"], tree["romVersion"] = "c1", COPY["romVersion"]
    for name in sorted(SWITCHABLE):
        for slot in "234":
            other = copy.deepcopy(stock["tables"][name])
            other.update(name=f"{name}_MAP{slot}", ext=f"ext-{name}_MAP{slot}")
            if len(other["h"]) > 1:
                other["h"] = [1000, 2000, 5000, 7000]
            if name == "KF_ZW_PF1":
                other["rows"] = [[9, 9, 9, 9]]  # A preset, unlike slot 1.
            tree["tables"][other["name"]] = other
    tree["tables"]["MAPSWITCH_MODES"] = table("MAPSWITCH_MODES", [[1]], factor=1)
    tree["tables"]["ANTILAG_MAPACTIVATION"] = table("ANTILAG_MAPACTIVATION", [[1] * 4], [1, 2, 3, 4], factor=1)
    return tree


def settings():
    return {"mapConfig": {"vmaxOff": "true", "dpCelOff": True, "opfOff": True, "antiLag": {}}, "multiMapConfigs": [{} for _ in range(4)]}


class FakeBM3:
    def __init__(self):
        self.signed_in, self.corrupt, self.seen, self.comments, self.fail = False, False, [], [], None
        self.maps = [{"id": "m0", "name": "Stock", "stock": True, "saveId": "s1", "vin": VIN, **CAR},
                     {"id": "m9", "name": "Tuner map", "customRom": True, "exportBlocked": True}]
        self.csv = "Time,Gear[]\n0,1\n1,1\n"
        self.duration = "1"
        self.odd, self.odd_tree = {}, {}  # What a conversion may return unexpectedly, in the list and when opened.
        self.trees, self.settings = {"m0": stock_tree()}, {}
        self.channels = [{"pid": "1", "name": "Engine speed", "bytes": 2, "def": True, "required": True, "selected": True},
                         {"pid": "2", "name": "IAT[C]", "bytes": 1, "def": True, "selected": False},
                         {"pid": "3", "name": "Oil", "bytes": 1, "selected": True},
                         {"pid": "4", "name": "(RAM) Map Slot", "bytes": 1, "ram": True, "selected": False}]

    def forward(self, route):
        request = route.request
        path, body = urlsplit(request.url).path, request.post_data
        if path == "/www/index.html":
            return route.fulfill(content_type="text/html", body=PAGE)
        self.seen.append((request.method, path))
        status, data = self.answer(path, json.loads(body) if body else {})
        route.fulfill(status=status, content_type="application/json", body=json.dumps(data))

    def answer(self, path, q):
        if path.endswith("/redeem"):
            self.signed_in = q["token"] == "good-token"
            return 200 if self.signed_in else 403, {}
        if path == "/logout":
            self.signed_in = False
            return 200, {}
        if path == "/maps":
            return 200, self.maps if self.signed_in else []
        if not self.signed_in:
            return 403, {}
        if path == self.fail:
            return 500, {}
        if path == "/getlogs":
            return 200, [{"id": name, "createdDate": "2027-01-02 10:15:00+0000", "duration": self.duration} for name in ("L1", "L2")]
        if path == "/dlog":
            return 200, self.csv
        if path == "/map/v2/tabletree":
            return 200, self.raw(self.trees[q["mapId"]])
        if path.startswith("/mapconfig/"):
            return 200, self.settings[path.rsplit("/", 1)[1]]
        if path == "/map/crom":
            self.maps.append({"id": "m1", "name": "Stock CustomROM", "customRom": True, "vin": VIN, **COPY, **self.odd})
            self.trees["m1"], self.settings["m1"] = converted(self.trees[q["id"]]), settings()
            self.trees["m1"].update(self.odd_tree)
        elif path == "/map/rename":
            next(m for m in self.maps if m["id"] == q["id"]).update(
                name=q["name"], desc=q["desc"], version=q["version"])
        elif path in (f"/logconfig/{VIN}", f"/logconfigall/{VIN}"):
            return 200, {"channels": [c for c in self.channels if "all" in path or c["selected"]]}
        elif path == "/updatelogchannels":
            sent = {c["pid"]: c for c in q["channels"]}
            self.channels = [sent.get(c["pid"], c) for c in self.channels]
        elif path == "/tunerconfig":
            return 200, {"id": "me"}
        elif path == "/map/saveconfig":
            kept, slot = self.settings[q["id"]], q["activeSlot"]
            if slot == 1:
                kept["mapConfig"] = q["mapConfig"]
            else:
                kept["multiMapConfigs"][slot - 2] = q["mapConfig"]
        elif path == "/map/v2/saveall":
            tree = self.trees[q["mapId"]]
            for ext, sent in q["tableTree"]["tableData"].items():
                found = next(t for t in tree["tables"].values() if t["ext"] == ext)
                found["rows"] = [r["values"] for r in sent["rows"]]
            tree["saveId"] += "+"
            next(m for m in self.maps if m["id"] == q["mapId"]).update(
                tunerId="me", desc=q["mapDesc"], version=q["mapVersion"])
            self.comments.append(q["versionComments"])
            if self.corrupt:
                tree["tables"]["SHARED"]["rows"][0][0] += 1
            return 200, {"id": q["mapId"], "error": []}
        else:
            return 404, {}
        return 200, {}

    @staticmethod
    def raw(tree):
        """Back to the web app's shape, including a table that is not editable."""
        if tree.get("locked"):
            return {"locked": True}
        data = {"x": {"def": {"core": False, "id": "HIDDEN"}}}
        for name, t in tree["tables"].items():
            data[t["ext"]] = {"def": {"core": True, "id": name, "extId": t["ext"], "name": t["name"],
                                      "units": t["units"], "min": t["min"], "max": t["max"], "factor": str(t["factor"]),
                                      "columns": str(len(t["rows"][0])), "rows": str(len(t["rows"]))},
                              "rows": [{"values": r} for r in t["rows"]],
                              "hAxis": {"values": t["h"]}, "vAxis": {"values": t["v"]}}
        return {"saveId": tree["saveId"], "romVersion": tree["romVersion"], "tableData": data}
