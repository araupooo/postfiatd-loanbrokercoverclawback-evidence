#!/usr/bin/env bash
# Verify that the pinned upstream commit exists and that the source
# anchors cited in REPORT.md are present at that commit. This checks
# anchors only: it does not build or execute the upstream code, and a
# passing run proves presence of the cited lines, not their semantics.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/upstream"
cd "$WORK/upstream"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD

HEAD_SHA="$(git rev-parse HEAD)"
if [ "$HEAD_SHA" != "$PIN" ]; then
  echo "HEAD $HEAD_SHA does not match pin $PIN" >&2
  exit 1
fi
echo "PIN VERIFIED: $HEAD_SHA"

CPP="src/xrpld/app/tx/detail/LoanBrokerCoverClawback.cpp"
HDR="src/xrpld/app/tx/detail/LoanBrokerCoverClawback.h"
MACRO="include/xrpl/protocol/detail/transactions.macro"

grep -n "class LoanBrokerCoverClawback : public Transactor" "$HDR"
grep -n "TRANSACTION(ttLOAN_BROKER_COVER_CLAWBACK, 78, LoanBrokerCoverClawback," "$MACRO"
grep -n "featureLendingProtocol," "$MACRO" | head -n 1
grep -n "{sfLoanBrokerID, soeOPTIONAL}," "$MACRO" | head -n 1
grep -n "{sfAmount, soeOPTIONAL, soeMPTSupported}," "$MACRO"
grep -n "LoanBrokerCoverClawback::checkExtraFeatures" "$CPP"
grep -n "checkLendingProtocolDependencies(ctx)" "$CPP"
grep -n "LoanBrokerCoverClawback::preflight" "$CPP"
grep -n "if (!brokerID && !amount)" "$CPP"
grep -n "LoanBrokerCoverClawback::preclaim" "$CPP"
grep -n "determineClawAmount(\*sleBroker, vaultAsset, amount)" "$CPP"
grep -n "tecINSUFFICIENT_FUNDS" "$CPP"
grep -n "lsfAllowTrustLineClawback" "$CPP"
grep -n "lsfMPTCanClawback" "$CPP"
grep -n "LoanBrokerCoverClawback::doApply" "$CPP"
grep -n "sfCoverAvailable) -= clawAmount" "$CPP"
grep -n "WaiveTransferFee::Yes" "$CPP"
grep -n "tecWRONG_ASSET" include/xrpl/protocol/TER.h
grep -n "tfUniversalMask" include/xrpl/protocol/TxFlags.h | head -n 1

echo "UPSTREAM PIN CHECK PASS"
