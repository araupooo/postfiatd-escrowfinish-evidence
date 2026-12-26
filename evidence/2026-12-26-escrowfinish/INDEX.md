# Claim index — EscrowFinish

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:80-90; src/libxrpl/protocol/TxFormats.cpp:32-50`; `format_required_fields_present` | format ok | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:85-86; src/libxrpl/protocol/STTx.cpp:90-94`; `format_missing_required_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `include/xrpl/protocol/detail/transactions.macro:84-90; src/libxrpl/protocol/TxFormats.cpp:32-50`; `format_optional_fields_absent_ok` | format ok | verified |
| C4 | `include/xrpl/protocol/detail/transactions.macro:82; src/libxrpl/protocol/Permissions.cpp:158-160; src/xrpld/app/tx/detail/Transactor.h:416-420`; `gate_no_type_amendment_never_disabled` | tesSUCCESS, no temDISABLED from type slot | verified |
| C5 | `src/xrpld/app/tx/detail/Escrow.cpp:635-640`; `extra_features_no_credentials_passes_without_feature` | true | verified |
| C6 | `src/xrpld/app/tx/detail/Escrow.cpp:635-640; src/xrpld/app/tx/detail/Transactor.h:422-423`; `extra_features_credentials_without_feature_disabled` | temDISABLED | verified |
| C7 | `src/xrpld/app/tx/detail/Escrow.cpp:635-640; include/xrpl/protocol/detail/features.macro:61`; `extra_features_credentials_with_feature_passes` | true | verified |
| C8 | `src/xrpld/app/tx/detail/Escrow.cpp:642-647; include/xrpl/protocol/TxFlags.h:60-63`; `flags_zero_and_universal_pass_fix1543` | tesSUCCESS | verified |
| C9 | `src/xrpld/app/tx/detail/Escrow.cpp:642-647; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_nonuniversal_invalid_fix1543` | temINVALID_FLAG | verified |
| C10 | `src/xrpld/app/tx/detail/Escrow.cpp:642-647`; `flags_any_pass_mask_without_fix1543` | mask 0, tesSUCCESS | verified |
| C11 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C12 | `src/xrpld/app/tx/detail/Escrow.cpp:649-661`; `preflight_paired_presence_passes` | tesSUCCESS | verified |
| C13 | `src/xrpld/app/tx/detail/Escrow.cpp:652-658`; `preflight_condition_only_malformed` | temMALFORMED | verified |
| C14 | `src/xrpld/app/tx/detail/Escrow.cpp:652-658`; `preflight_fulfillment_only_malformed` | temMALFORMED | verified |
| C15 | `src/xrpld/app/tx/detail/Escrow.cpp:663-686`; `sig_validated_condition_outcome_cached_not_returned` | tesSUCCESS, cache set | verified |
| C16 | `src/xrpld/app/tx/detail/Escrow.cpp:671-686`; `sig_validated_cached_flag_not_rechecked` | cached flag kept | verified |
| C17 | `src/xrpld/app/tx/detail/Escrow.cpp:688-692; src/libxrpl/ledger/CredentialHelpers.cpp:125-153; include/xrpl/protocol/Protocol.h:247`; `sig_validated_credential_fields_malformed` | temMALFORMED; absent/8 pass | verified |
| C18 | `src/xrpld/app/tx/detail/Escrow.cpp:695-706; src/xrpld/app/tx/detail/Transactor.cpp:331-346`; `fee_no_fulfillment_base_plus_signers` | base + signer bases | verified |
| C19 | `src/xrpld/app/tx/detail/Escrow.cpp:698-705`; `fee_fulfillment_size_surcharge_boundaries` | 32/32/33/34 base units added | verified |
| C20 | `src/xrpld/app/tx/detail/Escrow.cpp:774-782`; `preclaim_credentials_skipped_feature_off` | tesSUCCESS in preclaim alone | verified |
| C21 | `src/xrpld/app/tx/detail/Escrow.cpp:776-782; src/libxrpl/ledger/CredentialHelpers.cpp:155-193`; `preclaim_bad_credential_tec_bad_credentials` | tecBAD_CREDENTIALS | verified |
| C22 | `src/xrpld/app/tx/detail/Escrow.cpp:784-789`; `preclaim_token_escrow_off_missing_escrow_passes` | tesSUCCESS, entry unread | verified |
| C23 | `src/xrpld/app/tx/detail/Escrow.cpp:784-789`; `preclaim_token_escrow_on_missing_tec_no_target` | tecNO_TARGET | verified |
| C24 | `src/xrpld/app/tx/detail/Escrow.cpp:791-803`; `preclaim_xrp_amount_skips_token_helper` | tesSUCCESS, no helper | verified |
| C25 | `src/xrpld/app/tx/detail/Escrow.cpp:715-725`; `preclaim_issue_issuer_is_dest_short_circuits` | tesSUCCESS | verified |
| C26 | `src/xrpld/app/tx/detail/Escrow.cpp:727-734`; `preclaim_issue_require_auth_passthrough` | requireAuth result passthrough | verified |
| C27 | `src/xrpld/app/tx/detail/Escrow.cpp:732-736`; `preclaim_issue_deep_frozen_tec_frozen` | tecFROZEN | verified |
| C28 | `src/xrpld/app/tx/detail/Escrow.cpp:746-756`; `preclaim_mpt_missing_issuance_tec_object_not_found` | tecOBJECT_NOT_FOUND | verified |
| C29 | `src/xrpld/app/tx/detail/Escrow.cpp:746-771`; `preclaim_mpt_auth_then_locked` | passthrough; tecLOCKED; short-circuit | verified |
| C30 | `src/xrpld/app/tx/detail/Escrow.cpp:1033-1041`; `apply_missing_escrow_token_feature_split` | tecINTERNAL on; tecNO_TARGET off | verified |
| C31 | `src/xrpld/app/tx/detail/Escrow.cpp:1046-1052; src/libxrpl/ledger/View.cpp:3956-3959`; `apply_finish_after_boundary_fix1571` | tecNO_PERMISSION at equality | verified |
| C32 | `src/xrpld/app/tx/detail/Escrow.cpp:1054-1057; src/libxrpl/ledger/View.cpp:3956-3959`; `apply_cancel_after_boundary_fix1571` | proceeds at equality; tecNO_PERMISSION after | verified |
| C33 | `src/xrpld/app/tx/detail/Escrow.cpp:1058-1075`; `apply_legacy_time_branch_without_fix1571` | inverted cancel comparison | verified |
| C34 | `src/xrpld/app/tx/detail/Escrow.cpp:1104-1107`; `apply_cached_invalid_condition_error` | tecCRYPTOCONDITION_ERROR | verified |
| C35 | `src/xrpld/app/tx/detail/Escrow.cpp:1087-1107`; `apply_recheck_condition_outcome` | tecINTERNAL; tecCRYPTOCONDITION_ERROR; proceed | verified |
| C36 | `src/xrpld/app/tx/detail/Escrow.cpp:1109-1115`; `apply_condition_not_in_entry_rejected` | tecCRYPTOCONDITION_ERROR | verified |
| C37 | `src/xrpld/app/tx/detail/Escrow.cpp:1117-1123`; `apply_condition_mismatch_or_absent_rejected` | tecCRYPTOCONDITION_ERROR; identical proceeds | verified |
| C38 | `src/xrpld/app/tx/detail/Escrow.cpp:1126-1130`; `apply_no_destination_tec_no_dst` | tecNO_DST | verified |
| C39 | `src/xrpld/app/tx/detail/Escrow.cpp:1132-1138`; `apply_deposit_preauth_gate` | passthrough on; skipped off | verified |
| C40 | `src/xrpld/app/tx/detail/Escrow.cpp:1142-1153`; `apply_owner_dir_failure_tef_bad_ledger` | tefBAD_LEDGER, no effects | verified |
| C41 | `src/xrpld/app/tx/detail/Escrow.cpp:1155-1166`; `apply_dest_dir_failure_after_owner_removed` | tefBAD_LEDGER, owner effect kept | verified |
| C42 | `src/xrpld/app/tx/detail/Escrow.cpp:1142-1223`; `apply_xrp_success_effects_order` | tesSUCCESS, erase last | verified |
| C43 | `src/xrpld/app/tx/detail/Escrow.cpp:1172-1175`; `apply_token_amount_without_feature_tem_disabled` | temDISABLED after dir removals | verified |
| C44 | `src/xrpld/app/tx/detail/Escrow.cpp:842-843`; `apply_issue_sender_issuer_tec_internal` | tecINTERNAL | verified |
| C45 | `src/xrpld/app/tx/detail/Escrow.cpp:845-846`; `apply_issue_receiver_issuer_no_credit` | tesSUCCESS, no credit, erased | verified |
| C46 | `src/xrpld/app/tx/detail/Escrow.cpp:848-891`; `apply_issue_line_creation_branches` | tecNO_LINE_INSUF_RESERVE; tecNO_LINE; create+credit | verified |
| C47 | `src/xrpld/app/tx/detail/Escrow.cpp:893-952`; `apply_issue_limit_and_transfer_fee` | tecLIMIT_EXCEEDED; fee deducted | verified |
| C48 | `src/xrpld/app/tx/detail/Escrow.cpp:974-996`; `apply_mpt_token_creation_branches` | tecINSUFFICIENT_RESERVE; tecNO_PERMISSION; create | verified |
| C49 | `src/xrpld/app/tx/detail/Escrow.cpp:1021-1027`; `apply_mpt_unlock_amount_arg_fix_token_escrow_v1` | full vs final amount argument | verified |
| C50 | `src/xrpld/app/tx/detail/Escrow.cpp:1200-1211`; `apply_issuer_dir_failure_after_unlock` | tefBAD_LEDGER, unlock kept, no erase | verified |
| C51 | `src/xrpld/app/tx/detail/Escrow.cpp:1216-1223; src/libxrpl/ledger/View.cpp:1110-1126`; `apply_source_owner_absent_count_noop_still_erases` | tesSUCCESS, count no-op, erased | verified |
| C52 | `include/xrpl/protocol/detail/transactions.macro:85; src/xrpld/app/tx/detail/Transactor.h:416-434`; `flow_format_rejected_precedes_gates_and_flags` | format_rejected | verified |
| C53 | `src/xrpld/app/tx/detail/Transactor.h:422-429`; `flow_extra_features_precedes_flags_and_preflight` | temDISABLED | verified |
| C54 | `src/xrpld/app/tx/detail/Transactor.h:425-429; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flow_invalid_flag_precedes_own_preflight` | temINVALID_FLAG | verified |
| C55 | `src/xrpld/app/tx/detail/Transactor.h:428-434; src/xrpld/app/tx/detail/Escrow.cpp:649-692`; `flow_own_preflight_precedes_sig_validated_fields` | temMALFORMED | verified |
| C56 | `src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `flow_generic_preclaim_failure_passthrough` | generic result passthrough | verified |
| C57 | `src/xrpld/app/tx/detail/Escrow.cpp:784-789,1033-1041`; `flow_preclaim_no_target_blocks_apply` | tecNO_TARGET, apply not reached | verified |
| C58 | `src/xrpld/app/tx/detail/Escrow.cpp:635-692,774-806,1030-1224`; `flow_full_success_xrp_and_condition_escrow` | tesSUCCESS, erase last | verified |
| C59 | `src/xrpld/app/tx/detail/Escrow.cpp:1126-1130,1030-1224`; `never_creates_destination_account` | no creation effect; tecNO_DST | verified |
