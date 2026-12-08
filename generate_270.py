"""Build a sample X12 270 (005010X279A1) eligibility inquiry file from a CSV.

All bundled data is fictitious. Demo only: not validated against any payer.
"""
import csv
import sys
from datetime import datetime

SENDER, RECEIVER = "TESTSENDER", "TESTRECEIVER"


def clean(value):
    """Strip X12 delimiters from a field."""
    return "".join(c for c in value.strip().upper() if c not in "*~:^")


def transaction(row, number, now):
    control = f"{number:04d}"
    dob = datetime.strptime(row["dob"], "%Y-%m-%d").strftime("%Y%m%d")
    service = datetime.strptime(row["service_date"], "%Y-%m-%d").strftime("%Y%m%d")
    segments = [
        f"ST*270*{control}*005010X279A1",
        f"BHT*0022*13*REF{control}*{now:%Y%m%d}*{now:%H%M}",
        "HL*1**20*1",
        "NM1*PR*2*SAMPLE PAYER*****PI*TESTPAYER",
        "HL*2*1*21*1",
        "NM1*1P*2*SAMPLE PROVIDER*****XX*0000000000",
        "HL*3*2*22*0",
        f"TRN*1*TRACE{control}*9000000000",
        f"NM1*IL*1*{clean(row['last_name'])}*{clean(row['first_name'])}****MI*{clean(row['member_id'])}",
        f"DMG*D8*{dob}",
        f"DTP*291*D8*{service}",
        "EQ*30",
    ]
    segments.append(f"SE*{len(segments) + 1}*{control}")
    return segments


def build(rows, now=None):
    now = now or datetime.now()
    segments = [
        f"ISA*00*          *00*          *ZZ*{SENDER:<15}*ZZ*{RECEIVER:<15}"
        f"*{now:%y%m%d}*{now:%H%M}*^*00501*000000001*0*T*:",
        f"GS*HS*{SENDER}*{RECEIVER}*{now:%Y%m%d}*{now:%H%M}*1*X*005010X279A1",
    ]
    for number, row in enumerate(rows, 1):
        segments += transaction(row, number, now)
    segments += [f"GE*{len(rows)}*1", "IEA*1*000000001"]
    return "~\n".join(segments) + "~\n"


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "sample_members.csv"
    with open(path, newline="") as handle:
        sys.stdout.write(build(list(csv.DictReader(handle))))
