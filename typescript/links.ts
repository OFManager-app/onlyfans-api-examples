// Clicks, new fans and earnings of every tracking link and free trial link.
// Docs: https://www.ofmanager.com/api/docs/basic/links

const res = await fetch("https://api.ofmanager.com/v1/growth/links", {
  headers: { "x-service-api-key": process.env.OFM_API_KEY! },
})
if (!res.ok) throw new Error(`${res.status} ${await res.text()}`)

const { links } = await res.json()
for (const link of links) {
  console.log(link.name, link.clicks, link.joined, link.netCents / 100)
}
