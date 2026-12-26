#!/usr/bin/env python3
"""Synthetic branch model of EscrowFinish at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
the absent type amendment plus checkExtraFeatures, the fix1543-dependent
flag mask, own preflight (condition/fulfillment pairing),
preflightSigValidated (crypto-condition cache, credential fields),
calculateBaseFee (fulfillment-size surcharge), preclaim (credentials,
token-escrow target and Issue/MPTIssue helpers), and doApply (time gates,
crypto-condition checks, destination, deposit preauth, directory removals,
XRP credit or token unlock helpers, owner count, erase). Result strings
are the TER names used by that source; one label ("format_rejected") is a
modelling label for a path where the source produces no TER at all, and
is marked as such in the report.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF
MAX_CREDENTIALS = 8

# (field, style): type-specific fields, then common fields.
TX_FIELDS = (
    ("sfOwner", "soeREQUIRED"),
    ("sfOfferSequence", "soeREQUIRED"),
    ("sfFulfillment", "soeOPTIONAL"),
    ("sfCondition", "soeOPTIONAL"),
    ("sfCredentialIDs", "soeOPTIONAL"),
    ("sfTransactionType", "soeREQUIRED"),
    ("sfFlags", "soeOPTIONAL"),
    ("sfSourceTag", "soeOPTIONAL"),
    ("sfAccount", "soeREQUIRED"),
    ("sfSequence", "soeREQUIRED"),
    ("sfPreviousTxnID", "soeOPTIONAL"),
    ("sfLastLedgerSequence", "soeOPTIONAL"),
    ("sfAccountTxnID", "soeOPTIONAL"),
    ("sfFee", "soeREQUIRED"),
    ("sfOperationLimit", "soeOPTIONAL"),
    ("sfMemos", "soeOPTIONAL"),
    ("sfSigningPubKey", "soeREQUIRED"),
    ("sfTicketSequence", "soeOPTIONAL"),
    ("sfTxnSignature", "soeOPTIONAL"),
    ("sfSigners", "soeOPTIONAL"),
    ("sfNetworkID", "soeOPTIONAL"),
    ("sfDelegate", "soeOPTIONAL"),
)

ALL_REQUIRED = frozenset(
    name for name, style in TX_FIELDS if style == "soeREQUIRED")


def format_check(present_fields):
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    return "format_ok"


def gate(amendment=None, enabled=False):
    """invokePreflight type gate. This type's amendment is uint256{},
    which getTxFeature maps to no feature, so no temDISABLED can fire
    from the type slot."""
    if amendment is not None and not enabled:
        return "temDISABLED"
    return "tesSUCCESS"


def check_extra_features(credential_ids_present=False,
                         feature_credentials=False):
    """EscrowFinish::checkExtraFeatures; invokePreflight maps False to
    temDISABLED."""
    return (not credential_ids_present) or feature_credentials


def flags_mask(fix1543=True):
    """getFlagsMask: tfUniversalMask with fix1543, else 0 (allow any)."""
    return UNIVERSAL_MASK if fix1543 else 0


def flag_check(flags, fix1543=True, feature_batch=True):
    if flags & flags_mask(fix1543):
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def own_preflight(condition_present=False, fulfillment_present=False):
    """EscrowFinish::preflight: presence must match exactly."""
    if bool(condition_present) != bool(fulfillment_present):
        return "temMALFORMED"
    return "tesSUCCESS"


def check_credential_fields(credential_ids=None):
    """credentials::checkFields. None models the field being absent."""
    if credential_ids is None:
        return "tesSUCCESS"
    if not credential_ids or len(credential_ids) > MAX_CREDENTIALS:
        return "temMALFORMED"
    if len(set(credential_ids)) != len(credential_ids):
        return "temMALFORMED"
    return "tesSUCCESS"


def preflight_sig_validated(condition_present=False,
                            fulfillment_present=False,
                            condition_valid=True, cached=None,
                            credential_ids=None):
    """EscrowFinish::preflightSigValidated. Returns (result, cache),
    cache in {None, 'SF_CF_VALID', 'SF_CF_INVALID'}. The condition
    outcome is cached only; it never changes this stage's result."""
    cache = cached
    if condition_present and fulfillment_present and cache is None:
        cache = "SF_CF_VALID" if condition_valid else "SF_CF_INVALID"
    err = check_credential_fields(credential_ids)
    if err != "tesSUCCESS":
        return (err, cache)
    return ("tesSUCCESS", cache)


def base_fee(base=10, signers=0, fulfillment_size=None):
    """calculateBaseFee: Transactor base (base + signerCount*base) plus,
    when a fulfillment is present, base * (32 + size // 16)."""
    fee = base + signers * base
    if fulfillment_size is not None:
        fee += base * (32 + (fulfillment_size // 16))
    return fee


def credentials_valid(feature_credentials=True, credential_ids=None,
                      states=()):
    """Preclaim credential gate. states holds one of 'ok', 'missing',
    'wrong_subject', 'unaccepted' per presented credential."""
    if not feature_credentials:
        return "tesSUCCESS"
    if credential_ids is None:
        return "tesSUCCESS"
    for state in states:
        if state != "ok":
            return "tecBAD_CREDENTIALS"
    return "tesSUCCESS"


def preclaim_helper_issue(issuer_is_dest=False, require_auth="tesSUCCESS",
                          deep_frozen=False):
    if issuer_is_dest:
        return "tesSUCCESS"
    if require_auth != "tesSUCCESS":
        return require_auth
    if deep_frozen:
        return "tecFROZEN"
    return "tesSUCCESS"


def preclaim_helper_mpt(issuer_is_dest=False, issuance_exists=True,
                        require_auth="tesSUCCESS", frozen=False):
    if issuer_is_dest:
        return "tesSUCCESS"
    if not issuance_exists:
        return "tecOBJECT_NOT_FOUND"
    if require_auth != "tesSUCCESS":
        return require_auth
    if frozen:
        return "tecLOCKED"
    return "tesSUCCESS"


def preclaim(feature_credentials=True, credential_ids=None, cred_states=(),
             feature_token_escrow=False, escrow_exists=True,
             amount_kind="xrp", **helper_kwargs):
    """EscrowFinish::preclaim in source order."""
    err = credentials_valid(feature_credentials, credential_ids,
                            cred_states)
    if err != "tesSUCCESS":
        return err
    if feature_token_escrow:
        if not escrow_exists:
            return "tecNO_TARGET"
        if amount_kind == "issue":
            return preclaim_helper_issue(**helper_kwargs)
        if amount_kind == "mpt":
            return preclaim_helper_mpt(**helper_kwargs)
    return "tesSUCCESS"


def unlock_issue(sender_is_issuer=False, receiver_is_issuer=False,
                 line_exists=True, create_asset=False,
                 reserve_ok=True, trust_create="tesSUCCESS",
                 limit_exceeded=False, rate_is_parity=True,
                 ripple_credit="tesSUCCESS"):
    """escrowUnlockApplyHelper<Issue> in source order.
    Returns (result, effects)."""
    effects = []
    if sender_is_issuer:
        return ("tecINTERNAL", tuple(effects))
    if receiver_is_issuer:
        return ("tesSUCCESS", tuple(effects))
    if not line_exists and create_asset:
        if not reserve_ok:
            return ("tecNO_LINE_INSUF_RESERVE", tuple(effects))
        if trust_create != "tesSUCCESS":
            return (trust_create, tuple(effects))
        effects.append("create_trust_line")
        line_exists = True
    if not line_exists:
        return ("tecNO_LINE", tuple(effects))
    if not rate_is_parity:
        effects.append("deduct_transfer_fee_from_amount")
    if not create_asset and limit_exceeded:
        return ("tecLIMIT_EXCEEDED", tuple(effects))
    if ripple_credit != "tesSUCCESS":
        return (ripple_credit, tuple(effects))
    effects.append("ripple_credit_dest")
    return ("tesSUCCESS", tuple(effects))


def unlock_mpt(token_exists=True, create_asset=False,
               receiver_is_issuer=False, reserve_ok=True,
               create_token="tesSUCCESS", rate_is_parity=True,
               fix_token_escrow_v1=False, unlock="tesSUCCESS"):
    """escrowUnlockApplyHelper<MPTIssue> in source order.
    Returns (result, effects)."""
    effects = []
    if not token_exists and create_asset and not receiver_is_issuer:
        if not reserve_ok:
            return ("tecINSUFFICIENT_RESERVE", tuple(effects))
        if create_token != "tesSUCCESS":
            return (create_token, tuple(effects))
        effects.append("create_mptoken")
        effects.append("dest_owner_count_plus_1")
        token_exists = True
    if not token_exists and not receiver_is_issuer:
        return ("tecNO_PERMISSION", tuple(effects))
    if not rate_is_parity:
        effects.append("deduct_transfer_fee_from_amount")
    effects.append("ripple_unlock_mpt_full_amount_arg"
                   if fix_token_escrow_v1
                   else "ripple_unlock_mpt_final_amount_arg")
    return (unlock, tuple(effects))


def do_apply(escrow_exists=True, feature_token_escrow=False,
             fix1571=True, now=100, finish_after=None, cancel_after=None,
             tx_condition=None, tx_fulfillment=True, cached=None,
             condition_valid=True, entry_condition=None,
             dest_exists=True, feature_deposit_auth=False,
             deposit_preauth="tesSUCCESS", owner_dir_ok=True,
             dest_node_present=False, dest_dir_ok=True,
             amount_kind="xrp", issuer_node_present=False,
             issuer_dir_ok=True, source_owner_present=True,
             **unlock_kwargs):
    """EscrowFinish::doApply in source order. Conditions are modelled
    by identity labels; None means absent. Returns (result, effects)."""
    effects = []
    if not escrow_exists:
        if feature_token_escrow:
            return ("tecINTERNAL", ())
        return ("tecNO_TARGET", ())
    if fix1571:
        if finish_after is not None and not now > finish_after:
            return ("tecNO_PERMISSION", ())
        if cancel_after is not None and now > cancel_after:
            return ("tecNO_PERMISSION", ())
    else:
        # Legacy replay branch: both comparisons use <=.
        if finish_after is not None and now <= finish_after:
            return ("tecNO_PERMISSION", ())
        if cancel_after is not None and now <= cancel_after:
            return ("tecNO_PERMISSION", ())
    flags = cached
    if tx_condition is not None and flags is None:
        if not tx_fulfillment:
            return ("tecINTERNAL", ())
        flags = "SF_CF_VALID" if condition_valid else "SF_CF_INVALID"
    if flags == "SF_CF_INVALID":
        return ("tecCRYPTOCONDITION_ERROR", ())
    if entry_condition is None and tx_condition is not None:
        return ("tecCRYPTOCONDITION_ERROR", ())
    if entry_condition is not None and entry_condition != tx_condition:
        return ("tecCRYPTOCONDITION_ERROR", ())
    if not dest_exists:
        return ("tecNO_DST", ())
    if feature_deposit_auth and deposit_preauth != "tesSUCCESS":
        return (deposit_preauth, ())
    if not owner_dir_ok:
        return ("tefBAD_LEDGER", tuple(effects))
    effects.append("remove_owner_dir")
    if dest_node_present:
        if not dest_dir_ok:
            return ("tefBAD_LEDGER", tuple(effects))
        effects.append("remove_dest_dir")
    if amount_kind == "xrp":
        effects.append("credit_dest_balance")
    else:
        if not feature_token_escrow:
            return ("temDISABLED", tuple(effects))
        if amount_kind == "issue":
            result, sub = unlock_issue(**unlock_kwargs)
        else:
            result, sub = unlock_mpt(**unlock_kwargs)
        effects.extend(sub)
        if result != "tesSUCCESS":
            return (result, tuple(effects))
        if issuer_node_present:
            if not issuer_dir_ok:
                return ("tefBAD_LEDGER", tuple(effects))
            effects.append("remove_issuer_dir")
    effects.append("update_dest")
    effects.append("owner_count_minus_1" if source_owner_present
                   else "owner_count_adjust_noop")
    effects.append("erase_escrow")
    return ("tesSUCCESS", tuple(effects))


def apply_flow(present_fields=None, credential_ids=None,
               feature_credentials=True, flags=0, fix1543=True,
               feature_batch=True, condition_present=False,
               fulfillment_present=False, condition_valid=True,
               generic_preclaim="tesSUCCESS", **rest):
    """Full modelled order: format, type gate, checkExtraFeatures,
    flags, own preflight, preflightSigValidated, generic preclaim
    passthrough, own preclaim, doApply. Keyword arguments for the last
    two stages are prefixed pre_ and apply_ respectively in `rest`."""
    if present_fields is None:
        present_fields = ALL_REQUIRED
    if format_check(present_fields) != "format_ok":
        return ("format_rejected", ())
    if gate() != "tesSUCCESS":
        return (gate(), ())
    if not check_extra_features(credential_ids is not None,
                                feature_credentials):
        return ("temDISABLED", ())
    result = flag_check(flags, fix1543, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result = own_preflight(condition_present, fulfillment_present)
    if result != "tesSUCCESS":
        return (result, ())
    result, cache = preflight_sig_validated(
        condition_present, fulfillment_present, condition_valid,
        credential_ids=credential_ids)
    if result != "tesSUCCESS":
        return (result, ())
    if generic_preclaim != "tesSUCCESS":
        return (generic_preclaim, ())
    pre_kwargs = {k[4:]: v for k, v in rest.items()
                  if k.startswith("pre_")}
    apply_kwargs = {k[6:]: v for k, v in rest.items()
                    if k.startswith("apply_")}
    result = preclaim(feature_credentials=feature_credentials,
                      credential_ids=credential_ids, **pre_kwargs)
    if result != "tesSUCCESS":
        return (result, ())
    apply_kwargs.setdefault("cached", cache)
    return do_apply(**apply_kwargs)


def check(name, detail, condition):
    return {"case": name, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append

    # Format, gates, flags.
    add(check("format_required_fields_present",
              "sfOwner and sfOfferSequence plus common required fields "
              "present: format ok",
              format_check(ALL_REQUIRED) == "format_ok"))
    add(check("format_missing_required_rejected",
              "sfOwner, sfOfferSequence, sfAccount, or sfFee absent: "
              "construction rejects, no TER",
              all(format_check(ALL_REQUIRED - {f}) == "format_rejected"
                  for f in ("sfOwner", "sfOfferSequence", "sfAccount",
                            "sfFee"))))
    add(check("format_optional_fields_absent_ok",
              "sfFulfillment, sfCondition, sfCredentialIDs and every "
              "common optional field absent: format ok",
              format_check(ALL_REQUIRED) == "format_ok"
              and all(style != "soeREQUIRED" or name in ALL_REQUIRED
                      for name, style in TX_FIELDS)))
    add(check("gate_no_type_amendment_never_disabled",
              "type amendment uint256{} maps to no feature: type gate "
              "passes regardless of enabled state",
              gate() == "tesSUCCESS" and gate(enabled=True)
              == "tesSUCCESS"))
    add(check("extra_features_no_credentials_passes_without_feature",
              "no sfCredentialIDs: checkExtraFeatures true even with "
              "featureCredentials off",
              check_extra_features(False, False) is True))
    add(check("extra_features_credentials_without_feature_disabled",
              "sfCredentialIDs present, featureCredentials off: "
              "checkExtraFeatures false -> temDISABLED",
              check_extra_features(True, False) is False
              and apply_flow(credential_ids=[1],
                             feature_credentials=False)
              == ("temDISABLED", ())))
    add(check("extra_features_credentials_with_feature_passes",
              "sfCredentialIDs present, featureCredentials on: "
              "checkExtraFeatures true",
              check_extra_features(True, True) is True))
    add(check("flags_zero_and_universal_pass_fix1543",
              "fix1543 on: flags 0, each universal bit, and both "
              "together pass the tfUniversalMask check",
              all(flag_check(f) == "tesSUCCESS"
                  for f in (0, TF_FULLY_CANONICAL_SIG,
                            TF_INNER_BATCH_TXN, TF_UNIVERSAL))))
    add(check("flags_nonuniversal_invalid_fix1543",
              "fix1543 on: flags 0x00000001, 0x20000000, 0xFFFFFFFF "
              "-> temINVALID_FLAG",
              all(flag_check(f) == "temINVALID_FLAG"
                  for f in (0x00000001, 0x20000000, 0xFFFFFFFF))))
    add(check("flags_any_pass_mask_without_fix1543",
              "fix1543 off: mask is 0 (allow any flags), so "
              "0xFFFFFFFF passes the mask check",
              flags_mask(False) == 0
              and flag_check(0xFFFFFFFF, fix1543=False)
              == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> "
              "temINVALID_FLAG, with or without fix1543",
              flag_check(TF_INNER_BATCH_TXN, feature_batch=False)
              == "temINVALID_FLAG"
              and flag_check(TF_INNER_BATCH_TXN, fix1543=False,
                             feature_batch=False) == "temINVALID_FLAG"))

    # Own preflight, preflightSigValidated, base fee.
    add(check("preflight_paired_presence_passes",
              "both absent or both present: tesSUCCESS (fulfillment "
              "validity is not checked here)",
              own_preflight(False, False) == "tesSUCCESS"
              and own_preflight(True, True) == "tesSUCCESS"))
    add(check("preflight_condition_only_malformed",
              "condition without fulfillment -> temMALFORMED",
              own_preflight(True, False) == "temMALFORMED"))
    add(check("preflight_fulfillment_only_malformed",
              "fulfillment without condition -> temMALFORMED",
              own_preflight(False, True) == "temMALFORMED"))
    add(check("sig_validated_condition_outcome_cached_not_returned",
              "valid fulfillment caches SF_CF_VALID and invalid "
              "caches SF_CF_INVALID; the result is tesSUCCESS either "
              "way at this stage",
              preflight_sig_validated(True, True, True)
              == ("tesSUCCESS", "SF_CF_VALID")
              and preflight_sig_validated(True, True, False)
              == ("tesSUCCESS", "SF_CF_INVALID")))
    add(check("sig_validated_cached_flag_not_rechecked",
              "a cached flag is kept without rechecking, in both "
              "directions; no pair means no cache write",
              preflight_sig_validated(True, True, False,
                                      cached="SF_CF_VALID")
              == ("tesSUCCESS", "SF_CF_VALID")
              and preflight_sig_validated(False, False)
              == ("tesSUCCESS", None)))
    add(check("sig_validated_credential_fields_malformed",
              "empty, duplicate, or 9-entry sfCredentialIDs -> "
              "temMALFORMED; absent or 8 distinct entries pass",
              all(check_credential_fields(v) == "temMALFORMED"
                  for v in ([], [1, 1], list(range(9))))
              and check_credential_fields(None) == "tesSUCCESS"
              and check_credential_fields(list(range(8)))
              == "tesSUCCESS"))
    add(check("fee_no_fulfillment_base_plus_signers",
              "no fulfillment: base fee plus one base per signer "
              "(base 10: 10 alone, 30 with two signers)",
              base_fee(10, 0, None) == 10
              and base_fee(10, 2, None) == 30))
    add(check("fee_fulfillment_size_surcharge_boundaries",
              "fulfillment sizes 0/15/16/32 add 32/32/33/34 base "
              "units (base 10: totals 330/330/340/350)",
              [base_fee(10, 0, s) for s in (0, 15, 16, 32)]
              == [330, 330, 340, 350]))

    # Preclaim.
    add(check("preclaim_credentials_skipped_feature_off",
              "featureCredentials off: credential validity is not "
              "checked in preclaim alone",
              preclaim(feature_credentials=False, credential_ids=[1],
                       cred_states=("missing",)) == "tesSUCCESS"))
    add(check("preclaim_bad_credential_tec_bad_credentials",
              "missing, wrong-subject, or unaccepted credential -> "
              "tecBAD_CREDENTIALS; all-ok and absent pass",
              all(preclaim(credential_ids=[1], cred_states=(s,))
                  == "tecBAD_CREDENTIALS"
                  for s in ("missing", "wrong_subject", "unaccepted"))
              and preclaim(credential_ids=[1], cred_states=("ok",))
              == "tesSUCCESS"
              and preclaim() == "tesSUCCESS"))
    add(check("preclaim_token_escrow_off_missing_escrow_passes",
              "featureTokenEscrow off: a missing escrow is not read "
              "in preclaim, tesSUCCESS",
              preclaim(feature_token_escrow=False,
                       escrow_exists=False) == "tesSUCCESS"))
    add(check("preclaim_token_escrow_on_missing_tec_no_target",
              "featureTokenEscrow on, escrow absent -> tecNO_TARGET",
              preclaim(feature_token_escrow=True, escrow_exists=False)
              == "tecNO_TARGET"))
    add(check("preclaim_xrp_amount_skips_token_helper",
              "featureTokenEscrow on, XRP amount: no Issue/MPTIssue "
              "helper runs, tesSUCCESS",
              preclaim(feature_token_escrow=True, amount_kind="xrp")
              == "tesSUCCESS"))
    add(check("preclaim_issue_issuer_is_dest_short_circuits",
              "Issue helper: issuer == destination returns tesSUCCESS "
              "before auth and freeze checks",
              preclaim(feature_token_escrow=True, amount_kind="issue",
                       issuer_is_dest=True,
                       require_auth="tecNO_AUTH", deep_frozen=True)
              == "tesSUCCESS"))
    add(check("preclaim_issue_require_auth_passthrough",
              "Issue helper: requireAuth failure propagates before "
              "the deep-freeze check",
              preclaim(feature_token_escrow=True, amount_kind="issue",
                       require_auth="tecNO_AUTH", deep_frozen=True)
              == "tecNO_AUTH"))
    add(check("preclaim_issue_deep_frozen_tec_frozen",
              "Issue helper: deep-frozen destination -> tecFROZEN",
              preclaim(feature_token_escrow=True, amount_kind="issue",
                       deep_frozen=True) == "tecFROZEN"))
    add(check("preclaim_mpt_missing_issuance_tec_object_not_found",
              "MPTIssue helper: missing issuance -> "
              "tecOBJECT_NOT_FOUND, before auth and freeze checks",
              preclaim(feature_token_escrow=True, amount_kind="mpt",
                       issuance_exists=False,
                       require_auth="tecNO_AUTH", frozen=True)
              == "tecOBJECT_NOT_FOUND"))
    add(check("preclaim_mpt_auth_then_locked",
              "MPTIssue helper: requireAuth failure propagates; "
              "otherwise frozen destination -> tecLOCKED; issuer == "
              "destination short-circuits",
              preclaim(feature_token_escrow=True, amount_kind="mpt",
                       require_auth="tecNO_AUTH", frozen=True)
              == "tecNO_AUTH"
              and preclaim(feature_token_escrow=True,
                           amount_kind="mpt", frozen=True)
              == "tecLOCKED"
              and preclaim(feature_token_escrow=True,
                           amount_kind="mpt", issuer_is_dest=True,
                           issuance_exists=False) == "tesSUCCESS"))

    # doApply: target, time, crypto-condition.
    add(check("apply_missing_escrow_token_feature_split",
              "escrow absent: tecINTERNAL with featureTokenEscrow "
              "on, tecNO_TARGET with it off",
              do_apply(escrow_exists=False, feature_token_escrow=True)
              == ("tecINTERNAL", ())
              and do_apply(escrow_exists=False,
                           feature_token_escrow=False)
              == ("tecNO_TARGET", ())))
    add(check("apply_finish_after_boundary_fix1571",
              "fix1571: now == sfFinishAfter is too soon "
              "(tecNO_PERMISSION); now one past it proceeds",
              do_apply(now=100, finish_after=100)[0]
              == "tecNO_PERMISSION"
              and do_apply(now=101, finish_after=100)[0]
              == "tesSUCCESS"))
    add(check("apply_cancel_after_boundary_fix1571",
              "fix1571: now == sfCancelAfter still proceeds; now one "
              "past it is too late (tecNO_PERMISSION)",
              do_apply(now=100, cancel_after=100)[0] == "tesSUCCESS"
              and do_apply(now=101, cancel_after=100)[0]
              == "tecNO_PERMISSION"))
    add(check("apply_legacy_time_branch_without_fix1571",
              "no fix1571 (legacy replay): now <= sfCancelAfter is "
              "rejected and now past it proceeds, the inverted "
              "comparison the fix corrects",
              do_apply(fix1571=False, now=100, cancel_after=100)[0]
              == "tecNO_PERMISSION"
              and do_apply(fix1571=False, now=101, cancel_after=100)[0]
              == "tesSUCCESS"))
    add(check("apply_cached_invalid_condition_error",
              "cached SF_CF_INVALID -> tecCRYPTOCONDITION_ERROR "
              "before any other apply check",
              do_apply(tx_condition="c1", entry_condition="c1",
                       cached="SF_CF_INVALID", dest_exists=False)
              == ("tecCRYPTOCONDITION_ERROR", ())))
    add(check("apply_recheck_condition_outcome",
              "doApply alone with no cached flag: absent fulfillment "
              "-> tecINTERNAL; invalid fulfillment -> "
              "tecCRYPTOCONDITION_ERROR; valid one proceeds",
              do_apply(tx_condition="c1", tx_fulfillment=False,
                       entry_condition="c1") == ("tecINTERNAL", ())
              and do_apply(tx_condition="c1", entry_condition="c1",
                           condition_valid=False)[0]
              == "tecCRYPTOCONDITION_ERROR"
              and do_apply(tx_condition="c1", entry_condition="c1",
                           condition_valid=True)[0] == "tesSUCCESS"))
    add(check("apply_condition_not_in_entry_rejected",
              "entry has no condition but the transaction presents "
              "one -> tecCRYPTOCONDITION_ERROR",
              do_apply(tx_condition="c1", cached="SF_CF_VALID",
                       entry_condition=None)[0]
              == "tecCRYPTOCONDITION_ERROR"))
    add(check("apply_condition_mismatch_or_absent_rejected",
              "entry condition present: a different or absent "
              "transaction condition -> tecCRYPTOCONDITION_ERROR; "
              "the identical condition proceeds",
              do_apply(tx_condition="c2", cached="SF_CF_VALID",
                       entry_condition="c1")[0]
              == "tecCRYPTOCONDITION_ERROR"
              and do_apply(entry_condition="c1")[0]
              == "tecCRYPTOCONDITION_ERROR"
              and do_apply(tx_condition="c1", cached="SF_CF_VALID",
                           entry_condition="c1")[0] == "tesSUCCESS"))
    add(check("apply_no_destination_tec_no_dst",
              "destination account absent -> tecNO_DST; escrow "
              "payments cannot fund accounts",
              do_apply(dest_exists=False) == ("tecNO_DST", ())))
    add(check("apply_deposit_preauth_gate",
              "featureDepositAuth on: verifyDepositPreauth failure "
              "propagates; with the feature off it is not consulted",
              do_apply(feature_deposit_auth=True,
                       deposit_preauth="tecNO_PERMISSION")
              == ("tecNO_PERMISSION", ())
              and do_apply(feature_deposit_auth=False,
                           deposit_preauth="tecNO_PERMISSION")[0]
              == "tesSUCCESS"))

    # doApply: directories, transfer, counts, erase.
    add(check("apply_owner_dir_failure_tef_bad_ledger",
              "owner directory removal fails first -> tefBAD_LEDGER, "
              "no effects recorded",
              do_apply(owner_dir_ok=False) == ("tefBAD_LEDGER", ())))
    add(check("apply_dest_dir_failure_after_owner_removed",
              "destination directory removal fails after the owner "
              "removal -> tefBAD_LEDGER with the owner effect kept; "
              "no sfDestinationNode skips the step",
              do_apply(dest_node_present=True, dest_dir_ok=False)
              == ("tefBAD_LEDGER", ("remove_owner_dir",))
              and "remove_dest_dir" not in do_apply()[1]))
    add(check("apply_xrp_success_effects_order",
              "XRP success: owner dir, dest dir, balance credit, "
              "dest update, owner count -1, erase, in that order",
              do_apply(dest_node_present=True)
              == ("tesSUCCESS",
                  ("remove_owner_dir", "remove_dest_dir",
                   "credit_dest_balance", "update_dest",
                   "owner_count_minus_1", "erase_escrow"))))
    add(check("apply_token_amount_without_feature_tem_disabled",
              "non-XRP amount with featureTokenEscrow off -> "
              "temDISABLED, after directory removals are recorded",
              do_apply(amount_kind="issue",
                       feature_token_escrow=False)
              == ("temDISABLED", ("remove_owner_dir",))))
    add(check("apply_issue_sender_issuer_tec_internal",
              "Issue unlock: sender is the issuer -> tecINTERNAL",
              unlock_issue(sender_is_issuer=True)
              == ("tecINTERNAL", ())))
    add(check("apply_issue_receiver_issuer_no_credit",
              "Issue unlock: receiver is the issuer -> tesSUCCESS "
              "with no credit effect; escrow still erased",
              unlock_issue(receiver_is_issuer=True)
              == ("tesSUCCESS", ())
              and do_apply(amount_kind="issue",
                           feature_token_escrow=True,
                           receiver_is_issuer=True)[1][-1]
              == "erase_escrow"))
    add(check("apply_issue_line_creation_branches",
              "no trust line: create-asset with insufficient reserve "
              "-> tecNO_LINE_INSUF_RESERVE; not create-asset -> "
              "tecNO_LINE; create-asset with reserve creates the "
              "line then credits",
              unlock_issue(line_exists=False, create_asset=True,
                           reserve_ok=False)[0]
              == "tecNO_LINE_INSUF_RESERVE"
              and unlock_issue(line_exists=False)[0] == "tecNO_LINE"
              and unlock_issue(line_exists=False, create_asset=True)
              == ("tesSUCCESS",
                  ("create_trust_line", "ripple_credit_dest"))))
    add(check("apply_issue_limit_and_transfer_fee",
              "not create-asset and over the line limit -> "
              "tecLIMIT_EXCEEDED; non-parity locked rate deducts "
              "the transfer fee from the amount before crediting",
              unlock_issue(limit_exceeded=True)[0]
              == "tecLIMIT_EXCEEDED"
              and unlock_issue(rate_is_parity=False)
              == ("tesSUCCESS",
                  ("deduct_transfer_fee_from_amount",
                   "ripple_credit_dest"))))
    add(check("apply_mpt_token_creation_branches",
              "no MPToken: create-asset with insufficient reserve "
              "-> tecINSUFFICIENT_RESERVE; not create-asset -> "
              "tecNO_PERMISSION; create-asset creates the token and "
              "raises the destination owner count",
              unlock_mpt(token_exists=False, create_asset=True,
                         reserve_ok=False)[0]
              == "tecINSUFFICIENT_RESERVE"
              and unlock_mpt(token_exists=False)[0]
              == "tecNO_PERMISSION"
              and unlock_mpt(token_exists=False, create_asset=True)[1]
              [:2] == ("create_mptoken", "dest_owner_count_plus_1")))
    add(check("apply_mpt_unlock_amount_arg_fix_token_escrow_v1",
              "fixTokenEscrowV1 selects the full amount as the "
              "unlock amount argument; without it the final "
              "(fee-deducted) amount is passed",
              "ripple_unlock_mpt_full_amount_arg"
              in unlock_mpt(fix_token_escrow_v1=True)[1]
              and "ripple_unlock_mpt_final_amount_arg"
              in unlock_mpt(fix_token_escrow_v1=False)[1]))
    add(check("apply_issuer_dir_failure_after_unlock",
              "issuer directory removal fails after a successful "
              "token unlock -> tefBAD_LEDGER with unlock effects "
              "kept and no erase",
              do_apply(amount_kind="issue", feature_token_escrow=True,
                       issuer_node_present=True, issuer_dir_ok=False)
              == ("tefBAD_LEDGER",
                  ("remove_owner_dir", "ripple_credit_dest"))))
    add(check("apply_source_owner_absent_count_noop_still_erases",
              "source account entry absent at adjust time: count "
              "adjustment is a no-op, erase still happens, "
              "tesSUCCESS",
              do_apply(source_owner_present=False)[0] == "tesSUCCESS"
              and do_apply(source_owner_present=False)[1][-2:]
              == ("owner_count_adjust_noop", "erase_escrow")))

    # Full flow ordering.
    add(check("flow_format_rejected_precedes_gates_and_flags",
              "missing sfOwner plus credentials without the feature "
              "plus invalid flag: format_rejected, nothing else "
              "reached",
              apply_flow(present_fields=ALL_REQUIRED - {"sfOwner"},
                         credential_ids=[1],
                         feature_credentials=False, flags=1)
              == ("format_rejected", ())))
    add(check("flow_extra_features_precedes_flags_and_preflight",
              "credentials without featureCredentials masks an "
              "invalid flag and an unpaired condition: temDISABLED",
              apply_flow(credential_ids=[1],
                         feature_credentials=False, flags=1,
                         condition_present=True)
              == ("temDISABLED", ())))
    add(check("flow_invalid_flag_precedes_own_preflight",
              "invalid flag plus unpaired condition -> "
              "temINVALID_FLAG, own preflight not reached",
              apply_flow(flags=1, condition_present=True)
              == ("temINVALID_FLAG", ())))
    add(check("flow_own_preflight_precedes_sig_validated_fields",
              "unpaired condition plus malformed credential fields "
              "-> temMALFORMED from own preflight either way, and "
              "paired fields with malformed credentials fail in "
              "preflightSigValidated",
              apply_flow(condition_present=True, credential_ids=[])
              == ("temMALFORMED", ())
              and apply_flow(credential_ids=[])
              == ("temMALFORMED", ())))
    add(check("flow_generic_preclaim_failure_passthrough",
              "a generic preclaim failure propagates before the "
              "transactor's preclaim and doApply",
              apply_flow(generic_preclaim="terPRE_SEQ",
                         pre_feature_token_escrow=True,
                         pre_escrow_exists=False)
              == ("terPRE_SEQ", ())))
    add(check("flow_preclaim_no_target_blocks_apply",
              "featureTokenEscrow on and escrow absent: preclaim "
              "tecNO_TARGET masks the doApply tecINTERNAL",
              apply_flow(pre_feature_token_escrow=True,
                         pre_escrow_exists=False,
                         apply_escrow_exists=False,
                         apply_feature_token_escrow=True)
              == ("tecNO_TARGET", ())))
    add(check("flow_full_success_xrp_and_condition_escrow",
              "fully valid XRP escrow, and a condition escrow "
              "finished with the identical condition and a valid "
              "fulfillment cached in preflightSigValidated: "
              "tesSUCCESS, erase last",
              apply_flow(apply_dest_node_present=True)[0]
              == "tesSUCCESS"
              and apply_flow(apply_dest_node_present=True)[1][-1]
              == "erase_escrow"
              and apply_flow(condition_present=True,
                             fulfillment_present=True,
                             condition_valid=True,
                             apply_tx_condition="c1",
                             apply_entry_condition="c1")[0]
              == "tesSUCCESS"))
    add(check("never_creates_destination_account",
              "no modelled effect creates the destination account; "
              "an absent destination is tecNO_DST instead",
              not any("create_account" in e
                      for e in do_apply()[1] + apply_flow()[1])
              and do_apply(dest_exists=False)[0] == "tecNO_DST"))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
