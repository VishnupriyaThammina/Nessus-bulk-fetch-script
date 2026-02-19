# Nessus Bulk Fetch Script

A Python CLI utility to export and download all scans from a specified Nessus folder via the Nessus API.

This tool authenticates, enumerates scans in a folder, exports them, waits for readiness, and downloads each scan automatically in `.nessus` format.

---

## Script

```
nessus-fetcher.py
```

---

## Features

* CLI-driven execution
* Token-based authentication
* Handles pasted UI URLs (`https://host:8834/#/`)
* Automatic export polling
* Filename sanitization
* Bulk scan downloading
* Output directory auto-creation

---

## Requirements

* Python 3.8+
* Access to Nessus instance
* Permissions to export scans

### Install dependencies (one line)

```bash
pip install requests urllib3
```

---

## Clone Repository

```bash
git clone https://github.com/VishnupriyaThammina/Nessus-bulk-fetch-script.git
cd Nessus-bulk-fetch-script
```

---

## Usage

### Single-line command

```bash
python nessus-fetcher.py -url https://NESSUS_HOST:8834 -u USERNAME -p PASSWORD -fid FOLDER_ID -out OUTPUT_DIR
```

### Example

```bash
python nessus-fetcher.py -url https://127.0.0.1:8834 -u admin -p password123 -fid 40 -out scans
```

---

## Arguments

| Flag   | Required | Description                            |
| ------ | -------- | -------------------------------------- |
| `-url` | Yes      | Nessus base URL                        |
| `-u`   | Yes      | Username                               |
| `-p`   | Yes      | Password                               |
| `-fid` | Yes      | Folder ID                              |
| `-out` | No       | Output directory (default=current dir) |

---

## Workflow

1. Authenticate via `/session`
2. Fetch scan list
3. Request export
4. Poll status until ready
5. Download scan file

---

## Example Output

```
[*] Fetching scan list for folder 40...
[*] Processing Scan ID 18: External_Weekly
    [.] Waiting... File ID 21
    [+] Saved: scans/External_Weekly.nessus

[+] All downloads complete.
```

---

## Getting Folder ID

### API Method

```
GET /folders
```

### UI Method

1. Open Nessus
2. Navigate to Scans
3. Click folder
4. Inspect URL/API call

---

## Security Notes

* SSL verification disabled for internal/self-signed deployments
* Avoid passing passwords in shared terminals
* Recommended future enhancements:

  * API key authentication
  * Environment variables
  * Interactive password prompt

---

## Limitations

* Exports only `.nessus`
* Sequential processing
* No retry handling
* No parallel downloads

---

## Future Improvements

* API key support
* Multi-format exports
* Parallel export/download
* Progress bars
* Logging support
* Filtering options

---

## License

MIT License
