# EscrowFinish evidence pack

Source evidence for the `EscrowFinish` (type 2) transaction in
`postfiatorg/postfiatd` at pinned commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. The report covers the
transaction format, the absent type amendment and the credential
extra-feature gate, the `fix1543`-dependent flag mask, condition and
fulfillment pairing in preflight, condition caching and credential
fields in `preflightSigValidated`, the fulfillment-size base-fee
surcharge, the ordered preclaim checks (credentials, token-escrow
target, Issue and MPTIssue helpers), and the apply paths (time gates,
crypto-condition comparison, destination and deposit preauth,
directory removals, XRP credit and token unlock helpers, owner count,
erase), plus result codes, negative cases, and limitations. A
synthetic standard-library harness mirrors that branch order in 59
cases; it does not execute postfiatd and observes no ledger.

Evidence lives in `evidence/2026-12-26-escrowfinish/`:
`REPORT.md` (cited analysis), `INDEX.md` (one row per harness case),
`harness/model.py`, `logs/harness.json` and `logs/harness.log` (unedited
harness output), `scripts/verify-upstream-pin.sh` (fresh-fetch anchor
check against the pinned commit), `clean-clone-transcript.txt`, and
`MANIFEST.sha256` covering seven files.

CI (`.github/workflows/ci.yml`) runs on push and manual dispatch: it
reruns the harness and asserts overall pass while printing
passed/total/digest, verifies the upstream pin anchors, checks the
manifest, confirms that a one-byte tamper of `REPORT.md` in a copy is
detected, and reruns the harness plus manifest check in a clean clone of
the pushed commit. `.github/workflows/tamper-abort.yml` is a manual
expected-failure workflow performing the same tamper check on its own.

See `ci-evidence.md` for the local verification record and the hosted
verification placeholder to be completed after push.
