// Lists your OnlyFans accounts with their ids. The id is what every other call uses.
// Docs: https://www.ofmanager.com/api/docs/basic/creator-accounts

const res = await fetch("https://api.ofmanager.com/v1/accounts", {
  headers: { "x-service-api-key": process.env.OFM_API_KEY! },
})
if (!res.ok) throw new Error(`${res.status} ${await res.text()}`)

const { accounts } = await res.json()
for (const account of accounts) {
  console.log(account.accountId, account.username, account.status)
}
