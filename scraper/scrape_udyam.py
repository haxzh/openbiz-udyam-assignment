import json, re, time, sys, os
from bs4 import BeautifulSoup
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_OUT = os.path.join(ROOT, "schema", "udyam_steps_1_2.json")

URL = "https://udyamregistration.gov.in/UdyamRegistration.aspx"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}

FALLBACK = json.load(open(SCHEMA_OUT, "r", encoding="utf-8"))

def extract_schema_from_html(html: str):
    soup = BeautifulSoup(html, "lxml")
    inputs = soup.find_all(["input", "select"])
    # Very light heuristic extraction: capture labels and patterns
    fields = []
    label_map = {}
    for lbl in soup.find_all("label"):
        # Map "for" -> label text
        for_attr = lbl.get("for")
        if for_attr:
            label_map[for_attr.strip()] = lbl.get_text(strip=True)

    for tag in inputs:
        name = tag.get("name") or tag.get("id")
        if not name:
            continue
        itype = tag.name
        input_type = tag.get("type", "text")
        if tag.name == "select":
            input_type = "select"
        label = label_map.get(name, tag.get("aria-label") or name)
        pattern = tag.get("pattern")
        placeholder = tag.get("placeholder")
        req = bool(tag.get("required"))

        v = {}
        if pattern:
            v["regex"] = pattern
        if req:
            v["required"] = True
        field = {
            "name": name,
            "label": label or name,
            "type": "checkbox" if input_type=="checkbox" else ("text" if input_type in ["text","tel","number","password"] else input_type),
        }
        if placeholder:
            field["placeholder"] = placeholder
        if v:
            field["validation"] = v
        fields.append(field)

    # Try to infer steps by keyword grouping
    step1_keys = ["aadhaar", "otp"]
    step1 = [f for f in fields if any(k in f["name"].lower() for k in step1_keys)]
    step2_keys = ["pan"]
    step2 = [f for f in fields if any(k in f["name"].lower() for k in step2_keys)]

    steps = []
    if step1:
        steps.append({"id": 1, "title": "Aadhaar + OTP Validation (Scraped)", "fields": step1})
    if step2:
        steps.append({"id": 2, "title": "PAN Validation (Scraped)", "fields": step2})

    if not steps:
        raise ValueError("Could not locate recognizable Step 1/2 fields; using fallback.")
    return {"meta": {"source": URL, "scraped_at": time.strftime("%Y-%m-%dT%H:%M:%SZ")}, "steps": steps}

def main():
    try:
        resp = requests.get(URL, headers=HEADERS, timeout=20)
        resp.raise_for_status()
        schema = extract_schema_from_html(resp.text)
        with open(SCHEMA_OUT, "w", encoding="utf-8") as f:
            json.dump(schema, f, indent=2)
        print(f"[ok] Scraped schema written to {SCHEMA_OUT}")
    except Exception as e:
        print(f"[warn] Scraping failed: {e}\nFalling back to existing schema.")
        # Keep FALLBACK as-is

if __name__ == "__main__":
    main()
