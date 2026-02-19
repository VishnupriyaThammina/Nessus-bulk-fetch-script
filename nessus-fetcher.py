import requests
import time
import urllib3
import os
import argparse

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


# ---------------- CLI FLAGS ----------------
parser = argparse.ArgumentParser(
    description="Export all scans from a Nessus folder"
)

parser.add_argument("-url", required=True, help="Nessus base URL")
parser.add_argument("-u", required=True, help="Username")
parser.add_argument("-p", required=True, help="Password")
parser.add_argument("-fid", required=True, type=int, help="Folder ID")

parser.add_argument(
    "-out",
    default=".",
    help="Output directory (default: current directory)"
)

args = parser.parse_args()

# ---- Normalize URL (handles pasted UI URLs like https://host:8834/#/) ----
BASE_URL = args.url.split("#")[0].rstrip("/")

USERNAME = args.u
PASSWORD = args.p
FOLDER_ID = args.fid
DOWNLOAD_DIR = args.out
EXPORT_FORMAT = "nessus"


# ---------------- AUTH ----------------
def get_token():
    url = f"{BASE_URL}/session"
    payload = {"username": USERNAME, "password": PASSWORD}

    response = requests.post(url, json=payload, verify=False)
    response.raise_for_status()

    return response.json()["token"]


# ---------------- DOWNLOAD ----------------
def download_scans():

    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    token = get_token()

    headers = {
        "X-Cookie": f"token={token}",
        "Content-Type": "application/json"
    }

    print(f"[*] Fetching scan list for folder {FOLDER_ID}...")

    scans_url = f"{BASE_URL}/scans?folder_id={FOLDER_ID}"
    resp = requests.get(scans_url, headers=headers, verify=False)
    resp.raise_for_status()

    scans = resp.json().get("scans", [])

    if not scans:
        print("[!] No scans found in this folder.")
        return

    for scan in scans:

        scan_id = scan["id"]
        scan_name = scan["name"].replace(" ", "_").replace("/", "-")

        print(f"[*] Processing Scan ID {scan_id}: {scan_name}")

        # Request export
        export_url = f"{BASE_URL}/scans/{scan_id}/export"
        export_payload = {"format": EXPORT_FORMAT}

        export_resp = requests.post(
            export_url,
            json=export_payload,
            headers=headers,
            verify=False
        )

        if export_resp.status_code != 200:
            print(f"    [!] Export failed: {export_resp.text}")
            continue

        file_id = export_resp.json()["file"]

        # Wait for export readiness
        while True:
            status_url = f"{BASE_URL}/scans/{scan_id}/export/{file_id}/status"
            status_resp = requests.get(
                status_url,
                headers=headers,
                verify=False
            )

            status = status_resp.json()["status"]

            if status == "ready":
                break

            print(f"    [.] Waiting... File ID {file_id}")
            time.sleep(2)

        # Download file
        download_url = f"{BASE_URL}/scans/{scan_id}/export/{file_id}/download"
        file_resp = requests.get(
            download_url,
            headers=headers,
            verify=False
        )

        file_path = os.path.join(
            DOWNLOAD_DIR,
            f"{scan_name}.{EXPORT_FORMAT}"
        )

        with open(file_path, "wb") as f:
            f.write(file_resp.content)

        print(f"    [+] Saved: {file_path}")


# ---------------- MAIN ----------------
if __name__ == "__main__":
    try:
        download_scans()
        print("\n[+] All downloads complete.")
    except Exception as e:
        print(f"\n[!] Error: {e}")