#!/usr/bin/env python3
"""Synthetic branch model of LoanBrokerCoverClawback at the pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not open a
ledger, and observes no ledger state. It mirrors, in source order, the
gate / preflight / preclaim / apply branches read from the pinned checkout
and checks the modelled result code, claw amount, and effect ordering.
Amounts are exact Decimals; the source Number rounding-mode guards are
modelled only by their direction (see REPORT.md limitations).
"""
import hashlib
import json
import sys
from decimal import Decimal

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TF_UNIVERSAL = 0x80000000 | 0x40000000

DEFAULTS = dict(
    lending=True, single_vault=True, mpt_v1=True,
    domain_present=False, perm_domains=False,
    flags=0,
    broker_id="broker",          # None | "zero" | "broker"
    amount_kind="iou",           # None | "native" | "iou" | "mpt"
    amount_value=Decimal("40"),
    amount_holder="account",     # account | pseudo | other | zero
    pseudo_exists=True, pseudo_has_broker_id=True,
    broker_exists=True, vault_exists=True,
    vault_kind="iou",            # iou | mpt | native
    vault_issuer_is_account=True,
    tx_asset_matches_vault=True,
    debt_total=Decimal("1000"), cover_rate_minimum=10000,
    cover_available=Decimal("250"), holds=Decimal("250"),
    issuer_exists=True, allow_clawback=True, no_freeze=False,
    mpt_issuance_exists=True, mpt_can_clawback=True,
    mpt_issuer_matches=True,
    apply_broker_resolves=True, apply_broker_exists=True,
    apply_vault_exists=True, apply_claw_ok=True,
    apply_claw_native=False,
    account_send_result="tesSUCCESS",
)


def claw_amount(s):
    """Return (error, Decimal|None). Mirrors determineClawAmount."""
    min_required = s["debt_total"] * Decimal(s["cover_rate_minimum"]) / Decimal(100000)
    max_claw = s["cover_available"] - min_required
    if max_claw <= 0:
        return "tecINSUFFICIENT_FUNDS", None
    if s["amount_kind"] is None or s["amount_value"] == 0:
        return None, max_claw
    if s["amount_value"] > max_claw:
        return None, max_claw
    return None, s["amount_value"]


def determine_broker_id(s):
    if s["broker_id"] is not None:
        return None, s["broker_id"]
    if s["amount_kind"] != "iou":
        return "tecINTERNAL", None
    if not s["pseudo_exists"]:
        return "tecNO_ENTRY", None
    if s["pseudo_has_broker_id"]:
        return None, "broker-from-pseudo"
    return "tecOBJECT_NOT_FOUND", None


def flow(**over):
    """Return (result, effects tuple, claw Decimal|None)."""
    s = dict(DEFAULTS)
    s.update(over)
    # Gate: macro feature first, then checkExtraFeatures chain.
    if not s["lending"]:
        return "temDISABLED", (), None
    vault_create_ok = s["mpt_v1"] and (
        not s["domain_present"] or s["perm_domains"])
    if not (s["single_vault"] and vault_create_ok):
        return "temDISABLED", (), None
    # Flags: no getFlagsMask override, so universal mask only.
    if s["flags"] & ~TF_UNIVERSAL:
        return "temINVALID_FLAG", (), None
    # Preflight, in source order.
    if s["broker_id"] is None and s["amount_kind"] is None:
        return "temINVALID", (), None
    if s["broker_id"] == "zero":
        return "temINVALID", (), None
    if s["amount_kind"] is not None:
        if s["amount_kind"] == "native":
            return "temBAD_AMOUNT", (), None
        if s["amount_value"] < 0:
            return "temBAD_AMOUNT", (), None
        # isLegalNet branch: unreachable for non-native amounts.
        if s["broker_id"] is None:
            if s["amount_kind"] == "mpt":
                return "temINVALID", (), None
            if s["amount_holder"] in ("account", "zero"):
                return "temINVALID", (), None
    # Preclaim, in source order.
    err, _broker = determine_broker_id(s)
    if err:
        return err, (), None
    if not s["broker_exists"]:
        return "tecNO_ENTRY", (), None
    if not s["vault_exists"]:
        return "tefBAD_LEDGER", (), None
    if s["vault_kind"] == "native":
        return "tecNO_PERMISSION", (), None
    if not s["vault_issuer_is_account"]:
        return "tecNO_PERMISSION", (), None
    if s["amount_kind"] is not None:
        if s["amount_kind"] == "iou" and s["amount_holder"] not in (
                "account", "pseudo"):
            return "tecWRONG_ASSET", (), None
        if not s["tx_asset_matches_vault"]:
            return "tecWRONG_ASSET", (), None
    err, claw = claw_amount(s)
    if err:
        return err, (), None
    if s["holds"] < claw:
        return "tecINTERNAL", (), None
    if not s["issuer_exists"]:
        return "tefBAD_LEDGER", (), None
    if s["vault_kind"] == "iou":
        if not s["allow_clawback"] or s["no_freeze"]:
            return "tecNO_PERMISSION", (), None
    elif s["vault_kind"] == "mpt":
        if not s["mpt_issuance_exists"]:
            return "tecOBJECT_NOT_FOUND", (), None
        if not s["mpt_can_clawback"]:
            return "tecNO_PERMISSION", (), None
        if not s["mpt_issuer_matches"]:
            return "tecINTERNAL", (), None
    # Apply: re-derive everything; failures collapse to tecINTERNAL.
    if not s["apply_broker_resolves"]:
        return "tecINTERNAL", (), None
    if not s["apply_broker_exists"]:
        return "tecINTERNAL", (), None
    if not s["apply_vault_exists"]:
        return "tecINTERNAL", (), None
    if not s["apply_claw_ok"]:
        return "tecINTERNAL", (), None
    if s["apply_claw_native"]:
        return "tecINTERNAL", (), None
    effects = (
        "cover_available_decrement",
        "update_broker_entry",
        "associate_asset",
        "account_send_pseudo_to_account_waive_transfer_fee",
    )
    return s["account_send_result"], effects, claw


def check(name, expected, **over):
    result, effects, claw = flow(**over)
    exp_result, exp_claw = expected
    ok = result == exp_result and (
        exp_claw is None or claw == Decimal(exp_claw))
    detail = f"result={result} claw={claw} effects={','.join(effects) or 'none'}"
    return {"case": name, "detail": detail, "pass": bool(ok)}


def check_effects(name, expected_effects, **over):
    result, effects, claw = flow(**over)
    ok = result == "tesSUCCESS" and effects == expected_effects
    detail = f"result={result} claw={claw} effects={','.join(effects) or 'none'}"
    return {"case": name, "detail": detail, "pass": bool(ok)}


def main():
    mpt = dict(amount_kind="mpt", vault_kind="mpt")
    cases = [
        check("format_broker_only_amount_absent_takes_max",
              ("tesSUCCESS", "150"), amount_kind=None),
        check("format_amount_only_iou_pseudo_holder_resolves_broker",
              ("tesSUCCESS", "40"), broker_id=None, amount_holder="pseudo"),
        check("gate_lending_off", ("temDISABLED", None), lending=False),
        check("gate_single_asset_vault_off", ("temDISABLED", None),
              single_vault=False),
        check("gate_mptokens_v1_off", ("temDISABLED", None), mpt_v1=False),
        check("gate_domain_present_permissioned_domains_off",
              ("temDISABLED", None), domain_present=True),
        check("flags_universal_only_passes", ("tesSUCCESS", "40"),
              flags=TF_UNIVERSAL),
        check("flags_non_universal_rejected", ("temINVALID_FLAG", None),
              flags=0x00010000),
        check("ordering_gate_before_flags", ("temDISABLED", None),
              lending=False, flags=0x00010000),
        check("preflight_neither_broker_nor_amount", ("temINVALID", None),
              broker_id=None, amount_kind=None),
        check("preflight_zero_broker_id", ("temINVALID", None),
              broker_id="zero", amount_kind=None),
        check("ordering_zero_broker_before_native_amount",
              ("temINVALID", None), broker_id="zero", amount_kind="native"),
        check("preflight_native_amount", ("temBAD_AMOUNT", None),
              amount_kind="native"),
        check("preflight_negative_iou_amount", ("temBAD_AMOUNT", None),
              amount_value=Decimal("-1")),
        check("preflight_zero_amount_takes_max", ("tesSUCCESS", "150"),
              amount_value=Decimal("0")),
        check("preflight_no_broker_mpt_amount", ("temINVALID", None),
              broker_id=None, **mpt),
        check("preflight_no_broker_holder_is_account", ("temINVALID", None),
              broker_id=None, amount_holder="account"),
        check("preflight_no_broker_holder_is_zero", ("temINVALID", None),
              broker_id=None, amount_holder="zero"),
        check("preclaim_no_broker_pseudo_missing", ("tecNO_ENTRY", None),
              broker_id=None, amount_holder="pseudo", pseudo_exists=False),
        check("preclaim_no_broker_pseudo_without_broker_id",
              ("tecOBJECT_NOT_FOUND", None), broker_id=None,
              amount_holder="other", pseudo_has_broker_id=False),
        check("preclaim_broker_missing", ("tecNO_ENTRY", None),
              broker_exists=False),
        check("preclaim_vault_missing", ("tefBAD_LEDGER", None),
              vault_exists=False),
        check("preclaim_vault_native_asset", ("tecNO_PERMISSION", None),
              vault_kind="native"),
        check("preclaim_account_not_vault_issuer",
              ("tecNO_PERMISSION", None), vault_issuer_is_account=False),
        check("preclaim_iou_holder_other_wrong_asset",
              ("tecWRONG_ASSET", None), amount_holder="other"),
        check("preclaim_iou_holder_pseudo_normalizes_to_account_issuer",
              ("tesSUCCESS", "40"), amount_holder="pseudo"),
        check("preclaim_iou_asset_mismatch", ("tecWRONG_ASSET", None),
              tx_asset_matches_vault=False),
        check("preclaim_mpt_amount_asset_match_passes",
              ("tesSUCCESS", "40"), **mpt),
        check("preclaim_mpt_amount_asset_mismatch",
              ("tecWRONG_ASSET", None), tx_asset_matches_vault=False, **mpt),
        check("claw_max_zero_at_minimum", ("tecINSUFFICIENT_FUNDS", None),
              cover_available=Decimal("100")),
        check("claw_max_negative_below_minimum",
              ("tecINSUFFICIENT_FUNDS", None),
              cover_available=Decimal("90")),
        check("claw_amount_equal_max", ("tesSUCCESS", "150"),
              amount_value=Decimal("150")),
        check("claw_amount_above_max_capped_not_rejected",
              ("tesSUCCESS", "150"), amount_value=Decimal("999")),
        check("claw_debt_zero_minimum_zero", ("tesSUCCESS", "250"),
              debt_total=Decimal("0"), amount_kind=None),
        check("preclaim_holds_below_claw_internal", ("tecINTERNAL", None),
              holds=Decimal("39")),
        check("preclaim_holds_equal_claw_passes", ("tesSUCCESS", "40"),
              holds=Decimal("40")),
        check("preclaim_issuer_account_missing", ("tefBAD_LEDGER", None),
              issuer_exists=False),
        check("preclaim_iou_clawback_not_allowed",
              ("tecNO_PERMISSION", None), allow_clawback=False),
        check("preclaim_iou_no_freeze_set", ("tecNO_PERMISSION", None),
              no_freeze=True),
        check("preclaim_mpt_issuance_missing",
              ("tecOBJECT_NOT_FOUND", None), mpt_issuance_exists=False, **mpt),
        check("preclaim_mpt_can_clawback_off", ("tecNO_PERMISSION", None),
              mpt_can_clawback=False, **mpt),
        check("preclaim_mpt_issuer_mismatch_internal",
              ("tecINTERNAL", None), mpt_issuer_matches=False, **mpt),
        check("ordering_holds_before_issuer_flags",
              ("tecINTERNAL", None), holds=Decimal("0"),
              allow_clawback=False),
        check_effects(
            "apply_success_effect_order_negative_space",
            ("cover_available_decrement", "update_broker_entry",
             "associate_asset",
             "account_send_pseudo_to_account_waive_transfer_fee")),
    ]
    # Apply-stage collapse and passthrough, appended in source order.
    cases += [
        check("apply_broker_unresolvable_internal", ("tecINTERNAL", None),
              apply_broker_resolves=False),
        check("apply_broker_missing_internal", ("tecINTERNAL", None),
              apply_broker_exists=False),
        check("apply_vault_missing_internal", ("tecINTERNAL", None),
              apply_vault_exists=False),
        check("apply_claw_unavailable_internal", ("tecINTERNAL", None),
              apply_claw_ok=False),
        check("apply_claw_native_internal", ("tecINTERNAL", None),
              apply_claw_native=True),
        check("apply_account_send_result_passthrough",
              ("tecFAILED_PROCESSING", "40"),
              account_send_result="tecFAILED_PROCESSING"),
    ]
    passed = sum(1 for c in cases if c["pass"])
    digest = hashlib.sha256(json.dumps(
        cases, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    out = {
        "pin": PIN,
        "passed": passed,
        "total": len(cases),
        "overall_pass": passed == len(cases),
        "digest": digest,
        "cases": cases,
    }
    print(json.dumps(out, sort_keys=True, indent=2))
    print(f"HARNESS PASS: {passed}/{len(cases)} cases passed",
          file=sys.stderr)
    print(f"digest: {digest}", file=sys.stderr)
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
