// What each account earned between two days, and the total.
// Docs: https://www.ofmanager.com/api/docs/basic/account-earnings

const res = await fetch(
  "https://api.ofmanager.com/v1/revenue/creators?from=2026-08-01&to=2026-08-31",
  { headers: { "x-service-api-key": process.env.OFM_API_KEY! } },
)
if (!res.ok) throw new Error(`${res.status} ${await res.text()}`)

const { accounts, total } = await res.json()
for (const account of accounts) {
  console.log(account.username, account.netCents / 100)
}
console.log("Total", total.netCents / 100)
