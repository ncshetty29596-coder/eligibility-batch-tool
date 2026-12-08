# eligibility-batch-tool

Early-stage demo that turns a CSV of members into a sample X12 270 eligibility inquiry file, and summarizes 271 responses as CSV.

## Run

    python generate_270.py sample_members.csv > sample.270

    python parse_271.py sample_response.271 > results.csv

Status is ACTIVE, INACTIVE, REJECTED, REVIEW or UNKNOWN, based on plan-level (service type 30) benefits.

## Test

    python -m unittest

Requires Python 3.8+. No dependencies.

## Limitations

- All data in this repository is fictitious.
- Not validated against any payer or clearinghouse companion guide.
- Does not send files.
- The 271 summary ignores copays, deductibles and coverage dates. Confirm results with the payer before billing.
- Never commit real patient data.

## License

MIT
