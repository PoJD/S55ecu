"""One signed-in BM3 browser, held in memory and reached over a private socket.

Every request the browser makes passes Gate. Reads are an explicit list, GETs
included, because some BM3 GETs change data. A write passes once, in order, only if
it is exactly the next request of the plan handed over with its ID. Flash, transfer,
purchase, export and delete endpoints are in no list.
"""
import json
import os
from pathlib import Path
import re
import socket
import stat
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit

from bm3_plan import digest

HOST = "https://www.bootmod3.net"
IDLE_SECONDS = 12 * 60 * 60
APPROVAL_SECONDS = 10 * 60
# A cloud session's preinstalled browser, or whatever Playwright installed.
CHROMIUM = next((p for p in (os.environ.get("BM3_CHROMIUM"), "/opt/pw-browsers/chromium")
                 if p and os.path.exists(p)), None)
LINK = re.compile(r"https://(?:www\.)?bootmod3\.net/auth/link#t=([\w.~%-]{8,2048})")
STATIC = re.compile(r"/www/.*\.(?:js|css|html|png|svg|gif|jpe?g|woff2?|ttf|otf|eot|ico|json|map)")
READ_GETS = re.compile(
    r"/(?:|www/|www/index\.html|maps|vehicle/clientsession|tunerconfig|tunereqs|tuners|tunersNoFilter|"
    r"ots|getlogs|dlog|editor/maps|mapconfig/[\w-]+|logconfig(?:all)?/[A-HJ-NPR-Z0-9]{17}|tunereqhist/[\w-]+|logout|cdn-cgi/[\w/.-]+)")
READ_POSTS = {"/map/v2/tabletree", "/map/versions", "/table/versions",
              "/api/v3/auth/email-sign-in/redeem"}
WRITES = {"/map/crom", "/map/rename", "/map/v2/saveall", "/map/saveconfig", "/updatelogchannels"}
SIGN_IN_HOSTS = {"identitytoolkit.googleapis.com", "securetoken.googleapis.com"}
LIBRARY_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com", "www.gstatic.com",
                 "ajax.googleapis.com", "cdnjs.cloudflare.com", "cdn.jsdelivr.net"}

# The tree is some 250 MB. Keep the editable values and drop the rest in the page.
SLIM = """async body => {
  const http = angular.element(document.body).injector().get('$http');
  const d = (await http({method: 'POST', url: WS_BASE_URL + '/map/v2/tabletree', data: body})).data;
  if (d.locked) return {error: 'locked'};
  const tables = {}, related = {};
  const sum = text => { let a = 0xdeadbeef, b = 0x41c6ce57;
    for (let i = 0; i < text.length; i++) { const c = text.charCodeAt(i);
      a = Math.imul(a ^ c, 2654435761); b = Math.imul(b ^ c, 1597334677); }
    return (a >>> 0).toString(16) + (b >>> 0).toString(16); };
  for (const t of Object.values(d.tableData)) {
    if (!t.def.core) {  // Not editable. Only a checksum, to see that it stays as it is.
      related[t.def.id] = sum(JSON.stringify([(t.rows || []).map(r => r.values), (t.hAxis || {}).values, (t.vAxis || {}).values]));
      continue;
    }
    const many = (n, a) => Number(n) > 1 && a ? a.values.map(Number) : [0];
    tables[t.def.id] = {ext: t.def.extId, name: t.def.name, units: t.def.units || '',
      min: Number(t.def.min), max: Number(t.def.max), factor: Number(t.def.factor) || 0,
      rows: t.rows.map(r => r.values.map(Number)),
      h: many(t.def.columns, t.hAxis), v: many(t.def.rows, t.vAxis)};
  }
  return {saveId: d.saveId, romVersion: d.romVersion, tables, related};
}"""
CALL = """async q => {
  const http = angular.element(document.body).injector().get('$http');
  try { const r = await http({method: q.method, url: WS_BASE_URL + q.path, data: q.data});
        return {status: r.status, data: r.data}; }
  catch (e) { return {status: e.status || 0, data: null}; }
}"""


class SessionError(RuntimeError):
    """A sign-in, transport or permission failure, safe to print."""


def redact(text):
    text = re.sub(r"\b[A-HJ-NPR-Z0-9]{17}\b", "<vin>", str(text))
    text = re.sub(r"eyJ[\w-]+\.[\w-]+\.[\w-]*", "<token>", text)
    return re.sub(r"([#&?]t=)[\w.~%-]+", r"\1<token>", text)


def link_token(text):
    found = set(LINK.findall(text))
    if len(found) != 1:
        raise SessionError("Expected one bootmod3.net/auth/link address from the sign-in e-mail.")
    return found.pop()


class Gate:
    """Decides whether one browser request may leave. Records refusals without bodies."""

    def __init__(self):
        self.armed = None
        self.refused = []
        self.redirected = False

    def arm(self, path, data):
        if path not in WRITES:
            raise SessionError("This operation is not available.")
        if self.redirected:
            raise SessionError("BM3 redirected a request to an address outside the lists. No writes in this session.")
        self.armed = (path, json.loads(json.dumps(data)))

    def allows(self, method, url, body=None):
        parts = urlsplit(url)
        host, path = parts.hostname or "", parts.path
        allowed = False
        if parts.scheme in ("data", "blob"):
            allowed = True
        elif parts.scheme != "https":
            pass
        elif host == urlsplit(HOST).hostname:
            if method == "GET":
                allowed = bool(STATIC.fullmatch(path) or READ_GETS.fullmatch(path))
            elif method == "POST":
                allowed = path in READ_POSTS or self.take(path, body)
        elif host in SIGN_IN_HOSTS:
            allowed = method in ("GET", "POST", "OPTIONS")
        elif host in LIBRARY_HOSTS:
            allowed = method == "GET"
        if not allowed:
            self.refused = (self.refused + [f"{method} {host}{path}"])[-50:]
        return allowed

    def take(self, path, body):
        if self.armed is None or path != self.armed[0]:
            return False
        try:
            matches = digest(json.loads(body or "")) == digest(self.armed[1])  # 550.0 equals 550. True is not 1.
        except ValueError:
            matches = False
        self.armed = None  # One attempt, whatever its result.
        return matches

    def follow(self, method, url, body=None):
        """Chromium follows a redirect without asking. Notice one that leaves the lists, and stop writing."""
        if not self.allows(method, url, body):
            self.redirected = True


class Approval:
    """One plan's requests: these, in this order, once each, for a few minutes."""

    def __init__(self, plan):
        content = {key: value for key, value in plan.items() if key != "plan_id"}
        if digest(content) != plan.get("plan_id"):
            raise SessionError("The plan does not match its ID.")
        if any(path not in WRITES for path, _ in plan["writes"]):
            raise SessionError("This operation is not available.")
        self.writes, self.ends = list(plan["writes"]), time.monotonic() + APPROVAL_SECONDS
        self.known = set(plan.get("maps", ()))

    def take(self, path, data):
        """Consume the next request. An ID left open in the plan must be a map that is new since then."""
        if not self.writes or time.monotonic() > self.ends:
            raise SessionError("No approved request is left. Plan again.")
        expected_path, expected = self.writes.pop(0)
        if expected.get("id", "") is None and data.get("id") and data["id"] not in self.known:
            expected = {**expected, "id": data["id"]}
        if path != expected_path or digest(data) != digest(expected):
            self.writes = []
            raise SessionError("The request is not the next one of the approved plan.")


class Browser:
    """The signed-in page. Pass forward to answer allowed requests in a test."""

    def __init__(self, playwright, forward=None):
        self.gate = Gate()
        self.forward = forward or (lambda route: route.continue_())
        self.browser = playwright.chromium.launch(executable_path=CHROMIUM)
        context = self.browser.new_context(viewport={"width": 1400, "height": 1000},
                                           service_workers="block")
        context.route_web_socket(re.compile(".*"), lambda ws: ws.close())
        context.route("**/*", self.route)
        self.page = context.new_page()
        self.approval = None
        self.page.on("request", lambda r: r.redirected_from and self.gate.follow(r.method, r.url, r.post_data))

    def route(self, route):
        request = route.request
        if self.gate.allows(request.method, request.url, request.post_data):
            self.forward(route)
        else:
            route.abort()

    def sign_in(self, token):
        self.page.goto(f"{HOST}/www/index.html#t={token}", wait_until="load", timeout=45000)
        button = self.page.get_by_role("button", name="Sign in to bootmod3 in this browser")
        try:
            button.click(timeout=30000)
        except Exception as error:
            raise SessionError("The sign-in page did not offer to continue. Stop and look.") from error
        for _ in range(30):
            self.page.wait_for_timeout(1000)
            if self.signed_in():
                return
        raise SessionError("Sign-in was not accepted. The link may be used or expired.")

    def call(self, method, path, data=None):
        return self.page.evaluate(CALL, {"method": method, "path": path, "data": data})

    def signed_in(self):
        """BM3 answers an anonymous request with an empty list, so status alone proves nothing."""
        try:
            return bool(self.call("GET", "/maps")["data"])
        except Exception:  # The page may still be loading.
            return False

    def handle(self, request):
        kind = request["op"]
        if kind == "read":
            return self.call(request["method"], request["path"], request.get("data"))
        if kind == "tree":
            return {"status": 200, "data": self.page.evaluate(SLIM, {"mapId": request["map"]})}
        if kind == "approve":
            self.approval = Approval(request["plan"])
            return {"status": 200, "data": None}
        if kind == "write":
            if self.approval is None:
                raise SessionError("No plan is approved.")
            self.approval.take(request["path"], request["data"])
            self.gate.arm(request["path"], request["data"])
            try:
                return self.call("POST", request["path"], request["data"])
            finally:
                self.gate.armed = None
        if kind == "status":
            return {"status": 200, "data": {"signed_in": self.signed_in(), "refused": self.gate.refused}}
        raise SessionError("Unknown operation.")

    def sign_out(self):
        """End the session and confirm that the account no longer answers."""
        try:
            self.call("GET", "/logout")
            self.page.context.clear_cookies()
            self.page.evaluate("async () => { const s = angular.element(document.body).injector()"
                               ".get('authService'); if (s.endFirebaseSession) await s.endFirebaseSession(); }")
            return not self.signed_in()
        finally:
            self.browser.close()


def socket_path():
    """A directory only this user can enter, outside the repository."""
    folder = Path(tempfile.gettempdir()) / f"s55ecu-{os.getuid()}"
    folder.mkdir(mode=0o700, exist_ok=True)
    info = folder.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise SessionError("The session folder is not private.")
    return folder / "session.sock"


def serve(browser, listener, idle=IDLE_SECONDS):
    """Answer one local request at a time until sign-out or a long silence."""
    listener.settimeout(1)
    last = time.monotonic()
    while time.monotonic() - last < idle:
        try:
            connection, _ = listener.accept()
        except TimeoutError:
            browser.page.wait_for_timeout(20)  # Let the page's own requests through the gate.
            continue
        with connection, connection.makefile("rwb") as stream:
            connection.settimeout(300)
            last = time.monotonic()
            try:
                request = json.loads(stream.readline())
                stop = request.get("op") == "logout"
                answer = {"status": 200, "data": browser.sign_out()} if stop else browser.handle(request)
            except Exception as error:  # The session outlives one failed request.
                stop, answer = False, {"status": 0, "error": redact(error)[:300]}
            stream.write(json.dumps(answer).encode() + b"\n")
            stream.flush()
            if stop:
                return
            last = time.monotonic()
    browser.sign_out()


def request(message, path=None):
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(300)
        try:
            client.connect(str(path or socket_path()))
        except OSError as error:
            raise SessionError("No BM3 session. Ask the owner for a new sign-in link.") from error
        with client.makefile("rwb") as stream:
            stream.write(json.dumps(message).encode() + b"\n")
            stream.flush()
            answer = json.loads(stream.readline() or b'{"error": "The session ended."}')
    if answer.get("error"):
        raise SessionError(answer["error"])
    return answer


def start(text):
    """Start the background browser. The link travels over a pipe, never in arguments."""
    link_token(text)
    try:
        request({"op": "status"})
    except SessionError:
        pass
    else:
        raise SessionError("A session is already open. Log out first.")
    child = subprocess.Popen([sys.executable, __file__], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, text=True, start_new_session=True)
    child.stdin.write(text)
    child.stdin.close()
    answer = child.stdout.readline().strip()
    if answer != "ready":
        raise SessionError(answer or "The browser did not start.")


def main():
    from playwright.sync_api import sync_playwright
    path = socket_path()
    try:
        token = link_token(sys.stdin.read())
        with sync_playwright() as playwright:
            browser = Browser(playwright)
            browser.sign_in(token)
            path.unlink(missing_ok=True)
            with socket.socket(socket.AF_UNIX) as listener:
                listener.bind(str(path))
                listener.listen(1)
                print("ready", flush=True)
                try:
                    serve(browser, listener)
                finally:
                    path.unlink(missing_ok=True)
    except Exception as error:
        print(redact(error).splitlines()[0][:300], flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
