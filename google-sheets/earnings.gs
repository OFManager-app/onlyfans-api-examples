/** Fills a tab called OFManager with what each account earned in the last 30 days. */
function earnings() {
  const key = PropertiesService.getScriptProperties().getProperty("OFM_API_KEY")
  const res = UrlFetchApp.fetch("https://api.ofmanager.com/v1/revenue/creators", {
    headers: { "x-service-api-key": key },
  })
  const { accounts } = JSON.parse(res.getContentText())

  const rows = accounts.map((a) => [a.username, a.grossCents / 100, a.netCents / 100])
  const book = SpreadsheetApp.getActive()
  const sheet = book.getSheetByName("OFManager") || book.insertSheet("OFManager")
  sheet.clear()
  sheet
    .getRange(1, 1, rows.length + 1, 3)
    .setValues([["Account", "Before OnlyFans' cut", "After OnlyFans' cut"], ...rows])
}
