"""Keeps a copy of your OFManager numbers in ofmanager.db. Run it as often as you like."""
import html, json, os, re, sqlite3, time
import urllib.error, urllib.parse, urllib.request

API = "https://api.ofmanager.com"
db = sqlite3.connect("ofmanager.db")
db.executescript("""
create table if not exists accounts (id text primary key, username text, name text, status text);
create table if not exists sales (id text primary key, account_id text, fan_id text, fan_name text, fan_url text,
  kind text, status text, gross_cents integer, net_cents integer, sold_at text, reverses_id text, deleted integer);
create table if not exists links (id text, account_id text, kind text, name text, url text, clicks integer,
  joined integer, spenders integer, net_cents integer, primary key (account_id, kind, id));
create table if not exists employees (user_id text primary key, name text, email text, roles text, team text, status text);
create table if not exists saved (name text primary key, value text);
""")


def ofm(path, **params):
    """GET a call of the API and give back its JSON. Waits and tries again when it's told to."""
    request = urllib.request.Request(
        f"{API}{path}?{urllib.parse.urlencode(params)}",
        headers={"x-service-api-key": os.environ["OFM_API_KEY"]},
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=30) as answer:
                return json.load(answer)
        except urllib.error.HTTPError as error:
            if attempt == 4 or (error.code != 429 and error.code < 500):
                raise SystemExit(f"{error.code} {error.read().decode()}")
            time.sleep(int(error.headers.get("Retry-After") or 2**attempt))


def pages(path, key, **params):
    """Every row of a call that answers in pages."""
    while True:
        page = ofm(path, **params)
        yield from page[key]
        if not page["hasMore"]:
            return
        params["cursor"] = page["nextCursor"]


def sync_accounts():
    for a in ofm("/v1/accounts")["accounts"]:
        db.execute("insert or replace into accounts values (?,?,?,?)", (a["accountId"], a.get("username"), a.get("name"), a["status"]))


def fan(description):
    """The fan's name and profile link, out of OnlyFans' own words about the sale."""
    name = re.search(r">([^<]+)</", description or "")
    link = re.search(r'href="([^"]+)"', description or "")
    return html.unescape(name[1]) if name else None, link[1] if link else None


def sync_sales():
    row = db.execute("select value from saved where name = 'sales_cursor'").fetchone()
    params = {"cursor": row[0]} if row else {"since": "2016-01-01T00:00:00Z"}
    while True:
        page = ofm("/v1/revenue/transactions", limit=1000, **params)
        for s in page["transactions"]:
            # the same id can come again when a sale changes: the later one takes its place
            db.execute(
                "insert or replace into sales values (?,?,?,?,?,?,?,?,?,?,?,?)",
                (s["id"], s["accountId"], s["fanId"], *fan(s["description"]), s["kind"], s["status"], s["grossCents"],
                 s["netCents"], s["occurredAt"], s.get("reversesTransactionId"), s["deleted"]),
            )
        if "nextCursor" in page:
            params = {"cursor": page["nextCursor"]}
            db.execute("insert or replace into saved values ('sales_cursor', ?)", (page["nextCursor"],))
        db.commit()  # rows and cursor together, so a stop in the middle loses nothing
        if not page["hasMore"]:
            return


def sync_links():
    for l in pages("/v1/growth/links", "links", limit=1000):
        db.execute(
            "insert or replace into links values (?,?,?,?,?,?,?,?,?)",
            (l["id"], l["accountId"], l["kind"], l["name"], l["url"], l["clicks"], l["joined"], l["spenders"], l["netCents"]),
        )


def sync_employees():
    for e in pages("/v1/employees", "employees", limit=200):
        roles = ", ".join(role["name"] for role in e["roles"])
        team = e["team"]["name"] if e["team"] else None
        db.execute("insert or replace into employees values (?,?,?,?,?,?)", (e["userId"], e["name"], e["email"], roles, team, e["status"]))


if __name__ == "__main__":
    for step in (sync_accounts, sync_sales, sync_links, sync_employees):
        step()
        db.commit()
    for table in ("accounts", "sales", "links", "employees"):
        print(table, db.execute(f"select count(*) from {table}").fetchone()[0])
