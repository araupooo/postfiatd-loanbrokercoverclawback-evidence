# LoanBrokerCoverClawback: source-reading evidence report

Pinned upstream commit: `0085a1ff885d6a446369cf73a4430f75af22be55`. All line numbers below were read from
that local pinned checkout with `grep -n` / direct reading; no other revision was consulted.

Labels: [FAKTA] = fact read directly from the pinned source, with a file:line citation. [ANALISIS] =
modelled inference drawn from those facts. [ESTIMASI] = numeric example computed from the modelled rules,
not observed on any ledger. The companion harness (`harness/model.py`) is a synthetic branch model: it does
not execute postfiatd, opens no ledger, and observes no ledger state. Every "result" attributed to the
harness is a modelled result code, not a transaction outcome.

Path shorthands used in citations: `CPP` = `src/xrpld/app/tx/detail/LoanBrokerCoverClawback.cpp`, `HDR` =
`src/xrpld/app/tx/detail/LoanBrokerCoverClawback.h`, `MACRO` =
`include/xrpl/protocol/detail/transactions.macro`, `LEDGER` =
`include/xrpl/protocol/detail/ledger_entries.macro`, `TERH` = `include/xrpl/protocol/TER.h`.

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttLOAN_BROKER_COVER_CLAWBACK`, numeric type 78, described as clawing back
  First Loss Capital from a Loan Broker to the issuer of the capital (MACRO:1005-1010).
- [FAKTA] It is `Delegation::delegatable`, gated on `featureLendingProtocol`, and carries the `noPriv`
  privilege marker (MACRO:1011-1013).
- [FAKTA] Both transaction-specific fields are optional: `sfLoanBrokerID` is `soeOPTIONAL` and `sfAmount` is
  `soeOPTIONAL` with `soeMPTSupported`, so an MPT amount is format-legal (MACRO:1014-1015). There is no
  destination field in the template.
- [FAKTA] The class derives from `Transactor`, uses the `Normal` consequences factory, and declares
  `checkExtraFeatures`, `preflight`, `preclaim`, and `doApply` (HDR:8-27). It declares no `getFlagsMask`
  override (HDR:8-28).
- [FAKTA] Because there is no flag-mask override, the base-class mask applies: `Transactor::getFlagsMask`
  returns `tfUniversalMask` (`src/xrpld/app/tx/detail/Transactor.cpp:303-306`), where `tfUniversal` is only
  `tfFullyCanonicalSig | tfInnerBatchTxn` (`include/xrpl/protocol/TxFlags.h:60-63`). Any other flag bit is
  rejected with `temINVALID_FLAG` in the generic preflight (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`).
- [FAKTA] Gate order in `invokePreflight` is: macro feature first, then `checkExtraFeatures`, then generic
  flag/account checks, then the transaction's own `preflight`
  (`src/xrpld/app/tx/detail/Transactor.h:412-435`). A disabled macro feature or a false extra- features
  check both yield `temDISABLED` (Transactor.h:419-423).
- [FAKTA] `checkExtraFeatures` delegates to `checkLendingProtocolDependencies` (CPP:9-13), which requires
  `featureSingleAssetVault` and `VaultCreate::checkExtraFeatures`
  (`src/xrpld/app/misc/detail/LendingHelpers.cpp:7-12`).
- [FAKTA] `VaultCreate::checkExtraFeatures` additionally requires `featureMPTokensV1`, and requires
  `featurePermissionedDomains` if `sfDomainID` is present (`src/xrpld/app/tx/detail/VaultCreate.cpp:40-50`).
- [ANALISIS] The `sfDomainID` sub-gate is inherited baggage for this type: the template at MACRO:1014-1015
  has no `sfDomainID` field, so a well-formed LoanBrokerCoverClawback cannot present one. The harness still
  models the branch because the helper contains it.
- [FAKTA] The four features are all `Supported::yes` with `VoteBehavior::DefaultNo`: LendingProtocol,
  SingleAssetVault, PermissionedDomains, MPTokensV1
  (`include/xrpl/protocol/detail/features.macro:36,52,59,64`).
- [FAKTA] This type is on the Batch disabled list: `ttLOAN_BROKER_COVER_CLAWBACK` appears in
  `disabledTxTypes` (`src/xrpld/app/tx/detail/Batch.h:59-75`), so it cannot run as a Batch inner
  transaction.
- [FAKTA] Ledger entries read by the transactor: `ltLOAN_BROKER` (0x0088) with required `sfVaultID`,
  `sfAccount`, `sfOwner` and defaulted `sfDebtTotal`, `sfCoverAvailable`, `sfCoverRateMinimum`
  (LEDGER:535-552); `ltVAULT` (0x0084) with required `sfAsset` (LEDGER:494-510); `ltACCOUNT_ROOT` (0x0061)
  whose optional `sfLoanBrokerID` marks a broker pseudo-account (LEDGER:148-173); `ltMPTOKEN_ISSUANCE`
  (0x007e) with required `sfIssuer` (LEDGER:407-420).

## A2. Preflight

Preflight reads only the two optional fields (CPP:18-19) and checks, in this exact order:

- [FAKTA] Neither `sfLoanBrokerID` nor `sfAmount` present returns `temINVALID` (CPP:21-22). At least one
  must be supplied.
- [FAKTA] A present but zero `sfLoanBrokerID` returns `temINVALID` (CPP:24-25), and this is checked before
  any amount validation, so a zero broker ID with a native amount still yields `temINVALID`, not
  `temBAD_AMOUNT` (CPP:24-31 ordering).
- [FAKTA] A native (XRP) amount returns `temBAD_AMOUNT`, because XRP has no counterparty to claw back from
  (CPP:27-31).
- [FAKTA] A negative amount returns `temBAD_AMOUNT`; zero is explicitly allowed and means "take it all" down
  to the minimum cover (CPP:33-35).
- [FAKTA] A non-legal-net amount returns `temBAD_AMOUNT`, marked redundant / coverage-excluded in the source
  (CPP:37-39). [ANALISIS] `isLegalNet` is true for every non-native amount
  (`include/xrpl/protocol/STAmount.h:632-636`), and native amounts already returned above, so this branch is
  unreachable as written.
- [FAKTA] Only when no broker ID is present do the amount-shape checks tighten: an MPT amount without a
  broker ID returns `temINVALID` (CPP:41-44), and an IOU amount whose issuer/holder is the submitting
  account or the zero account returns `temINVALID` (CPP:46-52). With a broker ID present, neither
  restriction applies at preflight.
- [FAKTA] Otherwise preflight returns `tesSUCCESS` (CPP:56). It does not check that the broker exists, that
  the account is the asset issuer, or that any cover is available; those are preclaim checks.

## A3. Preclaim

- [FAKTA] Preclaim first resolves the broker ID via `determineBrokerID` and returns its error unchanged on
  failure (CPP:212-216). A supplied broker ID is used as-is (CPP:64-65).
- [FAKTA] Without a supplied ID, the amount must be an IOU; anything else is `tecINTERNAL`, commented as
  something preflight should have rejected (CPP:70-72). The amount's issuer is treated as the candidate
  broker pseudo-account (CPP:83-84): if that account does not exist the result is `tecNO_ENTRY` (CPP:87-88);
  if it exists and carries `sfLoanBrokerID`, that ID is the answer (CPP:93-94); if it exists without one,
  the result is `tecOBJECT_NOT_FOUND` (CPP:96-98), even if it is a different kind of pseudo-account.
- [FAKTA] A missing LoanBroker entry returns `tecNO_ENTRY` (CPP:219-224). The broker pseudo-account ID is
  the entry's `sfAccount` (CPP:226).
- [FAKTA] A missing Vault entry for the broker's `sfVaultID` returns `tefBAD_LEDGER` (CPP:228-235), a fatal-
  ledger code, not a tec code.
- [FAKTA] A native vault asset returns `tecNO_PERMISSION` (CPP:239-243), checked before the issuer identity
  check.
- [FAKTA] Only the issuer of the vault asset may claw back: if `vaultAsset.getIssuer()` differs from the
  submitting account, the result is `tecNO_PERMISSION` (CPP:245-251).
- [FAKTA] If an amount is present, `determineAsset` normalizes it (CPP:253-259): an MPT amount is taken as-
  is (CPP:109-110); an IOU whose holder is the submitting account is taken as-is (CPP:118-121); an IOU whose
  holder is the broker pseudo-account is rewritten to the same currency issued by the submitting account
  (CPP:122-127); an IOU held by anyone else returns `tecWRONG_ASSET` (CPP:128-129). A normalized asset that
  still differs from the vault asset also returns `tecWRONG_ASSET` (CPP:260-265). With no amount, this whole
  asset check is skipped (CPP:253).
- [FAKTA] The claw amount comes from `determineClawAmount` (CPP:268-275). The minimum required cover is
  `tenthBipsOfValue(sfDebtTotal, sfCoverRateMinimum)` with the rounding mode forced upward, and the maximum
  claw is `sfCoverAvailable` minus that minimum, rounded downward (CPP:138-146). `tenthBipsOfValue` divides
  by 100,000 (`include/xrpl/protocol/Protocol.h:106-107,126-131`).
- [FAKTA] If the maximum claw is zero or negative, the result is `tecINSUFFICIENT_FUNDS` (CPP:147-148):
  cover at or below the minimum cannot be clawed at all, however small the request.
- [FAKTA] An absent or zero amount claws the full maximum (CPP:153-154). A requested amount above the
  maximum is silently capped to the maximum, not rejected (CPP:155-157). A requested amount at or below the
  maximum is used as-is, re-denominated in the vault asset (CPP:158).
- [ESTIMASI] Example: debt 1000, minimum rate 10000 tenth-bips (10%), cover available 250. Minimum cover is
  100, maximum claw is 150; requesting 999 claws 150, requesting 40 claws 40, and requesting 0 or omitting
  the amount claws 150. At cover 100 the maximum is 0 and the result is `tecINSUFFICIENT_FUNDS`.
- [FAKTA] The pseudo-account's actual holding of the vault asset (ignoring freeze and authorization) must be
  at least the claw amount, else `tecINTERNAL` (CPP:280-287). Equality passes, since the test is strict
  less-than.
- [FAKTA] A missing issuer account entry returns `tefBAD_LEDGER` (CPP:290-298). This is checked after the
  holdings check, so a short holding masks a missing issuer entry.
- [FAKTA] The final permission check dispatches on the vault asset kind (CPP:300-304). For an IOU, the
  issuer must have `lsfAllowTrustLineClawback` set and `lsfNoFreeze` unset, else `tecNO_PERMISSION`
  (CPP:175-182). Those flags are 0x80000000 and 0x00200000 on the account root
  (`include/xrpl/protocol/LedgerFormats.h:132,150-151`).
- [FAKTA] For an MPT, the issuance entry must exist (`tecOBJECT_NOT_FOUND` if not, CPP:191-195), must carry
  `lsfMPTCanClawback` (0x00000040) else `tecNO_PERMISSION` (CPP:197-198; LedgerFormats.h:189), and its
  `sfIssuer` must match the issuer account else `tecINTERNAL` (CPP:200-202).

## A4. Apply: re-derivation and internal-error collapse

- [FAKTA] `doApply` re-derives the broker ID, re-reads the broker and vault entries, and recomputes the claw
  amount from current state rather than trusting preclaim (CPP:310-334).
- [FAKTA] Every re-derivation failure in apply collapses to `tecINTERNAL`: unresolvable broker ID
  (CPP:312-314), missing broker entry (CPP:318-320), missing vault (CPP:324-326), unavailable claw amount
  (CPP:330-333), and a native claw amount (CPP:335-337). None of the distinct preclaim codes (`tecNO_ENTRY`,
  `tefBAD_LEDGER`, `tecINSUFFICIENT_FUNDS`) can surface from these apply branches.
- [ANALISIS] Apply performs no second issuer, asset-match, holdings, or clawback-permission check; it relies
  on preclaim having run against the same ledger view. The only apply-only guard is the native-claw paranoia
  check at CPP:335-337.

## A5. Apply: effects and their order

- [FAKTA] Effects happen in this order: `sfCoverAvailable` on the broker entry is decremented by the claw
  amount (CPP:339-340), the broker entry is written back with `view().update` (CPP:341), `associateAsset` is
  called on the broker entry with the vault asset (CPP:343), and finally `accountSend` transfers the claw
  amount from the broker pseudo-account to the submitting account with `WaiveTransferFee::Yes`
  (CPP:345-347).
- [FAKTA] The return value of `doApply` is exactly the return value of `accountSend` (CPP:346-347); there is
  no remapping.
- [ANALISIS] Negative space: the transactor never credits a third-party destination (there is no destination
  field, MACRO:1014-1015), never modifies the Vault entry's totals, never changes `sfDebtTotal` or
  `sfCoverRateMinimum`, and never deletes the broker entry. The cover decrement is issued before the
  transfer, so the modelled effect order matters if the transfer returns an error code.

## A6. Result codes and negative cases

- [FAKTA] Codes this transactor can return, with numeric values from TERH: `tesSUCCESS` 0 (TERH:244);
  `temBAD_AMOUNT` and `temINVALID` and `temDISABLED` and `temINVALID_FLAG` in the tem range starting at
  `temMALFORMED` -299 (TERH:86-114); `tefBAD_LEDGER` in the tef range starting at `tefFAILURE` -199
  (TERH:164-170); `tecNO_PERMISSION` 139, `tecNO_ENTRY` 140, `tecINTERNAL` 144, `tecINSUFFICIENT_FUNDS` 159,
  `tecOBJECT_NOT_FOUND` 160, `tecWRONG_ASSET` 194 (TERH:305-360).
- [ANALISIS] Negative-case summary, in the order a submitter meets them: feature off at any of the three
  gate layers gives `temDISABLED`; a non-universal flag gives `temINVALID_FLAG`; neither field, a zero
  broker ID, a broker-less MPT amount, or a broker-less IOU naming the submitter or zero as holder gives
  `temINVALID`; a native or negative amount gives `temBAD_AMOUNT`; an unresolvable pseudo-account gives
  `tecNO_ENTRY` or `tecOBJECT_NOT_FOUND`; a missing broker gives `tecNO_ENTRY`; a missing vault or issuer
  entry gives `tefBAD_LEDGER`; a native vault asset, a non- issuer submitter, or missing clawback permission
  gives `tecNO_PERMISSION`; a mismatched amount asset gives `tecWRONG_ASSET`; cover at or below the minimum
  gives `tecINSUFFICIENT_FUNDS`; a short pseudo-account holding gives `tecINTERNAL`; and every apply-stage
  surprise gives `tecINTERNAL`.
- [ANALISIS] Two behaviours are easy to misread. First, asking for more than the maximum is not an error: it
  is capped (CPP:156-157). Second, omitting the amount is not "claw nothing": with a broker ID it claws the
  full maximum (CPP:153-154), and omitting both fields is the only fully- empty form, rejected at CPP:21-22.

## A7. Limitations

- [ANALISIS] This report is a source reading of one pinned commit. It does not execute postfiatd, submit a
  transaction, or observe a ledger; generic machinery (fee, sequence, signature, invariants, `accountSend`
  internals, `accountHolds` internals) is cited only where this transactor's own branches depend on it.
- [ANALISIS] The harness models amounts as exact decimals. The source computes the minimum cover and maximum
  claw with `Number` rounding-mode guards (upward, then downward; CPP:139-145), so last- digit behaviour at
  Number precision boundaries is described by direction only, not reproduced digit-for-digit.
- [ANALISIS] The harness models the inherited `sfDomainID` sub-gate even though the transaction template
  cannot present that field; that case verifies the helper's branch, not a reachable transaction shape.
- [ANALISIS] Apply-stage `tecINTERNAL` cases are modelled by forcing the re-derivation to fail after a
  passing preclaim. In a single consistent ledger view those branches are coverage-excluded in the source
  (CPP:314,320,326,333,337); the model verifies the code mapping, not a reachable ledger state.
