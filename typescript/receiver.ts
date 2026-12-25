// A small server that takes the sale webhook, checks its signature and prints the sale.
// Docs: https://www.ofmanager.com/api/docs/basic/webhook

import { createHmac, timingSafeEqual } from "node:crypto"
import { createServer } from "node:http"

export function verify(rawBody: string, header: string, secret: string): boolean {
  const parts = Object.fromEntries(header.split(",").map((kv) => kv.split("=")))
  const expected = Buffer.from(createHmac("sha256", secret).update(`${parts.t}.${rawBody}`).digest("hex"))
  const given = Buffer.from(parts.v1 ?? "")
  const fresh = Math.abs(Date.now() / 1000 - Number(parts.t)) < 300
  return fresh && given.length === expected.length && timingSafeEqual(expected, given)
}

createServer(async (req, res) => {
  let body = ""
  for await (const chunk of req.setEncoding("utf8")) body += chunk
  const ok = verify(body, String(req.headers["x-ofm-signature"] ?? ""), process.env.OFM_WEBHOOK_SECRET!)
  res.writeHead(ok ? 200 : 401).end()
  if (ok && req.headers["x-ofm-event"] === "transaction.observed") {
    const sale = JSON.parse(body).data
    console.log(sale.accountId, sale.kind, sale.status, sale.netCents / 100)
  }
}).listen(8080)
