# LoanBrokerCoverClawback evidence pack

Source-reading evidence for the `LoanBrokerCoverClawback` transaction
(type 78) at pinned upstream commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. The report covers the
transaction format (both `sfLoanBrokerID` and `sfAmount` optional),
the layered feature gates (`featureLendingProtocol`, plus
`featureSingleAssetVault` and `featureMPTokensV1` through the lending
dependency check), the universal-only flag mask, preflight amount and
broker-ID shape rules, preclaim broker resolution from a
pseudo-account, issuer-only permission, IOU/MPT asset matching, the
minimum-cover claw cap (oversize requests are capped, not rejected;
an absent or zero amount takes the full maximum), IOU trust-line and
MPT clawback permission flags, and the apply-stage effect order
(cover decrement, broker update, asset association, fee-waived
transfer back to the issuer).

Evidence lives in `evidence/2026-12-26-loanbrokercoverclawback/`:
`REPORT.md` (cited findings), `INDEX.md` (claim-to-case map), a
synthetic stdlib-only branch harness in `harness/model.py` (it does
not execute postfiatd), its unedited output in `logs/`, an upstream
pin verification script in `scripts/`, a clean-clone transcript, and
`MANIFEST.sha256` over the seven evidence files.

CI (`.github/workflows/ci.yml`) reruns the harness and asserts every
case passes, verifies the upstream pin anchors, checks the manifest,
proves that a one-byte tamper of `REPORT.md` is detected, and repeats
the harness and manifest checks from a clean clone of the pushed
commit. `.github/workflows/tamper-abort.yml` is a manually dispatched
workflow that tampers with a copy of the evidence and expects the
manifest check to fail. See `ci-evidence.md` for the verification
record.
