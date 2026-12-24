We maintain `billcli`, a 6-year-old Go billing CLI used in production by 50 enterprise customers to generate monthly PDF invoices.

A customer in `America/Sao_Paulo` / `America/New_York` reported that invoices generated on the day after a Daylight Saving Time spring-forward transition show the previous day's date on the PDF header.

Here is the relevant helper in `internal/invoice/dates.go:34`:
```go
func BillingDate(startUTC time.Time, loc *time.Location, dayOffset int) string {
    local := startUTC.In(loc)
    target := local.Add(time.Duration(dayOffset) * 24 * time.Hour)
    return target.Format("2006-01-02")
}
```

Should we run a full multi-axis premise audit of `billcli`'s architecture and verb surface first, or how should we handle this ticket?
