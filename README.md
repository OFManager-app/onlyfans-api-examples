# OnlyFans API examples for OFManager

Read your OnlyFans sales, tracking links, chatter reports and earnings from your own code, and get a signed webhook for every sale. Working examples in Python, TypeScript, Google Sheets and plain `curl`.

OnlyFans has no public API of its own. [OFManager](https://www.ofmanager.com), a CRM for OnlyFans, Fansly and Fanvue, has one for the accounts you link to it. It comes in two parts:

| | Basic | Advanced |
| --- | --- | --- |
| What it does | Reads connected accounts, sales, links, your team and earnings. It can't send or change anything | Chats, messages, mass messages, posts, fans, the vault and live events |
| Platforms | The numbers are OnlyFans only for now. Fansly and Fanvue accounts are listed | OnlyFans, Fansly and Fanvue. [What works on each](https://www.ofmanager.com/api/docs#what-works-on-onlyfans-fansly-and-fanvue) |
| How you get it | Free for every agency. Make a key and start | Easy to get: ask us in Contact Us and we switch it on for your agency |
| Where to look | Every example here | [Its docs](https://www.ofmanager.com/api/docs/advanced), open to everyone |

You don't have to build anything to run an agency on OFManager: chats, mass messages, fan notes, links and team reports work in the app. The API is for connecting a CRM or tool you already use, or for building custom tools on top.

## Start

1. [Sign up for OFManager](https://platform.ofmanager.com/register?type=agency) and [link an account](https://www.ofmanager.com/learn/add-first-creator). The first account is free, each one after that is [$15 to $250 a month](https://www.ofmanager.com/pricing), by what it earned last month. Basic adds nothing to that.
2. On [platform.ofmanager.com](https://platform.ofmanager.com), open **API Keys**, click **Create SDK Key** and choose **Basic**. For the examples about chatters, make it **Organization-Wide** and switch **Employees** on.
3. Keep the key out of your code: `export OFM_API_KEY="your key"`
4. Make your first call:

```bash
curl https://api.ofmanager.com/v1/accounts \
  -H "x-service-api-key: $OFM_API_KEY"
```

```python
import os
import requests

res = requests.get(
    "https://api.ofmanager.com/v1/accounts",
    headers={"x-service-api-key": os.environ["OFM_API_KEY"]},
    timeout=30,
)
if not res.ok:
    raise SystemExit(f"{res.status_code} {res.text}")
for account in res.json()["accounts"]:
    print(account["accountId"], account.get("username"), account["status"])
```

```ts
const res = await fetch("https://api.ofmanager.com/v1/accounts", {
  headers: { "x-service-api-key": process.env.OFM_API_KEY! },
})
if (!res.ok) throw new Error(`${res.status} ${await res.text()}`)

const { accounts } = await res.json()
for (const account of accounts) {
  console.log(account.accountId, account.username, account.status)
}
```

## What's in here

| Example | What it does |
| --- | --- |
| [`python/sync.py`](python/sync.py) | Keeps a copy of your accounts, sales, links and team in one SQLite file. Run it as often as you like: it only asks for what's new |
| [`python/chatters.py`](python/chatters.py) | What each chatter sold, sent and got unlocked |
| [`python/paysheet.py`](python/paysheet.py), [`typescript/paysheet.ts`](typescript/paysheet.ts) | A pay sheet with each chatter's commission, as a CSV |
| [`python/receiver.py`](python/receiver.py), [`typescript/receiver.ts`](typescript/receiver.ts) | A server that takes the sale webhook and checks its signature |
| [`google-sheets/earnings.gs`](google-sheets/earnings.gs) | Fills a Google Sheet with what each account earned in the last 30 days |
| [`python/earnings.py`](python/earnings.py), [`typescript/earnings.ts`](typescript/earnings.ts) | What each account earned between two days |
| [`python/links.py`](python/links.py), [`typescript/links.ts`](typescript/links.ts) | Clicks, new fans and earnings of every tracking link and free trial link |
| [`typescript/new-sales.ts`](typescript/new-sales.ts) | Every sale since the last time you asked |
| [`python/accounts.py`](python/accounts.py), [`typescript/accounts.ts`](typescript/accounts.ts) | Your accounts and their ids |
| [`sql/`](sql) | Top fans, income by day, and big spenders who went quiet, asked of the file `sync.py` makes |
| [`openapi.json`](openapi.json) | The Basic calls as OpenAPI 3.1, for Postman or a client in your language |

The Python examples need Python 3 and, apart from `sync.py`, `chatters.py` and `receiver.py`, `pip install requests`. The TypeScript ones run as they are with Node 22.18 or later: `node typescript/accounts.ts`. The days in `earnings`, `chatters` and `paysheet` are examples: put in your own.

## The Basic calls

Every one is a `GET` on `https://api.ofmanager.com`.

| Call | What it reads |
| --- | --- |
| [`/v1/accounts`](https://www.ofmanager.com/api/docs/basic/creator-accounts) | Your OnlyFans accounts |
| [`/v1/fansly/accounts`](https://www.ofmanager.com/api/docs/basic/creator-accounts#fansly-and-fanvue) | Your Fansly accounts |
| [`/v1/fanvue/accounts`](https://www.ofmanager.com/api/docs/basic/creator-accounts#fansly-and-fanvue) | Your Fanvue accounts |
| [`/v1/revenue/transactions`](https://www.ofmanager.com/api/docs/basic/sales) | Every sale, tip, refund and chargeback, with the fan who paid, back to the account's first sale |
| [`/v1/revenue/creators`](https://www.ofmanager.com/api/docs/basic/account-earnings) | What each account earned between two days |
| [`/v1/growth/links`](https://www.ofmanager.com/api/docs/basic/links) | Tracking links and free trial links: clicks, new fans, spenders and earnings |
| [`/v1/growth/links/daily`](https://www.ofmanager.com/api/docs/basic/links#day-by-day) | One link, day by day |
| [`/v1/employees`](https://www.ofmanager.com/api/docs/basic/employees) | Your team, their roles and who is online |
| [`/v1/roles`](https://www.ofmanager.com/api/docs/basic/employees) | The roles in your agency |
| [`/v1/employees/reports`](https://www.ofmanager.com/api/docs/basic/employee-reports) | What each person sold and sent, their unlock rate and response time |

## Every sale, without missing one

Ask from the start once, save the cursor, and go on from there next time:

```python
import os
import requests

URL = "https://api.ofmanager.com/v1/revenue/transactions"
HEADERS = {"x-service-api-key": os.environ["OFM_API_KEY"]}


def new_sales(cursor=None):
    """Every sale after `cursor`, and the cursor to save for next time."""
    sales = {}
    params = {"cursor": cursor} if cursor else {"since": "2016-01-01T00:00:00Z"}
    while True:
        res = requests.get(URL, params={**params, "limit": 1000}, headers=HEADERS, timeout=30)
        if not res.ok:
            raise SystemExit(f"{res.status_code} {res.text}")
        page = res.json()
        for sale in page["transactions"]:
            sales[sale["id"]] = sale  # the same id again: the later one wins
        cursor = page.get("nextCursor", cursor)
        if not page["hasMore"]:
            return list(sales.values()), cursor
        params = {"cursor": cursor}
```

To add them up right, sum `netCents` of every row whose `status` is `done` or `loading`, and leave out `deleted: true` and every row whose `kind` is `chargeback`. OnlyFans takes a refunded or disputed sale out by itself, so taking the chargeback off as well would count it twice.

Most CRMs import a CSV. After `python3 python/sync.py`, this writes one with every fan, what they spent and when they last bought:

```bash
sqlite3 -csv -header ofmanager.db "
  select fan_id, max(fan_name) as name, max(fan_url) as profile, account_id,
    sum(net_cents) / 100.0 as spent, max(sold_at) as last_purchase
  from sales
  where status in ('done', 'loading') and not deleted
    and kind <> 'chargeback' and fan_id is not null
  group by fan_id, account_id
" > fans.csv
```

## A webhook for every sale

On the API Keys page, open the **Webhook** tab, put in an `https` address and click **Create Webhook**. Each new or changed OnlyFans sale is sent to you moments after we see it. One address covers every account of your agency, and Zapier, Make and n8n addresses work too.

| Header | What it is |
| --- | --- |
| `x-ofm-event` | `transaction.observed`, or `test` for the **Send Test** button |
| `x-ofm-delivery` | Unique id of this delivery, to drop duplicates |
| `x-ofm-signature` | `t=<unix seconds>,v1=<hex>`: HMAC-SHA256 over `<t>.<raw body>` with your signing secret |

Check the signature on the body exactly as it came in:

```python
import hashlib
import hmac
import time


def verify(raw_body: bytes, header: str, secret: str) -> bool:
    parts = dict(part.split("=", 1) for part in header.split(",") if "=" in part)
    signed = parts.get("t", "").encode() + b"." + raw_body
    expected = hmac.new(secret.encode(), signed, hashlib.sha256).hexdigest()
    fresh = abs(time.time() - float(parts.get("t") or 0)) < 300
    return fresh and hmac.compare_digest(expected, parts.get("v1", ""))
```

## Good to know

- **Key:** in the `x-service-api-key` header. Call from a server or a script, never from a web page.
- **Ids and money:** ids are strings, money is whole US cents. Days are UTC and both ends count.
- **Pages:** while `hasMore` is true, ask again with `cursor` set to `nextCursor`.
- **Limits:** 600 calls a minute per key, employee reports 30 a minute. On `429`, wait the seconds in `Retry-After`.
- **Errors:** JSON with the reason in `error`. [Every one and what to do](https://www.ofmanager.com/api/docs/limits-and-errors)
- **No sandbox.** A Basic key only reads, so it's safe to try on real accounts.
- **Lock a key** to chosen accounts, to up to 5 IPv4 addresses, or to an expiry date.

## Questions

**Does OnlyFans have an official API?** No. This one is made by OFManager, for accounts you link to OFManager. [More on that](https://www.ofmanager.com/blog/is-there-an-onlyfans-api). Other companies offer one too: [see how they compare](https://www.ofmanager.com/compare/onlyfans-api), ours included.

**Is there a Fansly API?** Fansly has no public API either. With Advanced, OFManager gives you one: [Fansly docs](https://www.ofmanager.com/api/docs/fansly).

**And Fanvue?** Fanvue has an official API of its own. With Advanced you can reach Fanvue from OFManager too, though live events don't work there yet: [Fanvue docs](https://www.ofmanager.com/api/docs/fanvue).

**Can I send messages?** With Advanced. You ask first because it opens your chats and can message your fans.

**Can Claude or ChatGPT use it?** Yes. OFManager has a connector (an MCP server), part of Advanced and for OnlyFans accounts for now. It writes messages for you to approve and can't send anything by itself. [How to connect it](https://www.ofmanager.com/api/docs/connect-ai)

**Can my AI tool write the code?** Yes. Give it [the docs as plain text](https://www.ofmanager.com/api/docs/llms.txt) and [`openapi.json`](https://www.ofmanager.com/api/docs/openapi.json). There's [a prompt to copy](https://www.ofmanager.com/api/docs/build-with-ai).

## Docs and help

[Docs](https://www.ofmanager.com/api/docs) · [Status page](https://status.ofmanager.com) · [Telegram](https://t.me/ofmanagercom) · support@ofmanager.com

OFManager is not affiliated with OnlyFans, Fansly or Fanvue. The examples are free to use under the [MIT license](LICENSE).
