"""Summarize an X12 271 eligibility response as CSV, one row per patient.

Demo only: not validated against any payer companion guide. Confirm results
with the payer before billing.
"""
import csv
import sys

ACTIVE = {"1", "2", "3", "4"}
INACTIVE = {"6"}
PENDING = {"5", "7", "8"}
FIELDS = ["trace", "member_id", "last_name", "first_name", "dob", "status",
          "plan", "reject_codes"]


def segments(text):
    """Split using the delimiters declared in the fixed-width ISA header."""
    text = text.lstrip()
    if not text.startswith("ISA") or len(text) < 106:
        raise ValueError("Not an X12 file: missing or short ISA header")
    element, repeat, end = text[3], text[82], text[105]
    parts = [s.strip().split(element) for s in text.split(end) if s.strip()]
    return parts, repeat


def get(segment, index):
    return segment[index] if len(segment) > index else ""


def status(codes, rejects):
    if rejects:
        return "REJECTED"
    if codes & PENDING or (codes & ACTIVE and codes & INACTIVE):
        return "REVIEW"
    if codes & ACTIVE:
        return "ACTIVE"
    if codes & INACTIVE:
        return "INACTIVE"
    return "UNKNOWN"


def parse(text):
    parts, repeat = segments(text)
    rows, patient, shared, level = [], None, [], ""

    def finish():
        if patient:
            patient["status"] = status(patient.pop("codes"), patient["reject_codes"])
            patient["reject_codes"] = " ".join(patient["reject_codes"])
            rows.append(patient)

    for s in parts:
        tag = s[0]
        if tag == "ST":
            shared = []  # payer/provider level rejections
        elif tag == "HL":
            finish()
            patient, level = None, get(s, 3)
            if level in ("22", "23"):
                patient = dict.fromkeys(FIELDS, "")
                patient["codes"], patient["reject_codes"] = set(), list(shared)
        elif tag == "AAA":
            code = get(s, 3) or "UNSPECIFIED"
            (patient["reject_codes"] if patient else shared).append(code)
        elif tag == "SE":
            finish()
            if patient is None and level in ("20", "21") and shared:
                rows.append({**dict.fromkeys(FIELDS, ""), "status": "REJECTED",
                             "reject_codes": " ".join(shared)})
            patient, level = None, ""
        elif patient is None:
            continue
        elif tag == "TRN":
            patient["trace"] = get(s, 2)
        elif tag == "NM1" and get(s, 1) in ("IL", "03"):
            patient["last_name"] = get(s, 3)
            patient["first_name"] = get(s, 4)
            patient["member_id"] = get(s, 9)
        elif tag == "DMG":
            patient["dob"] = get(s, 2)
        elif tag == "EB":
            services = get(s, 3).split(repeat)
            # Only plan-level coverage (service type 30) decides status.
            if "30" in services or services == [""]:
                patient["codes"].add(get(s, 1))
                if get(s, 1) in ACTIVE and get(s, 5):
                    patient["plan"] = get(s, 5)

    # A subscriber loop that only introduces a dependent is not a patient row.
    return [r for r in rows
            if r["trace"] or r["status"] != "UNKNOWN"]


def safe(value):
    """Stop spreadsheet apps from running a field as a formula."""
    return "'" + value if value.startswith(("=", "+", "-", "@")) else value


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "sample_response.271"
    with open(path) as handle:
        result = parse(handle.read())
    writer = csv.DictWriter(sys.stdout, FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows({k: safe(v) for k, v in row.items()} for row in result)
