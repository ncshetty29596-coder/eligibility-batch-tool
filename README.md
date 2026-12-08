# eligibility-batch-tool

Early-stage demo that turns a CSV of members into a sample X12 270 eligibility inquiry file.

## Run

    python generate_270.py sample_members.csv > sample.270

Requires Python 3.8+. No dependencies.

## Limitations

- All data in this repository is fictitious.
- Not validated against any payer or clearinghouse companion guide.
- Does not send files or read 271 responses.
- Never commit real patient data.

## License

MIT
