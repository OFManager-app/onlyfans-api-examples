// A pay sheet: what each chatter sold and their commission, as a CSV.
// Docs: https://www.ofmanager.com/api/docs/basic/employee-reports

const FROM = "2026-12-14"
const TO = "2026-12-20"
const RATE = 0.05 // 5%

const res = await fetch(`https://api.ofmanager.com/v1/employees/reports?from=${FROM}&to=${TO}`, {
  headers: { "x-service-api-key": process.env.OFM_API_KEY! },
})
if (!res.ok) throw new Error(`${res.status} ${await res.text()}`)

console.log("Name,PPVs sold,Tips,Commission")
for (const person of (await res.json()).employees) {
  // after OnlyFans' cut; use grossCents if you pay on the full price
  const ppvs = person.sales.netCents
  const tips = person.tips.netCents
  console.log(`"${person.name}",${ppvs / 100},${tips / 100},${Math.round((ppvs + tips) * RATE) / 100}`)
}
