# {{DOCS_PROVIDER}} files & spreadsheets

Scope: `{{DOCS_READ_SCOPE}}` (read-only; spreadsheet reads should work under it).
**Read-only — do not call write/upload/delete endpoints.**
Get `$TOKEN` first — see [google-oauth.md](google-oauth.md).

## Resolve a share URL → file ID

Most document platforms embed the file ID in the share URL path. Record your provider's shapes:
- `{{DOCS_SHARE_URL_PATTERN}}` (e.g. `https://<host>/spreadsheets/d/<FILE_ID>/edit`,
  `https://<host>/document/d/<FILE_ID>/edit`, `https://<host>/file/d/<FILE_ID>/view`)

## Files API — metadata, search, download

```bash
FILE_ID=...

# File metadata
curl -s "{{DOCS_API_BASE_URL}}/files/$FILE_ID?fields=id,name,mimeType,owners,size,modifiedTime" \
  -H "Authorization: Bearer $TOKEN"

# List recent files
curl -s "{{DOCS_API_BASE_URL}}/files?pageSize=20&orderBy=modifiedTime desc" \
  -H "Authorization: Bearer $TOKEN"

# Search (name / full-text, provider query syntax)
curl -s --get "{{DOCS_API_BASE_URL}}/files" \
  --data-urlencode "q=<provider query, e.g. name contains 'invoice'>" \
  -H "Authorization: Bearer $TOKEN"

# Download a binary (non-native) file
curl -s "{{DOCS_API_BASE_URL}}/files/$FILE_ID?alt=media" \
  -H "Authorization: Bearer $TOKEN" -o "$TMPDIR/out.bin"

# Export a provider-native doc/spreadsheet/slides file to a standard format
# (e.g. text/csv, text/markdown, text/plain, application/pdf, .xlsx/.docx MIME types)
curl -s "{{DOCS_API_BASE_URL}}/files/$FILE_ID/export?mimeType=text/csv" \
  -H "Authorization: Bearer $TOKEN"
```

Gotcha (seen on at least one provider): a generic "export to CSV" returns only the **first
sheet/tab**. For other tabs or cell-accurate reads, use the spreadsheet API below.

## Spreadsheet API — cell data

The spreadsheet API may need to be enabled separately on the OAuth project / app registration.

```bash
FILE_ID=...

# Spreadsheet metadata — sheet names, ids, dimensions
curl -s "{{SPREADSHEET_API_BASE_URL}}/spreadsheets/$FILE_ID" \
  -H "Authorization: Bearer $TOKEN"

# Read a range (A1 notation). When the range is a URL path segment, a sheet name with spaces
# (e.g. a form's "Form Responses 1") must be percent-encoded, and don't wrap it in raw single
# quotes — an unencoded quoted name can come back as a non-JSON error page.
curl -s "{{SPREADSHEET_API_BASE_URL}}/spreadsheets/$FILE_ID/values/Form%20Responses%201!A1:Z100" \
  -H "Authorization: Bearer $TOKEN"
# Encode any name safely:
RANGE=$(python3 -c "import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1], safe=''))" "Form Responses 1!A1:Z")

# Read multiple ranges in one call (if supported)
curl -s "{{SPREADSHEET_API_BASE_URL}}/spreadsheets/$FILE_ID/values:batchGet?ranges=Sheet1!A1:C&ranges=Sheet2!A1:C" \
  -H "Authorization: Bearer $TOKEN"
```

Check whether values come back formatted (strings) or raw (numbers) by default, and request the
raw form when you need to do arithmetic.

If you only know the spreadsheet ID, hit the metadata endpoint first to discover the sheet titles,
then read ranges from each.

## Notes

- Reuse the access token across calls in the same session; only refresh when expired.
- For writes (uploads, edits, sharing changes), ask the user first.
- {{STACK_GOTCHA}}
