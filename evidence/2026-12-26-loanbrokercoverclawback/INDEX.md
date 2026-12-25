# Claim index: LoanBrokerCoverClawback

Pinned upstream commit: `0085a1ff885d6a446369cf73a4430f75af22be55`.
Citations are file:line in that pinned checkout (paths abbreviated to
file name; full paths are given in REPORT.md). The harness is a
synthetic branch model and does not execute postfiatd; "Expected" is
the modelled result the harness asserts for that case. Numeric
examples use debt 1000, minimum cover rate 10000 tenth-bips (10%),
cover available 250, hence minimum cover 100 and maximum claw 150,
unless the case name says otherwise.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| format broker only amount absent takes max | LoanBrokerCoverClawback.cpp:153-154; `format_broker_only_amount_absent_takes_max` | tesSUCCESS, claw=150 (full maximum) | verified |
| format amount only iou pseudo holder resolves broker | LoanBrokerCoverClawback.cpp:83-94; `format_amount_only_iou_pseudo_holder_resolves_broker` | tesSUCCESS, claw=40 | verified |
| gate lending off | transactions.macro:1010-1012; Transactor.h:419-420; `gate_lending_off` | temDISABLED | verified |
| gate single asset vault off | LoanBrokerCoverClawback.cpp:9-13; LendingHelpers.cpp:7-12; `gate_single_asset_vault_off` | temDISABLED | verified |
| gate mptokens v1 off | VaultCreate.cpp:40-43; `gate_mptokens_v1_off` | temDISABLED | verified |
| gate domain present permissioned domains off | VaultCreate.cpp:45-47; `gate_domain_present_permissioned_domains_off` | temDISABLED (helper branch; field absent from template) | verified |
| flags universal only passes | TxFlags.h:60-63; Transactor.cpp:303-306; `flags_universal_only_passes` | tesSUCCESS, claw=40 | verified |
| flags non universal rejected | Transactor.cpp:87-93; `flags_non_universal_rejected` | temINVALID_FLAG | verified |
| ordering gate before flags | Transactor.h:419-425; `ordering_gate_before_flags` | temDISABLED (gate precedes flag check) | verified |
| preflight neither broker nor amount | LoanBrokerCoverClawback.cpp:21-22; `preflight_neither_broker_nor_amount` | temINVALID | verified |
| preflight zero broker id | LoanBrokerCoverClawback.cpp:24-25; `preflight_zero_broker_id` | temINVALID | verified |
| ordering zero broker before native amount | LoanBrokerCoverClawback.cpp:24-31; `ordering_zero_broker_before_native_amount` | temINVALID (broker check precedes amount check) | verified |
| preflight native amount | LoanBrokerCoverClawback.cpp:27-31; `preflight_native_amount` | temBAD_AMOUNT | verified |
| preflight negative iou amount | LoanBrokerCoverClawback.cpp:33-35; `preflight_negative_iou_amount` | temBAD_AMOUNT | verified |
| preflight zero amount takes max | LoanBrokerCoverClawback.cpp:33-34,153-154; `preflight_zero_amount_takes_max` | tesSUCCESS, claw=150 | verified |
| preflight no broker mpt amount | LoanBrokerCoverClawback.cpp:41-44; `preflight_no_broker_mpt_amount` | temINVALID | verified |
| preflight no broker holder is account | LoanBrokerCoverClawback.cpp:46-52; `preflight_no_broker_holder_is_account` | temINVALID | verified |
| preflight no broker holder is zero | LoanBrokerCoverClawback.cpp:50-52; `preflight_no_broker_holder_is_zero` | temINVALID | verified |
| preclaim no broker pseudo missing | LoanBrokerCoverClawback.cpp:83-88; `preclaim_no_broker_pseudo_missing` | tecNO_ENTRY | verified |
| preclaim no broker pseudo without broker id | LoanBrokerCoverClawback.cpp:93-98; `preclaim_no_broker_pseudo_without_broker_id` | tecOBJECT_NOT_FOUND | verified |
| preclaim broker missing | LoanBrokerCoverClawback.cpp:219-224; `preclaim_broker_missing` | tecNO_ENTRY | verified |
| preclaim vault missing | LoanBrokerCoverClawback.cpp:228-235; `preclaim_vault_missing` | tefBAD_LEDGER | verified |
| preclaim vault native asset | LoanBrokerCoverClawback.cpp:239-243; `preclaim_vault_native_asset` | tecNO_PERMISSION | verified |
| preclaim account not vault issuer | LoanBrokerCoverClawback.cpp:245-251; `preclaim_account_not_vault_issuer` | tecNO_PERMISSION | verified |
| preclaim iou holder other wrong asset | LoanBrokerCoverClawback.cpp:122-129; `preclaim_iou_holder_other_wrong_asset` | tecWRONG_ASSET | verified |
| preclaim iou holder pseudo normalizes to account issuer | LoanBrokerCoverClawback.cpp:122-127; `preclaim_iou_holder_pseudo_normalizes_to_account_issuer` | tesSUCCESS, claw=40 | verified |
| preclaim iou asset mismatch | LoanBrokerCoverClawback.cpp:260-265; `preclaim_iou_asset_mismatch` | tecWRONG_ASSET | verified |
| preclaim mpt amount asset match passes | LoanBrokerCoverClawback.cpp:109-110,184-205; `preclaim_mpt_amount_asset_match_passes` | tesSUCCESS, claw=40 | verified |
| preclaim mpt amount asset mismatch | LoanBrokerCoverClawback.cpp:260-265; `preclaim_mpt_amount_asset_mismatch` | tecWRONG_ASSET | verified |
| claw max zero at minimum | LoanBrokerCoverClawback.cpp:138-148; `claw_max_zero_at_minimum` | tecINSUFFICIENT_FUNDS | verified |
| claw max negative below minimum | LoanBrokerCoverClawback.cpp:145-148; `claw_max_negative_below_minimum` | tecINSUFFICIENT_FUNDS | verified |
| claw amount equal max | LoanBrokerCoverClawback.cpp:155-158; `claw_amount_equal_max` | tesSUCCESS, claw=150 | verified |
| claw amount above max capped not rejected | LoanBrokerCoverClawback.cpp:156-157; `claw_amount_above_max_capped_not_rejected` | tesSUCCESS, claw=150 (capped) | verified |
| claw debt zero minimum zero | LoanBrokerCoverClawback.cpp:141-154; `claw_debt_zero_minimum_zero` | tesSUCCESS, claw=250 | verified |
| preclaim holds below claw internal | LoanBrokerCoverClawback.cpp:280-287; `preclaim_holds_below_claw_internal` | tecINTERNAL | verified |
| preclaim holds equal claw passes | LoanBrokerCoverClawback.cpp:280-287; `preclaim_holds_equal_claw_passes` | tesSUCCESS, claw=40 | verified |
| preclaim issuer account missing | LoanBrokerCoverClawback.cpp:290-298; `preclaim_issuer_account_missing` | tefBAD_LEDGER | verified |
| preclaim iou clawback not allowed | LoanBrokerCoverClawback.cpp:175-182; `preclaim_iou_clawback_not_allowed` | tecNO_PERMISSION | verified |
| preclaim iou no freeze set | LoanBrokerCoverClawback.cpp:177-179; `preclaim_iou_no_freeze_set` | tecNO_PERMISSION | verified |
| preclaim mpt issuance missing | LoanBrokerCoverClawback.cpp:191-195; `preclaim_mpt_issuance_missing` | tecOBJECT_NOT_FOUND | verified |
| preclaim mpt can clawback off | LoanBrokerCoverClawback.cpp:197-198; `preclaim_mpt_can_clawback_off` | tecNO_PERMISSION | verified |
| preclaim mpt issuer mismatch internal | LoanBrokerCoverClawback.cpp:200-202; `preclaim_mpt_issuer_mismatch_internal` | tecINTERNAL | verified |
| ordering holds before issuer flags | LoanBrokerCoverClawback.cpp:280-304; `ordering_holds_before_issuer_flags` | tecINTERNAL (holdings precede permission helper) | verified |
| apply success effect order negative space | LoanBrokerCoverClawback.cpp:339-347; `apply_success_effect_order_negative_space` | tesSUCCESS; effects cover-decrement, broker update, associateAsset, accountSend (waive fee), nothing else | verified |
| apply broker unresolvable internal | LoanBrokerCoverClawback.cpp:312-314; `apply_broker_unresolvable_internal` | tecINTERNAL, no effects | verified |
| apply broker missing internal | LoanBrokerCoverClawback.cpp:318-320; `apply_broker_missing_internal` | tecINTERNAL, no effects | verified |
| apply vault missing internal | LoanBrokerCoverClawback.cpp:324-326; `apply_vault_missing_internal` | tecINTERNAL, no effects | verified |
| apply claw unavailable internal | LoanBrokerCoverClawback.cpp:330-333; `apply_claw_unavailable_internal` | tecINTERNAL, no effects | verified |
| apply claw native internal | LoanBrokerCoverClawback.cpp:335-337; `apply_claw_native_internal` | tecINTERNAL, no effects | verified |
| apply account send result passthrough | LoanBrokerCoverClawback.cpp:345-347; `apply_account_send_result_passthrough` | tecFAILED_PROCESSING (accountSend result, unremapped) | verified |
