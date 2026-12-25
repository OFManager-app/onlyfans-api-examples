// Every sale since the last time you asked. Save the cursor it prints and pass it in next time.
// Docs: https://www.ofmanager.com/api/docs/basic/sales

const URL_ = "https://api.ofmanager.com/v1/revenue/transactions"
const headers = { "x-service-api-key": process.env.OFM_API_KEY! }

/** Every sale after `cursor`, and the cursor to save for next time. */
export async function newSales(cursor?: string) {
  const sales = new Map<string, any>()
  let query: Record<string, string> = cursor ? { cursor } : { since: "2016-01-01T00:00:00Z" }

  for (;;) {
    const res = await fetch(`${URL_}?${new URLSearchParams({ ...query, limit: "1000" })}`, { headers })
    if (!res.ok) throw new Error(`${res.status} ${await res.text()}`)
    const page = await res.json()

    for (const sale of page.transactions) sales.set(sale.id, sale) // the same id again: the later one wins
    cursor = page.nextCursor ?? cursor
    if (!page.hasMore) return { sales: [...sales.values()], cursor }
    query = { cursor: cursor! }
  }
}

const { sales, cursor } = await newSales(process.argv[2])
console.log(sales.length, "sales. Cursor for next time:", cursor)
