import copy
import importlib.util
import json
import hashlib
import shutil
import tempfile
from pathlib import Path
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('reconstruction', ROOT / 'scripts/build_2024_reconstruction.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

REMOVED_TSV = 'data/historical/sporq_raw_wr.tsv'
# October 11, 2026 receipt values (validation_v0.json), kept to prove the rebind's scope.
OCTOBER_LEDGER_METADATA_BINDING_SHA256 = '3e104c1b7e2a58f8ec83fa507dfb859a7dbdefa4d04e30db33b651003d155e9c'
OCTOBER_ALPHA_SCRIPT_SHA256 = 'a7d33fc19212955912635fcfaea3ab5380350dcddf36e5af17007491e11737f6'
OCTOBER_REMOVED_TSV_SHA256 = '5a5ea28442a0998fd8e7e014cf1b313cf98bf4f428a2bd3efc9094ca18df9a1f'
CONTEXT_2024 = 'data/processed/2024_prospect_context.json'
EXPORT_2024 = 'exports/promoted/rookie-alpha/2024_rookie_alpha_predraft_v0.json'
OCTOBER_CONTEXT_2024_SHA256 = 'a3ff0c423b262e29395afb0b463325c16eb7259c6f36f49d5bcbf5a3a1b6465a'
OCTOBER_EXPORT_2024_SHA256 = '2dffd50acbf9d6a63ec83a529b6102d2d01ef4324f97c77ad4c255a55a3d162c'
# December 15, 2026 receipt values (validation_v1.json, #319), before the 2022-2025 regrade.
REPAIR_LEDGER_METADATA_BINDING_SHA256 = '52f1ee78cbdeb476d329d18160d09810e77ab95d9082f4f232b6227a38941c5d'
REPAIR_ALPHA_SCRIPT_SHA256 = 'b003aef677e287faf84a9e644d331031c0a8bc0ff3a6f93e99b37d0f962029c7'
RESTRICTED_LEGACY_ALPHA_IDS = ('rb-trey-benson', 'rb-marshawn-lloyd', 'rb-blake-corum')


class ReconstructionAdmissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.facts = json.loads((ROOT / 'data/historical/reconstruction_2024/source_facts_v0.json').read_text())

    def test_missing_subject_cannot_look_like_complete_class(self):
        facts = copy.deepcopy(self.facts)
        facts['draft_day_records'].pop()
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            module.validate_facts(facts)

    def test_duplicate_identity_is_rejected(self):
        facts = copy.deepcopy(self.facts)
        facts['draft_day_records'][1]['player_id'] = facts['draft_day_records'][0]['player_id']
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            module.validate_facts(facts)

    def test_future_draft_operand_cannot_enter_college_lane(self):
        facts = copy.deepcopy(self.facts)
        facts['college_observations'][0]['stats']['overall_pick'] = 1
        with self.assertRaisesRegex(ValueError, 'leaked'):
            module.validate_facts(facts)

    def test_actual_draft_aliases_are_rejected_in_both_college_lanes(self):
        for lane in ['college_observations', 'mhj_college_seasons']:
            for field in ['actual_overall_pick', 'actual_draft_round', 'draft_team_name']:
                for nested in [False, True]:
                    with self.subTest(lane=lane, field=field, nested=nested):
                        facts = copy.deepcopy(self.facts)
                        row = facts[lane][0]
                        (row.setdefault('stats', {}) if nested else row)[field] = 4
                        with self.assertRaisesRegex(ValueError, 'leaked'):
                            module.validate_facts(facts)

    def test_arbitrary_college_free_text_is_rejected(self):
        facts = copy.deepcopy(self.facts)
        facts['mhj_college_seasons'][0]['note'] = 'Drafted fourth overall by Arizona'
        with self.assertRaisesRegex(ValueError, 'college observation field'):
            module.validate_facts(facts)

    def test_arbitrary_nested_college_object_is_rejected(self):
        facts = copy.deepcopy(self.facts)
        facts['mhj_college_seasons'][0]['landing'] = {'actual_overall_pick': 4}
        with self.assertRaisesRegex(ValueError, 'college observation field'):
            module.validate_facts(facts)

    def test_empty_draft_sources_are_rejected(self):
        facts = copy.deepcopy(self.facts)
        facts['draft_day_records'][0]['source_refs'] = []
        with self.assertRaisesRegex(ValueError, 'Unresolved draft fact'):
            module.validate_facts(facts)

    def test_draft_sources_are_bound_to_evidence_role_and_subject(self):
        mutations = [
            ['college-mhj'],
            ['nfl-draft-factbook', 'nflverse-draft-identity', 'college-mhj'],
        ]
        for refs in mutations:
            with self.subTest(refs=refs):
                facts = copy.deepcopy(self.facts)
                facts['draft_day_records'][0]['source_refs'] = refs
                with self.assertRaisesRegex(ValueError, 'Draft source does not match evidence role'):
                    module.validate_facts(facts)

    def test_core_draft_source_ids_are_bound_to_retained_evidence(self):
        replacements = {
            'url': 'https://ohiostatebuckeyes.com/sports/football/roster/marvin-harrison-jr-/5776',
            'sha256': '0' * 64,
            'rights_scope': 'Unrelated college profile.',
        }
        for field, value in replacements.items():
            with self.subTest(field=field):
                facts = copy.deepcopy(self.facts)
                source = next(row for row in facts['source_ledger']
                              if row['source_id'] == 'nfl-draft-factbook')
                source[field] = value
                with self.assertRaisesRegex(ValueError, 'Invalid core draft source binding'):
                    module.validate_facts(facts)

    def test_supplemental_draft_source_ids_are_bound_to_retained_evidence(self):
        facts = copy.deepcopy(self.facts)
        sources = {row['source_id']: row for row in facts['source_ledger']}
        sources['draft-penix-name']['url'] = sources['draft-tracy-name']['url']
        with self.assertRaisesRegex(ValueError, 'Invalid supplemental draft source binding'):
            module.validate_facts(facts)

    def test_complete_draft_source_receipts_are_bound(self):
        for source_id in ['nfl-draft-factbook', 'nflverse-draft-identity',
                          'draft-penix-name', 'draft-tracy-name', 'draft-milton-name']:
            source = next(row for row in self.facts['source_ledger']
                          if row['source_id'] == source_id)
            replacements = {'retrieved_on': '2030-01-01'}
            if 'snapshot_note' in source:
                replacements['snapshot_note'] = 'Changed retained receipt.'
            for field, value in replacements.items():
                with self.subTest(source_id=source_id, field=field):
                    facts = copy.deepcopy(self.facts)
                    changed = next(row for row in facts['source_ledger']
                                   if row['source_id'] == source_id)
                    changed[field] = value
                    with self.assertRaisesRegex(ValueError, 'Invalid retained source receipt binding'):
                        module.validate_facts(facts)

    def test_draft_handoff_requires_retained_unavailable_state(self):
        mutations = [
            {**self.facts['draft_handoff'], 'status': 'available'},
            {'status': 'unavailable'},
            {**self.facts['draft_handoff'], 'artifact': 'unqualified.json'},
            {'status': 'unavailable', 'note': 'Canonical handoff is available.'},
            None,
        ]
        for handoff in mutations:
            with self.subTest(handoff=handoff):
                facts = copy.deepcopy(self.facts)
                facts['draft_handoff'] = handoff
                with self.assertRaisesRegex(ValueError, 'Invalid unavailable draft handoff'):
                    module.validate_facts(facts)

    def test_college_source_ids_are_bound_to_retained_evidence(self):
        facts = copy.deepcopy(self.facts)
        sources = {row['source_id']: row for row in facts['source_ledger']}
        sources['college-caleb']['url'] = sources['college-maye']['url']
        sources['college-caleb']['sha256'] = sources['college-maye']['sha256']
        with self.assertRaisesRegex(ValueError, 'Invalid college source binding'):
            module.validate_facts(facts)

    def test_college_source_receipts_are_completely_bound(self):
        replacements = {
            'bytes': 1,
            'retrieved_at': '2026-10-11T00:00:00+00:00',
            'snapshot_note': 'Different retained receipt note.',
            'rights_scope': 'Different factual-use scope.',
        }
        for field, value in replacements.items():
            with self.subTest(field=field):
                facts = copy.deepcopy(self.facts)
                source = next(row for row in facts['source_ledger']
                              if row['source_id'] == 'college-caleb')
                source[field] = value
                with self.assertRaisesRegex(ValueError, 'Invalid college source binding'):
                    module.validate_facts(facts)

    def test_source_ledger_status_is_exactly_unpromoted(self):
        for status in ['promoted', 'unpromoted', None]:
            with self.subTest(status=status):
                facts = copy.deepcopy(self.facts)
                facts['status'] = status
                with self.assertRaisesRegex(ValueError, 'Wrong class or promotion state'):
                    module.validate_facts(facts)

    def test_source_ledger_top_level_schema_is_exact(self):
        for field in self.facts:
            with self.subTest(missing=field):
                facts = copy.deepcopy(self.facts)
                facts.pop(field)
                with self.assertRaisesRegex(ValueError, 'Unexpected or missing source-ledger field'):
                    module.validate_facts(facts)
        for facts in [None, [], {**self.facts, 'scouting_claim': 'Unretained claim.'}]:
            with self.subTest(facts=facts):
                with self.assertRaisesRegex(ValueError, 'Unexpected or missing source-ledger field'):
                    module.validate_facts(facts)

    def test_retained_ledger_metadata_edits_are_rejected_before_build(self):
        mutations = [
            ('artifact', 'unretained_source_claim'),
            ('artifact', None),
            ('retrieved_on', 'not-a-date'),
            ('retrieved_on', '2026-10-11'),
            ('identity_notes', ['Unretained player claim.']),
            ('identity_notes', None),
            ('cohort', {**self.facts['cohort'], 'definition': 'Unretained cohort claim.'}),
            ('normalization_population', {
                **self.facts['normalization_population'], 'effect': 'Grades are qualified.'}),
            ('source_conflicts', [{
                **self.facts['source_conflicts'][0], 'note': 'The source conflict is resolved.'}]),
        ]
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                facts = copy.deepcopy(self.facts)
                facts[field] = value
                with tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    for relative in facts['repo_file_bindings']:
                        target = root / relative
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(ROOT / relative, target)
                    source = root / 'data/historical/reconstruction_2024/source_facts_v0.json'
                    source.parent.mkdir(parents=True, exist_ok=True)
                    source.write_text(json.dumps(facts, indent=2) + '\n')
                    for operation in [module.validate_facts, module.build]:
                        with self.assertRaisesRegex(ValueError, 'Invalid retained ledger metadata binding'):
                            operation(facts, root=root)

    def test_pre_draft_cutoff_is_pinned_to_documented_boundary(self):
        for cutoff in ['2026-01-01', 'not-a-date', '2024-04-23T23:59:59Z']:
            with self.subTest(cutoff=cutoff):
                facts = copy.deepcopy(self.facts)
                facts['pre_draft_cutoff'] = cutoff
                with self.assertRaisesRegex(ValueError, 'Invalid pre-draft cutoff'):
                    module.validate_facts(facts)

    def test_base_commit_is_pinned_to_documented_revision(self):
        facts = copy.deepcopy(self.facts)
        facts['base_commit'] = '0' * 40
        with self.assertRaisesRegex(ValueError, 'Invalid base commit'):
            module.validate_facts(facts)

    def test_repository_binding_set_is_complete_and_exact(self):
        mutations = []
        missing = copy.deepcopy(self.facts)
        missing['repo_file_bindings'].pop('data/raw/2024_real_seed_pool.json')
        mutations.append(missing)
        extra = copy.deepcopy(self.facts)
        extra['repo_file_bindings']['unrelated.json'] = '0' * 64
        mutations.append(extra)
        for facts in mutations:
            with self.subTest(paths=sorted(facts['repo_file_bindings'])):
                with self.assertRaisesRegex(ValueError, 'Invalid repository binding set'):
                    module.validate_facts(facts)

    def test_normalization_metadata_is_unavailable_and_allowlisted(self):
        mutations = [
            {'status': 'available', 'actual_overall_pick': 4},
            {**self.facts['normalization_population'], 'actual_overall_pick': 4},
        ]
        for normalization in mutations:
            with self.subTest(normalization=normalization):
                facts = copy.deepcopy(self.facts)
                facts['normalization_population'] = normalization
                with self.assertRaisesRegex(ValueError, 'Invalid normalization population'):
                    module.validate_facts(facts)
        coverage = module.build(self.facts)['coverage_matrix_v0.json']
        self.assertEqual(tuple(coverage['model']['normalization_status']),
                         module.NORMALIZATION_FIELDS)

    def test_mutated_facts_cannot_claim_retained_source_hash(self):
        facts = copy.deepcopy(self.facts)
        # Record order is valid, but supplied facts must still match the retained file.
        facts['draft_day_records'].reverse()
        with self.assertRaisesRegex(ValueError, 'do not match retained source ledger'):
            module.build(facts)

    def test_college_observations_are_bound_to_retained_evidence(self):
        mutations = []
        final_season = copy.deepcopy(self.facts)
        final_season['college_observations'][0]['stats']['passing_yards'] += 1
        mutations.append(final_season)
        mhj_history = copy.deepcopy(self.facts)
        mhj_history['mhj_college_seasons'][0]['games'] += 1
        mutations.append(mhj_history)
        for facts in mutations:
            with self.subTest(facts=facts):
                with self.assertRaisesRegex(ValueError, 'Invalid college observation evidence binding'):
                    module.validate_facts(facts)

    def test_staging_source_hash_uses_supplied_root(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in self.facts['repo_file_bindings']:
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, target)
            relative = 'data/historical/reconstruction_2024/source_facts_v0.json'
            source = root / relative
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_text(json.dumps(self.facts, indent=4) + '\n')
            facts = json.loads(source.read_text())
            artifacts = module.build(facts, root=root)
            expected = hashlib.sha256(source.read_bytes()).hexdigest()
            self.assertNotEqual(expected, module.sha(ROOT / relative))
            for artifact in artifacts.values():
                if isinstance(artifact, dict):
                    self.assertEqual(artifact['source_facts_sha256'], expected)

    def test_shared_builder_does_not_claim_structural_input_isolation(self):
        card = module.build(self.facts)['predraft_cards/2024_wr_marvin_harrison_jr_predraft_v0.json']
        self.assertNotIn('nfl_outcome_fields_available_to_card_builder', card)
        self.assertIn('No structural input isolation', card['input_separation_policy'])

    def test_card_projects_only_allowlisted_college_fields(self):
        card = module.build(self.facts)['predraft_cards/2024_wr_marvin_harrison_jr_predraft_v0.json']
        self.assertTrue(all(set(row) == module.MHJ_SEASON_KEYS for row in card['college_production']))

    def test_unresolved_provenance_is_rejected(self):
        facts = copy.deepcopy(self.facts)
        facts['college_observations'][0]['source_refs'] = ['invented-source']
        with self.assertRaisesRegex(ValueError, 'Unresolved college source'):
            module.validate_facts(facts)

    def test_college_sources_are_bound_to_the_observed_player(self):
        mutations = [
            ('college_observations', ['college-maye']),
            ('mhj_college_seasons', ['college-caleb']),
        ]
        for lane, refs in mutations:
            with self.subTest(lane=lane):
                facts = copy.deepcopy(self.facts)
                facts[lane][0]['source_refs'] = refs
                with self.assertRaisesRegex(ValueError, 'source does not match observed player'):
                    module.validate_facts(facts)

    def test_college_source_refs_require_a_string_list(self):
        for lane in ['college_observations', 'mhj_college_seasons']:
            with self.subTest(lane=lane):
                facts = copy.deepcopy(self.facts)
                source = facts[lane][0]['source_refs'][0]
                facts[lane][0]['source_refs'] = {source: {'actual_overall_pick': 4}}
                with self.assertRaisesRegex(ValueError, 'Unresolved college source'):
                    module.validate_facts(facts)

    def test_allowlisted_college_values_reject_nested_objects(self):
        facts = copy.deepcopy(self.facts)
        facts['mhj_college_seasons'][0]['games'] = {'count': 13}
        with self.assertRaisesRegex(ValueError, 'Non-factual count operand'):
            module.validate_facts(facts)
        facts = copy.deepcopy(self.facts)
        facts['college_observations'][-1]['source_locators'] = {
            facts['college_observations'][-1]['source_refs'][0]: {'page': 4}
        }
        with self.assertRaisesRegex(ValueError, 'Invalid college source locator'):
            module.validate_facts(facts)

    def test_derived_stat_groups_must_be_complete_and_nonzero(self):
        mutations = [
            {'attempts': 10},
            {'passing_tds': 10},
            {'completions': 0, 'attempts': 0, 'passing_yards': 0},
            {'rush_attempts': 0, 'rush_yards': 0},
            {'receptions': 0, 'receiving_yards': 0},
        ]
        for stats in mutations:
            with self.subTest(stats=stats):
                facts = copy.deepcopy(self.facts)
                facts['college_observations'][0]['stats'] = stats
                with self.assertRaisesRegex(ValueError, 'Incomplete or zero-denominator'):
                    module.validate_facts(facts)

    def test_final_season_observations_are_2023_only(self):
        facts = copy.deepcopy(self.facts)
        facts['college_observations'][0]['season'] = 2022
        with self.assertRaisesRegex(ValueError, 'Ineligible college season'):
            module.validate_facts(facts)
        module.validate_facts(self.facts)

    def test_mhj_history_requires_exactly_one_row_per_season(self):
        facts = copy.deepcopy(self.facts)
        facts['mhj_college_seasons'][0]['season'] = 2022
        with self.assertRaisesRegex(ValueError, 'Incomplete or duplicate MHJ'):
            module.validate_facts(facts)

    def test_mhj_final_season_rows_must_reconcile(self):
        facts = copy.deepcopy(self.facts)
        facts['college_observations'] = [row for row in facts['college_observations']
                                         if row['player_id'] != module.MHJ]
        with self.assertRaisesRegex(ValueError, 'MHJ final-season observations do not reconcile'):
            module.validate_facts(facts)
        facts = copy.deepcopy(self.facts)
        mhj = next(row for row in facts['college_observations']
                   if row['player_id'] == module.MHJ)
        mhj['stats']['receiving_yards'] += 1
        with self.assertRaisesRegex(ValueError, 'MHJ final-season observations do not reconcile'):
            module.validate_facts(facts)

    def test_landing_facts_derive_from_validated_mhj_draft_row(self):
        mhj = next(row for row in self.facts['draft_day_records']
                   if row['player_id'] == module.MHJ)
        landing = module.build(self.facts)[
            'landing_context/2024_wr_marvin_harrison_jr_landing_context_v0.json']
        self.assertEqual(landing['draft_team'], mhj['draft_team'])
        self.assertEqual(landing['actual_draft_round'], mhj['draft_round'])
        self.assertEqual(landing['actual_overall_pick'], mhj['overall_pick'])

    def test_draft_census_rejects_and_projects_unadmitted_fields(self):
        facts = copy.deepcopy(self.facts)
        facts['draft_day_records'][0]['fantasy_points'] = 100
        with self.assertRaisesRegex(ValueError, 'draft record field'):
            module.validate_facts(facts)
        census = module.build(self.facts)['2024_skill_class_census_v0.json']
        self.assertTrue(all(tuple(row) == module.DRAFT_RECORD_FIELDS for row in census['players']))

    def test_draft_census_validates_admitted_field_values(self):
        mutations = [
            ('class_year', 2025, 'draft record value'),
            ('draft_round', True, 'draft record value'),
            ('primary_locator', {'pdf_page': {'fantasy_points': 100}, 'column': 'left'}, 'draft source locator'),
        ]
        for field, value, message in mutations:
            with self.subTest(field=field):
                facts = copy.deepcopy(self.facts)
                facts['draft_day_records'][0][field] = value
                with self.assertRaisesRegex(ValueError, message):
                    module.validate_facts(facts)

    def test_draft_census_values_are_bound_to_retained_evidence(self):
        facts = copy.deepcopy(self.facts)
        caleb = next(row for row in facts['draft_day_records']
                     if row['player_id'] == 'qb-caleb-williams')
        caleb['overall_pick'] = 5
        with self.assertRaisesRegex(ValueError, 'Invalid draft record evidence binding'):
            module.validate_facts(facts)

    def test_draft_team_code_and_name_must_reconcile(self):
        facts = copy.deepcopy(self.facts)
        mhj = next(row for row in facts['draft_day_records']
                   if row['player_id'] == module.MHJ)
        mhj['draft_team'] = 'NYG'
        with self.assertRaisesRegex(ValueError, 'Invalid draft record value'):
            module.validate_facts(facts)

    def test_mhj_card_identity_reconciles_to_validated_draft_row(self):
        facts = copy.deepcopy(self.facts)
        mhj = next(row for row in facts['draft_day_records']
                   if row['player_id'] == module.MHJ)
        mhj['school'] = 'Michigan'
        with self.assertRaisesRegex(ValueError, 'Invalid MHJ draft identity'):
            module.validate_facts(facts)
        card = module.build(self.facts)[
            'predraft_cards/2024_wr_marvin_harrison_jr_predraft_v0.json']
        retained_mhj = next(row for row in self.facts['draft_day_records']
                            if row['player_id'] == module.MHJ)
        self.assertEqual(card['identity']['school'], retained_mhj['school'])

    def test_legacy_seed_rows_require_final_season_observations(self):
        facts = copy.deepcopy(self.facts)
        facts['college_observations'] = facts['college_observations'][1:]
        with self.assertRaisesRegex(ValueError, 'Missing final-season observation'):
            module.validate_facts(facts)

    def test_source_ledger_requires_qualified_retrieval_metadata(self):
        facts = copy.deepcopy(self.facts)
        facts['source_ledger'].append({'source_id': 'new-source'})
        facts['college_observations'][0]['source_refs'] = ['new-source']
        with self.assertRaisesRegex(ValueError, 'Invalid source ledger entry'):
            module.validate_facts(facts)

    def test_identity_resolutions_are_validated_and_projected(self):
        mutations = [
            ('fantasy_points', 100, 'identity resolution field'),
            ('pick', 5, 'identity resolution linkage'),
            ('name_source_refs', ['invented-source'], 'Unresolved identity source'),
            ('name_source_refs', ['college-caleb'], 'sources do not match draft row'),
        ]
        for field, value, message in mutations:
            with self.subTest(field=field):
                facts = copy.deepcopy(self.facts)
                facts['identity_resolutions'][0][field] = value
                with self.assertRaisesRegex(ValueError, message):
                    module.validate_facts(facts)
        census = module.build(self.facts)['2024_skill_class_census_v0.json']
        self.assertTrue(all(tuple(row) == module.IDENTITY_RESOLUTION_FIELDS
                            for row in census['identity_resolutions']))

    def test_identity_resolution_set_is_complete(self):
        facts = copy.deepcopy(self.facts)
        facts['identity_resolutions'] = facts['identity_resolutions'][1:]
        with self.assertRaisesRegex(ValueError, 'Incomplete identity resolution set'):
            module.validate_facts(facts)

    def test_source_side_identity_resolution_values_are_bound(self):
        facts = copy.deepcopy(self.facts)
        resolution = next(row for row in facts['identity_resolutions'] if row['pick'] == 4)
        resolution['primary_name'] = 'Caleb Williams'
        resolution['secondary_name'] = 'Caleb Williams'
        with self.assertRaisesRegex(ValueError, 'Invalid identity resolution evidence binding'):
            module.validate_facts(facts)

    def test_retained_source_conflict_is_required_and_projected(self):
        facts = copy.deepcopy(self.facts)
        facts['source_conflicts'] = []
        with self.assertRaisesRegex(ValueError, 'Missing retained source conflict'):
            module.validate_facts(facts)
        facts = copy.deepcopy(self.facts)
        facts['source_conflicts'][0]['observations'][1]['value'] = 906
        with self.assertRaisesRegex(ValueError, 'Invalid retained source conflict'):
            module.validate_facts(facts)
        audit = module.build(self.facts)['input_integrity_audit_v0.json']
        self.assertEqual(tuple(audit['source_conflicts'][0]), module.SOURCE_CONFLICT_FIELDS)

    def test_cohort_metadata_must_match_the_validated_census(self):
        mutations = [('total', 77), ('counts', {'QB': 78})]
        for field, value in mutations:
            with self.subTest(field=field):
                facts = copy.deepcopy(self.facts)
                facts['cohort'][field] = value
                with self.assertRaisesRegex(ValueError, 'Invalid cohort metadata'):
                    module.validate_facts(facts)

    def test_receiving_efficiency_does_not_require_touchdown_field(self):
        audit = module.build(self.facts)['input_integrity_audit_v0.json']
        brooks = next(row for row in audit['rows'] if row['player_id'] == 'rb-jonathon-brooks')
        self.assertEqual(brooks['candidate_2023_stats']['yards_per_reception'], 11.4)

    def test_missing_operands_do_not_emit_fallback_grade(self):
        artifacts = module.build(self.facts)
        rows = artifacts['coverage_matrix_v0.json']['players']
        self.assertTrue(all(x['pre_draft_grade']['value'] is None and x['post_draft_grade']['value'] is None for x in rows))
        mhj = artifacts['predraft_cards/2024_wr_marvin_harrison_jr_predraft_v0.json']
        self.assertNotIn('actual_overall_pick', mhj)
        self.assertNotIn('draft_team', mhj)
        testing = mhj['athletic_testing']
        self.assertEqual(testing['status'], 'unavailable')
        self.assertIsNone(testing['ras_0_100'])
        self.assertNotIn('sporq_0_100', testing)
        self.assertNotIn('source_ref', testing)

    def test_ledger_metadata_rebind_changes_only_repository_bindings(self):
        # The October 11 metadata digest still reproduces once the October bindings
        # are restored, so the December rebind touched nothing else in the metadata.
        facts = copy.deepcopy(self.facts)
        facts['repo_file_bindings'] = {
            **facts['repo_file_bindings'],
            'scripts/compute_rookie_alpha.py': OCTOBER_ALPHA_SCRIPT_SHA256,
            CONTEXT_2024: OCTOBER_CONTEXT_2024_SHA256,
            EXPORT_2024: OCTOBER_EXPORT_2024_SHA256,
            REMOVED_TSV: OCTOBER_REMOVED_TSV_SHA256,
        }
        digest = hashlib.sha256(json.dumps(
            {key: facts[key] for key in module.LEDGER_METADATA_FIELDS},
            sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        self.assertEqual(digest, OCTOBER_LEDGER_METADATA_BINDING_SHA256)
        self.assertNotEqual(digest, module.LEDGER_METADATA_BINDING_SHA256)

    def test_removed_input_is_not_bound_or_required(self):
        self.assertNotIn(REMOVED_TSV, module.REPO_FILE_BINDING_PATHS)
        self.assertNotIn(REMOVED_TSV, self.facts['repo_file_bindings'])
        self.assertFalse((ROOT / REMOVED_TSV).exists())
        artifacts = module.build(self.facts)
        self.assertEqual(len(artifacts), 6)

    def test_rebinding_removed_input_is_rejected(self):
        facts = copy.deepcopy(self.facts)
        facts['repo_file_bindings'][REMOVED_TSV] = OCTOBER_REMOVED_TSV_SHA256
        with self.assertRaisesRegex(ValueError, 'Invalid repository binding set'):
            module.validate_facts(facts)

    def test_remaining_bound_inputs_still_reject_tampering(self):
        for relative in sorted(self.facts['repo_file_bindings']):
            with self.subTest(path=relative):
                with tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    for bound in self.facts['repo_file_bindings']:
                        target = root / bound
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(ROOT / bound, target)
                    with (root / relative).open('a') as handle:
                        handle.write(' ')
                    with self.assertRaisesRegex(ValueError, 'Pinned repository input changed: ' + relative):
                        module.validate_facts(self.facts, root=root)

    def test_generated_artifacts_carry_no_restricted_athletic_input(self):
        for name, artifact in module.build(self.facts).items():
            text = artifact if isinstance(artifact, str) else json.dumps(artifact)
            with self.subTest(artifact=name):
                self.assertNotIn('sporq', text.lower())
                self.assertNotIn(REMOVED_TSV, text)
        for name in module.build(self.facts):
            with self.subTest(checked_in=name):
                text = (ROOT / 'data/historical/reconstruction_2024' / name).read_text()
                self.assertNotIn('sporq', text.lower())

    def test_regrade_rebind_changes_only_three_repository_bindings(self):
        # Restoring the #319 bindings for the producer, the 2024 context and the 2024
        # export gives back the #319 digest, so the regrade touched no other metadata.
        facts = copy.deepcopy(self.facts)
        facts['repo_file_bindings'] = {
            **facts['repo_file_bindings'],
            'scripts/compute_rookie_alpha.py': REPAIR_ALPHA_SCRIPT_SHA256,
            CONTEXT_2024: OCTOBER_CONTEXT_2024_SHA256,
            EXPORT_2024: OCTOBER_EXPORT_2024_SHA256,
        }
        digest = hashlib.sha256(json.dumps(
            {key: facts[key] for key in module.LEDGER_METADATA_FIELDS},
            sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        self.assertEqual(digest, REPAIR_LEDGER_METADATA_BINDING_SHA256)
        self.assertNotEqual(digest, module.LEDGER_METADATA_BINDING_SHA256)

    def test_bound_2024_export_has_no_restricted_athletic_source(self):
        export = json.loads((ROOT / EXPORT_2024).read_text())
        for row in export['players']:
            with self.subTest(player_id=row['player_id']):
                self.assertNotIn(row['scores']['athletic_source'], module.RESTRICTED_ATHLETIC_SOURCES)
                self.assertFalse(any(metric.get('metric') == 'sporq_percentile'
                                     for metric in row.get('exceptional_metrics') or []))

    def test_regraded_legacy_alpha_scores_come_from_the_bound_export(self):
        export = {row['player_id']: row for row in json.loads((ROOT / EXPORT_2024).read_text())['players']}
        coverage = module.build(self.facts)['coverage_matrix_v0.json']
        self.assertEqual(coverage['model']['existing_export_run_id'],
                         json.loads((ROOT / EXPORT_2024).read_text())['run_id'])
        rows = {row['player_id']: row for row in coverage['players']}
        self.assertEqual(module.REGRADED_LEGACY_ALPHA_IDS, frozenset(RESTRICTED_LEGACY_ALPHA_IDS))
        for pid in RESTRICTED_LEGACY_ALPHA_IDS:
            with self.subTest(player_id=pid):
                row = rows[pid]
                self.assertEqual(row['legacy_alpha_score'], export[pid]['scores']['rookie_alpha_0_100'])
                self.assertEqual(row['legacy_alpha_qualification'], 'unqualified_existing_output_preserved')
                self.assertIsNone(row['legacy_alpha_withheld_reason'])
                self.assertEqual(row['legacy_alpha_regrade_note'], module.LEGACY_ALPHA_REGRADE_NOTE)
        preserved = [row for pid, row in rows.items()
                     if row['legacy_alpha_row_present'] and pid not in RESTRICTED_LEGACY_ALPHA_IDS]
        self.assertEqual(len(preserved), 12)
        for row in preserved:
            with self.subTest(player_id=row['player_id']):
                self.assertEqual(row['legacy_alpha_score'], export[row['player_id']]['scores']['rookie_alpha_0_100'])
                self.assertEqual(row['legacy_alpha_qualification'], 'unqualified_existing_output_preserved')
                self.assertIsNone(row['legacy_alpha_withheld_reason'])
                self.assertIsNone(row['legacy_alpha_regrade_note'])

    def test_restricted_athletic_source_in_export_is_still_withheld(self):
        # Guard: if a restricted athletic source ever reappears in the bound export,
        # the matrix withholds the number instead of republishing it.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in [*self.facts['repo_file_bindings'], 'data/historical/reconstruction_2024/source_facts_v0.json']:
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, target)
            export = json.loads((root / EXPORT_2024).read_text())
            for row in export['players']:
                if row['player_id'] == 'rb-trey-benson':
                    row['scores']['athletic_source'] = 'RAS_SPORQ_BLEND'
            (root / EXPORT_2024).write_text(json.dumps(export))
            with mock.patch.object(module, 'validate_facts'):
                coverage = module.build(self.facts, root=root)['coverage_matrix_v0.json']
        row = next(row for row in coverage['players'] if row['player_id'] == 'rb-trey-benson')
        self.assertIsNone(row['legacy_alpha_score'])
        self.assertEqual(row['legacy_alpha_qualification'], 'withheld_restricted_athletic_input')
        self.assertEqual(row['legacy_alpha_withheld_reason'], module.LEGACY_ALPHA_WITHHELD_REASON)
        self.assertIsNone(row['legacy_alpha_regrade_note'])

    def test_mhj_testing_is_plain_unavailable_in_matrix(self):
        coverage = module.build(self.facts)['coverage_matrix_v0.json']
        mhj = next(row for row in coverage['players'] if row['player_id'] == module.MHJ)
        self.assertEqual(mhj['testing_status'], 'not_qualified_in_this_pass')
        self.assertFalse(any('dnq' in blocker.lower() for blocker in mhj['pre_draft_grade']['blockers']))


if __name__ == '__main__':
    unittest.main()
