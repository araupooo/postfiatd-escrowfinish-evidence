# EscrowFinish — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation below was taken
from a local checkout of that commit with `grep -n` / direct reading; no other source was used for line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation (source-proven). [ANALISIS] is modelled inference
about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a measured value. The accompanying
harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and links no upstream code, and observes no ledger.
It mirrors branch order only. Section A8 separates what is source-proven, what is only modelled, and what is unproven / not
executed. Unlike a minimal transactor, this one overrides seven hooks (`checkExtraFeatures`, `getFlagsMask`, `preflight`,
`preflightSigValidated`, `calculateBaseFee`, `preclaim`, `doApply`), so the case count is reached through format, gate, flag,
pairing, fee-boundary, credential, token-helper, time-boundary, crypto-condition, directory, and ordering permutations of the
branches the source actually contains, never through invented branches.

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttESCROW_FINISH`, numeric type 2, handled by class `EscrowFinish`
  (`include/xrpl/protocol/detail/transactions.macro:80`). The macro comment states the type completes an existing escrow
  (`include/xrpl/protocol/detail/transactions.macro:79`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable` (`include/xrpl/protocol/detail/transactions.macro:81`), gives it
  amendment `uint256{}` (`include/xrpl/protocol/detail/transactions.macro:82`), and assigns `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:83`).
- [FAKTA] The type-specific format lists required `sfOwner` and `sfOfferSequence`, and optional `sfFulfillment`, `sfCondition`, and
  `sfCredentialIDs` (`include/xrpl/protocol/detail/transactions.macro:84-90`).
- [FAKTA] Type-specific field codes: `sfOwner` ACCOUNT code 2 (`include/xrpl/protocol/detail/sfields.macro:325`), `sfOfferSequence`
  UINT32 code 25 (`include/xrpl/protocol/detail/sfields.macro:93`), `sfFulfillment` VL code 16 and `sfCondition` VL code 17
  (`include/xrpl/protocol/detail/sfields.macro:305-306`), and `sfCredentialIDs` VECTOR256 code 5
  (`include/xrpl/protocol/detail/sfields.macro:356`).
- [FAKTA] The common fields shared by all transaction formats are added to the type-specific fields
  (`src/libxrpl/protocol/TxFormats.cpp:58-60`): required `sfTransactionType`, `sfAccount`, `sfSequence`, `sfFee`, and
  `sfSigningPubKey`, and optional `sfFlags`, `sfSourceTag`, `sfPreviousTxnID`, `sfLastLedgerSequence`, `sfAccountTxnID`,
  `sfOperationLimit`, `sfMemos`, `sfTicketSequence`, `sfTxnSignature`, `sfSigners`, `sfNetworkID`, and `sfDelegate`
  (`src/libxrpl/protocol/TxFormats.cpp:32-50`).
- [FAKTA] Common field codes include `sfTransactionType` UINT16 code 2 (`include/xrpl/protocol/detail/sfields.macro:51`), `sfFlags`
  UINT32 code 2 and `sfSourceTag` UINT32 code 3 and `sfSequence` UINT32 code 4 (`include/xrpl/protocol/detail/sfields.macro:68-70`),
  `sfNetworkID` UINT32 code 1 (`include/xrpl/protocol/detail/sfields.macro:67`), `sfLastLedgerSequence` UINT32 code 27
  (`include/xrpl/protocol/detail/sfields.macro:95`), `sfOperationLimit` UINT32 code 29
  (`include/xrpl/protocol/detail/sfields.macro:97`), and `sfTicketSequence` UINT32 code 41
  (`include/xrpl/protocol/detail/sfields.macro:109`).
- [FAKTA] Further common codes: `sfPreviousTxnID` UINT256 code 5 (`include/xrpl/protocol/detail/sfields.macro:189`),
  `sfAccountTxnID` UINT256 code 9 (`include/xrpl/protocol/detail/sfields.macro:193`), `sfFee` AMOUNT code 8
  (`include/xrpl/protocol/detail/sfields.macro:259`), `sfSigningPubKey` VL code 3 and `sfTxnSignature` VL code 4
  (`include/xrpl/protocol/detail/sfields.macro:291-292`), `sfAccount` ACCOUNT code 1 and `sfDelegate` ACCOUNT code 12
  (`include/xrpl/protocol/detail/sfields.macro:324`, `include/xrpl/protocol/detail/sfields.macro:335`), `sfSigners` ARRAY code 3
  (`include/xrpl/protocol/detail/sfields.macro:420`), and `sfMemos` ARRAY code 9 (`include/xrpl/protocol/detail/sfields.macro:426`).
- [ANALISIS] There is no destination, amount, or asset field in this transaction's format: the caller names only the escrow owner
  and the sequence that created it, plus the optional condition material. Destination, amount, times, and condition are all read
  from the stored entry, so a caller cannot redirect or resize a finish.
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-94`); a missing
  required field, including `sfOwner` or `sfOfferSequence`, is therefore rejected before any result code exists.
- [ANALISIS] The harness labels that outcome `format_rejected`; it is a modelling label, not a TER from the source.
- [FAKTA] There is no type-level feature gate. The amendment slot is `uint256{}`
  (`include/xrpl/protocol/detail/transactions.macro:82`), and `getTxFeature` returns no feature when the stored value is `uint256{}`
  (`src/libxrpl/protocol/Permissions.cpp:158-160`). Generic preflight returns `temDISABLED` from the type slot only when a feature
  exists and is not enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`), so that return cannot fire for this type.
- [FAKTA] There is, however, a second gate: the class overrides `checkExtraFeatures`
  (`src/xrpld/app/tx/detail/Escrow.h:63-64`), returning true only when `sfCredentialIDs` is absent or `featureCredentials` is enabled
  (`src/xrpld/app/tx/detail/Escrow.cpp:635-640`). Generic preflight maps a false return to `temDISABLED`
  (`src/xrpld/app/tx/detail/Transactor.h:422-423`). `featureCredentials` is declared as a supported, default-yes feature
  (`include/xrpl/protocol/detail/features.macro:61`).
- [ANALISIS] `temDISABLED` is therefore reachable for this type, but only through the credential field, never through the type slot.
  A finish carrying no `sfCredentialIDs` passes this gate in every amendment state.
- [FAKTA] The class also overrides `getFlagsMask` (`src/xrpld/app/tx/detail/Escrow.h:66-67`): it returns `tfUniversalMask` when
  `fix1543` is enabled and 0 otherwise, with the comment that 0 means "Allow any flags"
  (`src/xrpld/app/tx/detail/Escrow.cpp:642-647`). `fix1543` is declared as a supported, default-yes fix
  (`include/xrpl/protocol/detail/features.macro:121`).
- [FAKTA] `tfUniversal` is `tfFullyCanonicalSig | tfInnerBatchTxn` and `tfUniversalMask` is `~tfUniversal`
  (`include/xrpl/protocol/TxFlags.h:60-63`). Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is
  nonzero (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`).
- [ESTIMASI] `tfUniversal` evaluates to `0xC0000000` and the mask to `0x3FFFFFFF`. With `fix1543` enabled, flags `0x00000001`,
  `0x20000000`, and `0xFFFFFFFF` intersect the mask and are rejected, while `0x00000000`, `0x80000000`, `0x40000000`, and
  `0xC0000000` pass the mask check. With `fix1543` disabled the mask is 0, so every flag value passes the mask check.
- [FAKTA] Separately, `preflight1` returns `temINVALID_FLAG` when `tfInnerBatchTxn` is set but `featureBatch` is not enabled
  (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`), and returns `temMALFORMED` when `sfTicketSequence` is present but
  `featureTicketBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:168-172`). The harness models the inner-batch check;
  it does not model the ticket-field check (A8).
- [ANALISIS] The inner-batch check is independent of `fix1543`: even in the allow-any-flags state, an inner-batch flag without
  `featureBatch` is still `temINVALID_FLAG`, because that check lives in generic `preflight1`, not in the mask.
- [FAKTA] Generic preflight order is type feature, `checkExtraFeatures`, `preflight1` (with this class's flag mask), the
  transactor's own `preflight`, `preflight2`, then `preflightSigValidated` (`src/xrpld/app/tx/detail/Transactor.h:416-434`).
- [FAKTA] The class uses the `Normal` consequences factory (`src/xrpld/app/tx/detail/Escrow.h:57`), derives directly from
  `Transactor` (`src/xrpld/app/tx/detail/Escrow.h:54`), and declares exactly the seven hooks named at the top
  (`src/xrpld/app/tx/detail/Escrow.h:63-82`).
- [FAKTA] `noPriv` is privilege value `0x0000`, meaning the transaction can perform none of the enumerated privileged operations
  (`src/xrpld/app/tx/detail/InvariantCheck.cpp:68-70`).
- [ANALISIS] Delegation is permitted for this type (`include/xrpl/protocol/detail/transactions.macro:81`), and the generic
  delegation check allows delegation for a type with no required amendment regardless of the delegate fix state
  (`src/libxrpl/protocol/Permissions.cpp:182-188`). The harness does not model delegation execution (A8).
- [FAKTA] The ledger entry it finishes is `ltESCROW`, code `0x0075` (`include/xrpl/protocol/detail/ledger_entries.macro:347`), with
  required `sfAccount`, `sfDestination`, `sfAmount`, `sfOwnerNode`, `sfPreviousTxnID`, and `sfPreviousTxnLgrSeq`, and optional
  `sfSequence`, `sfCondition`, `sfCancelAfter`, `sfFinishAfter`, `sfSourceTag`, `sfDestinationTag`, `sfDestinationNode`,
  `sfTransferRate`, and `sfIssuerNode` (`include/xrpl/protocol/detail/ledger_entries.macro:348-363`).
- [FAKTA] Escrow-entry field codes include `sfAmount` AMOUNT code 1 and `sfBalance` AMOUNT code 2
  (`include/xrpl/protocol/detail/sfields.macro:252-253`), `sfDestination` ACCOUNT code 3
  (`include/xrpl/protocol/detail/sfields.macro:326`), `sfCancelAfter` UINT32 code 36 and `sfFinishAfter` UINT32 code 37
  (`include/xrpl/protocol/detail/sfields.macro:104-105`), `sfTransferRate` UINT32 code 11
  (`include/xrpl/protocol/detail/sfields.macro:77`), `sfOwnerNode` UINT64 code 4 (`include/xrpl/protocol/detail/sfields.macro:142`),
  `sfDestinationNode` UINT64 code 9 (`include/xrpl/protocol/detail/sfields.macro:147`), and `sfIssuerNode` UINT64 code 27
  (`include/xrpl/protocol/detail/sfields.macro:165`).
- [FAKTA] The entry key is `keylet::escrow(src, seq)`, hashing the source account and sequence under the ESCROW namespace into an
  `ltESCROW` key (`src/libxrpl/protocol/Indexes.cpp:397-400`). Identity is therefore the pair (owner, sequence) named by `sfOwner`
  and `sfOfferSequence`.
- [ANALISIS] Note the naming overlap: `sfOfferSequence` here names the sequence of the escrow-creating transaction, not an offer.
  The field is shared; the namespace in the key is what separates an escrow from an offer at the same sequence.

## A2. Preflight, preflightSigValidated, and base fee

- [FAKTA] `EscrowFinish::preflight` has exactly one check: it reads the optional `sfCondition` and `sfFulfillment` fields and
  returns `temMALFORMED` when exactly one of them is present (`src/xrpld/app/tx/detail/Escrow.cpp:649-658`); otherwise it returns
  `tesSUCCESS` (`src/xrpld/app/tx/detail/Escrow.cpp:660`).
- [ANALISIS] Own preflight is a pairing check only. It does not deserialize either blob, does not compare the condition against the
  stored entry (it reads no ledger state), and does not check times. Both-absent and both-present pass identically.
- [FAKTA] `preflightSigValidated` runs after `preflight2` in generic order
  (`src/xrpld/app/tx/detail/Transactor.h:431-434`). When both condition and fulfillment are present and the hash router holds
  neither cached flag for the transaction ID, it evaluates the pair and caches `SF_CF_VALID` or `SF_CF_INVALID`
  (`src/xrpld/app/tx/detail/Escrow.cpp:663-686`). The two flags are private hash-router bits
  (`src/xrpld/app/tx/detail/Escrow.cpp:39-43`), and the source comments that whether the check passes "isn't important in
  preflight" (`src/xrpld/app/tx/detail/Escrow.cpp:676-678`).
- [FAKTA] The evaluation helper deserializes the condition first, then the fulfillment, returning false if either fails to
  deserialize, and otherwise returns the crypto-conditions validation result (`src/xrpld/app/tx/detail/Escrow.cpp:617-633`).
- [ANALISIS] An invalid fulfillment therefore does not fail preflight: it is recorded in the cache and only surfaces as
  `tecCRYPTOCONDITION_ERROR` in `doApply` (A4). A cached flag, valid or invalid, is never rechecked at this stage.
- [FAKTA] After the cache step, `preflightSigValidated` calls `credentials::checkFields` and propagates any failure
  (`src/xrpld/app/tx/detail/Escrow.cpp:688-692`). That helper passes when `sfCredentialIDs` is absent, returns `temMALFORMED` when
  the array is empty or larger than `maxCredentialsArraySize`, and returns `temMALFORMED` on a duplicate entry
  (`src/libxrpl/ledger/CredentialHelpers.cpp:125-153`). The size cap is 8 (`include/xrpl/protocol/Protocol.h:247`).
- [ESTIMASI] Under that rule, credential arrays of size 0 and 9 are malformed, a size-8 array of distinct entries passes, and any
  array containing a repeated entry is malformed regardless of size.
- [FAKTA] `calculateBaseFee` adds a fulfillment surcharge to the generic base fee: when `sfFulfillment` is present, the extra fee
  is `base * (32 + (fulfillment size / 16))` with integer division (`src/xrpld/app/tx/detail/Escrow.cpp:695-706`). The generic
  part is the base fee plus one additional base fee per signer (`src/xrpld/app/tx/detail/Transactor.cpp:331-346`).
- [ESTIMASI] With a base fee of 10 units and no signers: no fulfillment costs 10; fulfillment sizes 0 and 15 each add 320 (total
  330); size 16 adds 330 (total 340); size 32 adds 340 (total 350). Two signers without a fulfillment cost 30. These are arithmetic
  on the cited formula, not measured fees.
- [ANALISIS] The surcharge depends only on fulfillment size, not on the condition, the escrow amount, or whether the fulfillment is
  valid. Presenting condition material is therefore never free, even when the finish later fails.

## A3. Preclaim: credentials, then the token-escrow target

- [FAKTA] Before the transactor's preclaim runs, generic dispatch performs sequence-proxy, prior-transaction/last-ledger, and
  signature checks, then fee and permission checks, returning early on any failure
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`). The fee check uses this class's `calculateBaseFee`
  (`src/xrpld/app/tx/detail/applySteps.cpp:212-214`).
- [ANALISIS] A generic failure therefore precedes and masks every finish-specific outcome below; the harness models that ordering
  with a passthrough but does not reimplement those generic checks.
- [FAKTA] Step 1: only when `featureCredentials` is enabled, `credentials::valid` is checked against the transaction account and
  any failure propagates (`src/xrpld/app/tx/detail/Escrow.cpp:774-782`). That helper passes when `sfCredentialIDs` is absent, and
  returns `tecBAD_CREDENTIALS` when a named credential does not exist, belongs to a different subject, or is not accepted
  (`src/libxrpl/ledger/CredentialHelpers.cpp:155-193`).
- [ANALISIS] With `featureCredentials` disabled this step is skipped entirely in preclaim; combined with A1, a transaction carrying
  `sfCredentialIDs` in that state never reaches preclaim, because `checkExtraFeatures` already returned `temDISABLED`. The skip is
  observable only for a credential-free transaction, where it changes nothing.
- [FAKTA] Step 2: only when `featureTokenEscrow` is enabled, the escrow entry is read by `keylet::escrow(sfOwner, sfOfferSequence)`
  and an absent entry returns `tecNO_TARGET` (`src/xrpld/app/tx/detail/Escrow.cpp:784-789`). `featureTokenEscrow` is declared as a
  supported, default-no feature (`include/xrpl/protocol/detail/features.macro:47`).
- [ANALISIS] With `featureTokenEscrow` disabled, preclaim never reads the escrow at all: a finish naming a nonexistent escrow
  passes preclaim and is only rejected in `doApply` (A4), with a different code. The same input therefore yields `tecNO_TARGET`
  from preclaim in one amendment state and `tecNO_TARGET` from `doApply` in the other, while a third state (feature on, entry
  vanishing between stages) yields `tecINTERNAL` (A4).
- [FAKTA] Step 3: when the feature is enabled and the stored amount is not XRP, the destination and amount are read from the entry
  and dispatched by asset type to a preclaim helper whose failure propagates
  (`src/xrpld/app/tx/detail/Escrow.cpp:791-803`). An XRP amount skips the helper entirely.
- [FAKTA] The Issue helper returns `tesSUCCESS` immediately when the issuer is the destination; otherwise it propagates a
  `requireAuth` failure, then returns `tecFROZEN` when the destination is deep-frozen for that issue, else `tesSUCCESS`
  (`src/xrpld/app/tx/detail/Escrow.cpp:715-737`).
- [FAKTA] The MPTIssue helper likewise short-circuits when the issuer is the destination; otherwise a missing issuance returns
  `tecOBJECT_NOT_FOUND`, a weak-auth `requireAuth` failure propagates, a frozen destination returns `tecLOCKED`, else `tesSUCCESS`
  (`src/xrpld/app/tx/detail/Escrow.cpp:739-771`).
- [ANALISIS] Preclaim checks nothing about time, condition, destination existence, or deposit authorization. A finish that is too
  early, too late, badly fulfilled, or aimed at a missing destination all pass preclaim identically; every one of those outcomes
  is decided in `doApply`.

## A4. Apply: target, time gates, crypto-condition, destination, directories

- [FAKTA] `doApply` peeks `keylet::escrow(sfOwner, sfOfferSequence)`; if absent it returns `tecINTERNAL` (marked
  `LCOV_EXCL_LINE`) when `featureTokenEscrow` is enabled, and `tecNO_TARGET` otherwise
  (`src/xrpld/app/tx/detail/Escrow.cpp:1030-1041`).
- [ANALISIS] The `tecINTERNAL` arm exists because, with the feature on, preclaim already proved the entry exists (A3), so absence
  here indicates an inconsistency rather than a caller error. With the feature off, absence is an ordinary caller error.
- [FAKTA] Time gates come next, using the parent close time. With `fix1571` enabled: a present `sfFinishAfter` that is not
  strictly before now returns `tecNO_PERMISSION` (too soon), and a present `sfCancelAfter` strictly before now returns
  `tecNO_PERMISSION` (too late) (`src/xrpld/app/tx/detail/Escrow.cpp:1043-1057`). `fix1571` is a supported, default-yes fix
  (`include/xrpl/protocol/detail/features.macro:122`), and its comment states it corrects a logic error in the cancel-time check
  (`src/xrpld/app/tx/detail/Escrow.cpp:1043-1045`).
- [FAKTA] The `after(now, mark)` predicate is strict: it is true only when now is strictly greater than the mark
  (`include/xrpl/ledger/View.h:1192-1199`, `src/libxrpl/ledger/View.cpp:3956-3959`).
- [ESTIMASI] Boundary consequences under `fix1571`, with times in the same units: now equal to `sfFinishAfter` is too soon and now
  one past it proceeds; now equal to `sfCancelAfter` still proceeds and now one past it is too late. The finish window is
  therefore (finishAfter, cancelAfter] when both are present.
- [FAKTA] Without `fix1571`, the legacy replay branch rejects when now is less than or equal to `sfFinishAfter`, and also when now
  is less than or equal to `sfCancelAfter` (`src/xrpld/app/tx/detail/Escrow.cpp:1058-1075`), inside an `LCOV_EXCL` region kept
  for replaying old ledgers.
- [ANALISIS] The legacy cancel comparison is inverted relative to the fixed one: before the fix, a finish at or before the cancel
  time was rejected and only a finish after it could proceed. The harness models both branches; the legacy branch is modelled
  from the code text, not observed (A8).
- [FAKTA] Crypto-condition checks follow. If the transaction presents a condition and the hash router holds neither cached flag,
  the fulfillment is re-evaluated here: an absent fulfillment returns `tecINTERNAL`, and the outcome is cached as valid or invalid
  (`src/xrpld/app/tx/detail/Escrow.cpp:1077-1102`), inside an `LCOV_EXCL` region. A cached or freshly computed invalid flag then
  returns `tecCRYPTOCONDITION_ERROR` (`src/xrpld/app/tx/detail/Escrow.cpp:1104-1107`).
- [FAKTA] The presented condition is then compared with the stored entry's condition: if the entry has none but the transaction
  presents one, the result is `tecCRYPTOCONDITION_ERROR` (`src/xrpld/app/tx/detail/Escrow.cpp:1109-1115`); if the entry has one
  and the presented value differs (including being absent), the result is also `tecCRYPTOCONDITION_ERROR`
  (`src/xrpld/app/tx/detail/Escrow.cpp:1117-1123`). The comment notes fulfillment validity itself was already checked in preflight.
- [ANALISIS] Three distinct defects share `tecCRYPTOCONDITION_ERROR`: a fulfillment that does not validate, a condition presented
  for a condition-free escrow, and a condition that does not byte-match the stored one. Conversely, the identical condition with
  a valid fulfillment is the only condition-bearing input that proceeds; there is no way to finish a condition escrow without
  re-presenting its exact condition.
- [FAKTA] The destination is then read from the entry and peeked; an absent destination account returns `tecNO_DST`, with the
  comment that escrow payments cannot be used to fund accounts (`src/xrpld/app/tx/detail/Escrow.cpp:1126-1130`).
- [FAKTA] Only when `featureDepositAuth` is enabled, `verifyDepositPreauth` is consulted for the destination and any failure
  propagates (`src/xrpld/app/tx/detail/Escrow.cpp:1132-1138`). `featureDepositAuth` is a supported, default-yes feature
  (`include/xrpl/protocol/detail/features.macro:124`).
- [FAKTA] Directory removal starts before any transfer. The escrow is removed from the source owner's directory at `sfOwnerNode`;
  failure returns `tefBAD_LEDGER` (`src/xrpld/app/tx/detail/Escrow.cpp:1140-1153`). Then, only if `sfDestinationNode` is present,
  it is removed from the destination's owner directory; failure also returns `tefBAD_LEDGER`
  (`src/xrpld/app/tx/detail/Escrow.cpp:1155-1166`). Both failures are inside `LCOV_EXCL` regions.
- [ANALISIS] Ordering consequence: every check that can reject for caller reasons (target, time, condition, destination, deposit
  authorization) runs before the first directory write, while the directory failures are ledger-inconsistency outcomes. Whether
  partial removals persist after a later failure is a property of the surrounding apply machinery, which this pack does not model
  (A8).

## A5. Apply: transfer, token unlock helpers, owner count, erase

- [FAKTA] For an XRP amount, the destination balance is credited directly: `sfBalance` increases by the escrow amount
  (`src/xrpld/app/tx/detail/Escrow.cpp:1168-1171`). No directory, reserve, or authorization check intervenes on this arm beyond A4.
- [FAKTA] For a non-XRP amount, `featureTokenEscrow` must be enabled or the result is `temDISABLED` (marked `LCOV_EXCL_LINE`),
  returned after the A4 directory removals (`src/xrpld/app/tx/detail/Escrow.cpp:1172-1175`). The locked transfer rate is read
  from `sfTransferRate` when present, else the parity rate; `createAsset` is true exactly when the destination is the transaction
  account; and the asset-type unlock helper's failure propagates (`src/xrpld/app/tx/detail/Escrow.cpp:1177-1198`).
- [ANALISIS] `createAsset` is the pivot of both token helpers: only the destination itself, finishing its own escrow, may cause a
  trust line or MPToken to be created (subject to reserve). A third-party finisher can only deliver into an already-existing
  line or token.
- [FAKTA] The Issue unlock helper returns `tecINTERNAL` (`LCOV_EXCL_LINE`) when the sender is the issuer, and `tesSUCCESS` with no
  credit when the receiver is the issuer (`src/xrpld/app/tx/detail/Escrow.cpp:836-846`). If no trust line exists and
  `createAsset` holds, the destination must cover the reserve for one more owned object or the result is
  `tecNO_LINE_INSUF_RESERVE`; the line is then created with zero limit and any `trustCreate` failure propagates
  (`src/xrpld/app/tx/detail/Escrow.cpp:848-888`). If still no line exists, the result is `tecNO_LINE`
  (`src/xrpld/app/tx/detail/Escrow.cpp:890-891`).
- [FAKTA] In the same helper, the effective rate is the lesser of the current transfer rate and the locked rate; when neither
  party is the issuer and the rate is not parity, the transfer fee is deducted from the escrowed amount itself rather than added
  on top (`src/xrpld/app/tx/detail/Escrow.cpp:893-915`). When `createAsset` is false, the resulting line balance is checked
  against the line limit and exceeding it returns `tecLIMIT_EXCEEDED` (`src/xrpld/app/tx/detail/Escrow.cpp:917-942`). Finally
  `rippleCredit` moves the final amount and any failure propagates (`src/xrpld/app/tx/detail/Escrow.cpp:944-952`).
- [FAKTA] The MPTIssue unlock helper creates the destination MPToken only when it is absent, `createAsset` holds, and the receiver
  is not the issuer: insufficient reserve returns `tecINSUFFICIENT_RESERVE`, a creation failure propagates, and the destination
  owner count is raised by one (`src/xrpld/app/tx/detail/Escrow.cpp:968-992`). If the token is still absent and the receiver is
  not the issuer, the result is `tecNO_PERMISSION` (`src/xrpld/app/tx/detail/Escrow.cpp:994-996`). The same lesser-rate and
  fee-deduction logic applies (`src/xrpld/app/tx/detail/Escrow.cpp:998-1020`), and the unlock call passes the full amount as its
  amount argument when `fixTokenEscrowV1` is enabled and the final amount otherwise
  (`src/xrpld/app/tx/detail/Escrow.cpp:1021-1027`). `fixTokenEscrowV1` is a supported, default-no fix
  (`include/xrpl/protocol/detail/features.macro:40`).
- [FAKTA] After a successful token unlock, only if `sfIssuerNode` is present, the escrow is removed from the issuer's owner
  directory; failure returns `tefBAD_LEDGER` (`src/xrpld/app/tx/detail/Escrow.cpp:1200-1211`). This step does not exist on the
  XRP arm.
- [FAKTA] The destination entry is then updated, the source account's owner count is adjusted by -1, the source entry is updated,
  the escrow entry is erased, and the result is `tesSUCCESS` (`src/xrpld/app/tx/detail/Escrow.cpp:1214-1223`).
- [FAKTA] The count helper returns silently, changing nothing, when the account entry passed to it is null; otherwise it confines
  the adjusted count, records the change, writes `sfOwnerCount`, and updates the entry (`src/libxrpl/ledger/View.cpp:1110-1126`).
  `sfOwnerCount` is UINT32 code 13 (`include/xrpl/protocol/detail/sfields.macro:79`).
- [ANALISIS] Balance and count effects, composed: the destination gains the full XRP amount, or the token amount minus any deducted
  transfer fee; the source owner count drops by exactly one per finished escrow; the destination owner count rises by one only
  when an MPToken is created for it in the MPT arm (the Issue arm creates a trust line through `trustCreate`, whose count effect
  is inside that helper and not modelled here, A8). If the source account entry cannot be peeked at adjust time, the finish
  still erases and succeeds with no count change; that path is modelled, not observed (A8).
- [ESTIMASI] Owner-count examples under the modelled rule: a source count of 3 becomes 2, a count of 1 becomes 0, and an absent
  source entry leaves the count untouched while the escrow is still erased.
- [ANALISIS] Negative space in apply: the transaction never creates the destination account, never refunds the source, never
  rewrites the escrow's terms, and never partially finishes. Every success erases exactly one escrow entry; every failure before
  the directory steps writes nothing in this transactor's own code.

## A6. Ordering composition

- [ANALISIS] The complete modelled order is: format construction; the absent type gate; `checkExtraFeatures` (credentials);
  generic flag checks against the `fix1543`-dependent mask; own preflight pairing; `preflightSigValidated` (condition cache, then
  credential fields); generic preclaim passthrough (including the fee check against `calculateBaseFee`); own preclaim (credential
  validity, then token-escrow target and asset helpers); `doApply` target peek; time gates; crypto-condition cache and entry
  comparison; destination peek; deposit preauth; owner directory; destination directory; XRP credit or token unlock (with issuer
  directory after it); destination update; source owner count -1; erase. Each stage's failure masks every later stage.
- [ANALISIS] Amendment state changes which stage reports the same defect: a missing escrow is `tecNO_TARGET` from preclaim with
  `featureTokenEscrow` on, `tecNO_TARGET` from `doApply` with it off, and `tecINTERNAL` from `doApply` if it vanishes between
  stages with it on. Credential material without `featureCredentials` is `temDISABLED` in preflight, so the preclaim credential
  skip in that state is unreachable with credentials attached. A non-XRP escrow without `featureTokenEscrow` reaches `temDISABLED`
  only inside `doApply`, after directory removals, because neither preclaim nor the earlier apply steps gate on the amount type.
- [ANALISIS] Flag validity is likewise amendment-dependent: the same non-universal flag bit is `temINVALID_FLAG` with `fix1543`
  on and fully permitted with it off, while the inner-batch-without-`featureBatch` rejection applies in both states.
- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`). `temMALFORMED` is -299
  (`include/xrpl/protocol/TER.h:87`), and the tem codes then run in declaration order, with `temINVALID_FLAG`
  (`include/xrpl/protocol/TER.h:111`) and `temDISABLED` (`include/xrpl/protocol/TER.h:114`) among them.
- [ESTIMASI] Counting from `temMALFORMED` at -299 in declaration order gives `temINVALID_FLAG` -275 and `temDISABLED` -272; these
  are arithmetic on the cited declarations, not separately read constants.
- [FAKTA] `tefFAILURE` is -199 (`include/xrpl/protocol/TER.h:166`), with `tefBAD_LEDGER`
  (`include/xrpl/protocol/TER.h:170`) and `tefINTERNAL` (`include/xrpl/protocol/TER.h:173`) following in declaration order.
- [ESTIMASI] The same counting gives `tefBAD_LEDGER` -195 and `tefINTERNAL` -192.
- [FAKTA] The tec codes used here carry explicit values: `tecNO_DST` 124 (`include/xrpl/protocol/TER.h:290`),
  `tecNO_LINE_INSUF_RESERVE` 126 (`include/xrpl/protocol/TER.h:292`), `tecNO_AUTH` 134 (`include/xrpl/protocol/TER.h:300`),
  `tecNO_LINE` 135 (`include/xrpl/protocol/TER.h:301`), `tecFROZEN` 137 (`include/xrpl/protocol/TER.h:303`), `tecNO_TARGET` 138
  (`include/xrpl/protocol/TER.h:304`), `tecNO_PERMISSION` 139 (`include/xrpl/protocol/TER.h:305`), `tecINSUFFICIENT_RESERVE` 141
  (`include/xrpl/protocol/TER.h:307`), `tecINTERNAL` 144 (`include/xrpl/protocol/TER.h:310`), `tecCRYPTOCONDITION_ERROR` 146
  (`include/xrpl/protocol/TER.h:312`), `tecOBJECT_NOT_FOUND` 160 (`include/xrpl/protocol/TER.h:326`), `tecLOCKED` 192
  (`include/xrpl/protocol/TER.h:358`), `tecBAD_CREDENTIALS` 193 (`include/xrpl/protocol/TER.h:359`), and `tecLIMIT_EXCEEDED` 195
  (`include/xrpl/protocol/TER.h:361`).
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: missing required field (construction rejection,
  no TER); `sfCredentialIDs` without `featureCredentials` (`temDISABLED`); non-universal flag bit with `fix1543` on, or the
  inner-batch bit without `featureBatch` (`temINVALID_FLAG`); condition/fulfillment unpaired (`temMALFORMED`); malformed
  credential array (`temMALFORMED`); generic preclaim failure (passthrough, including insufficient fee against the
  fulfillment surcharge); bad credential (`tecBAD_CREDENTIALS`); missing escrow with `featureTokenEscrow` on (`tecNO_TARGET` in
  preclaim); token preclaim helper failures (`tecNO_AUTH` passthrough, `tecFROZEN`, `tecOBJECT_NOT_FOUND`, `tecLOCKED`); missing
  escrow in `doApply` (`tecINTERNAL` with the feature on, `tecNO_TARGET` off); too soon or too late (`tecNO_PERMISSION`); invalid
  fulfillment or condition mismatch (`tecCRYPTOCONDITION_ERROR`, or `tecINTERNAL` for the unreachable absent-fulfillment recheck);
  absent destination (`tecNO_DST`); deposit-preauth failure (passthrough); owner or destination directory failure
  (`tefBAD_LEDGER`); non-XRP amount without `featureTokenEscrow` (`temDISABLED`); token unlock failures (`tecINTERNAL`,
  `tecNO_LINE_INSUF_RESERVE`, `tecNO_LINE`, `tecLIMIT_EXCEEDED`, `tecINSUFFICIENT_RESERVE`, `tecNO_PERMISSION`, plus
  `trustCreate` / MPToken-creation / `rippleCredit` / unlock passthroughs); issuer directory failure (`tefBAD_LEDGER`).
- [ANALISIS] The code families are as informative as the codes: caller-input problems are tem codes, state-dependent rejections
  that still claim a fee are tec codes, and every tef code in the map indicates ledger-state inconsistency rather than a
  malformed request, matching the `LCOV_EXCL` marks on those returns (A4, A5). There is no ter code in this transactor's own
  paths.

## A8. Limitations: proven, modelled, unproven

- Source-proven [FAKTA]: format, the absent type gate, the credential extra-feature gate, the `fix1543`-dependent flag mask,
  pairing, condition caching, credential-field rules, the fee formula, preclaim order and helpers, apply order, time boundaries,
  condition comparison, directory order, transfer arms, and the single source owner-count decrement, as cited above, at the
  single pinned commit named at the top. Behaviour at any other commit is out of scope.
- Scope [ANALISIS]: this transactor is not thin. It overrides seven hooks and calls credential, deposit-preauth, trust-line,
  MPToken, and ripple-credit helpers. The 59 harness cases reach their count through format, gate, flag, pairing, fee-boundary,
  credential, token-helper, time-boundary, crypto-condition, directory, and ordering permutations of real branches. Helper
  internals beyond the branch order visible at their call sites and definitions read here (for example `requireAuth`,
  `verifyDepositPreauth`, `trustCreate`, `rippleCredit`, `rippleUnlockEscrowMPT`, and crypto-condition deserialization) are
  modelled as passthrough outcomes, not reimplemented.
- Modelled only [ANALISIS]/[ESTIMASI]: the harness mirrors that branch order in Python with synthetic inputs. It does not execute
  postfiatd, does not serialize transactions, and observes no ledger, so it cannot evidence consensus, signature, sequence-proxy,
  ticket, delegation, reserve-amount, or invariant behaviour beyond the rules stated in the source. Condition identity is modelled
  by labels, fulfillment validity by a boolean, and times by integers; the numeric TER values counted from declaration order and
  all fee/count examples are modelled interpretations of the cited code, checked for internal consistency by the harness cases,
  not measured on a ledger.
- Unproven / not executed: paths the source marks `LCOV_EXCL` (the `doApply` missing-escrow `tecINTERNAL`, the legacy time
  branch, the condition recheck, all three `tefBAD_LEDGER` directory returns, the token `temDISABLED`, and the Issue helper's
  sender-is-issuer `tecINTERNAL`) are modelled from the code text; no claim is made that upstream tests reach them. Partial-effect
  persistence after a failing directory removal or unlock, hash-router cache expiry behaviour, owner-count confinement at its
  limits, trust-line creation count effects, transfer-fee rounding, metadata contents, and amendment activation state on any live
  network are not analysed. The missing-required-field path produces no TER in the source; its harness label is a modelling
  label, flagged wherever it appears.
