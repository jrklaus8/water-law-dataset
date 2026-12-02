#!/usr/bin/env bash
# Regenerate every derived file in dependency order, then run the verifier. Run from legal-last-mile-systematic-review/.
# (build_evidence_map.py is not part of this: the evidence map is edited in place by dated scripts.)
set -euo pipefail
cd "$(dirname "$0")/../.."
for s in current_figures:--write audit_data_quality build_fulltext_request_list audit_sparse_records build_reclassification_proposal build_a16_adjudication_sheet audit_exclusion_basis sensitivity_analysis propose_family_vocabulary propose_design_vocabulary audit_effect_size_families audit_includes_criterion3 build_second_extractor_sample build_missing_fulltext_list sheet_xlsx build_figures \
         build_preliminary_report build_report_html build_manuscript_pieces build_manuscript_draft build_supporting_texts build_executive_summary build_study_audit_trail build_ai_use_ledger build_weakness_register build_evidence_atlas build_start_here build_deviation_error_registers build_data_manifest; do
  name="${s%%:*}"; arg=""; [[ "$s" == *:* ]] && arg="${s#*:}"
  python3 "code/analysis/${name}.py" $arg | tail -1
done
python3 code/analysis/meta/reliability_meta_analysis.py > /dev/null
for t in test_a16_pipeline test_second_extractor_scoring test_analysis_helpers test_r_templates test_current_figures_independent test_search_reconciliation test_database_integrity test_sensitivity_invariants test_swim_direction_coding test_fix_documented_counts test_sheet_xlsx test_executive_summary test_source_text_tools test_swim_dossier test_evidence_atlas test_reader_guides test_study_audit_trail test_ai_use_ledger test_weakness_register test_registers test_audit_rules test_deduplicate test_search_adapters test_update_full_text_record test_bulk_import_full_text test_a6_second_ai_tools test_reliability_meta_analysis; do
  python3 "code/tests/$t.py" > /tmp/test_$t.log 2>&1 || { cat "/tmp/test_$t.log"; echo "TEST FAILED: $t"; exit 1; }
  tail -1 "/tmp/test_$t.log"
done
python3 code/analysis/verify_repository.py | tail -3
