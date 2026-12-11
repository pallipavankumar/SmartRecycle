import unittest

from pydantic import ValidationError

from backend import server
from backend.ai_client import ProviderUnavailable, validate_json
from backend.schemas import WASTE_CLASSIFICATION_SCHEMA
from backend.test_pipeline import ANALYSIS
from backend.waste_classification import WasteClassification


class WasteClassificationTests(unittest.TestCase):
    def classify(self, waste=None, **changes):
        data = {**ANALYSIS, **changes}
        data['waste_classification'] = waste or {}
        return server.check_identification(server.Analysis.model_validate(data)).waste_classification

    def test_natural_scraps_can_be_biodegradable_and_compostable(self):
        result = self.classify({'biodegradability': 'biodegradable', 'compostability': 'compostable',
                               'recovery': 'composting'}, category='Organic', object_name='Banana peel')
        self.assertEqual(result.biodegradability, 'biodegradable')
        self.assertEqual(result.compostability, 'compostable')
        self.assertEqual(result.recovery, 'composting')

    def test_non_biodegradable_does_not_mean_non_recyclable(self):
        for category in ('Glass', 'Metal'):
            with self.subTest(category=category):
                result = self.classify({'recovery': 'recyclable'}, category=category)
                self.assertEqual(result.biodegradability, 'non_biodegradable')
                self.assertEqual(result.recovery, 'recyclable')
                self.assertEqual(result.compostability, 'not_compostable')

    def test_manufactured_plastic_claims_require_label_and_facility_check(self):
        result = self.classify({'biodegradability': 'biodegradable', 'compostability': 'compostable',
                               'recovery': 'composting'}, category='Plastic')
        self.assertEqual(result.biodegradability, 'unknown')
        self.assertEqual(result.compostability, 'check_conditions')
        self.assertEqual(result.recovery, 'check_local_rules')

    def test_bonded_layers_remain_mixed_or_unknown_without_forcing_a_bin(self):
        result = self.classify(ANALYSIS['waste_classification'])
        self.assertEqual(result.biodegradability, 'mixed')
        self.assertEqual(result.recovery, 'check_local_rules')
        unverified = self.classify({'biodegradability': 'biodegradable'})
        self.assertEqual(unverified.biodegradability, 'unknown')

    def test_actual_electronics_override_casing_and_incorrect_compost_labels(self):
        result = self.classify({'biodegradability': 'biodegradable', 'compostability': 'compostable',
                               'recovery': 'recyclable'}, category='Plastic', item_kind='electronic_device',
                               object_name='CMF Buds case', electronic_features=['charging_contacts'])
        self.assertEqual(result.biodegradability, 'non_biodegradable')
        self.assertEqual(result.special_handling, ['e_waste'])
        self.assertEqual(result.recovery, 'special_collection')
        self.assertEqual(result.compostability, 'not_compostable')
        self.assertIn('intact', result.disposal_advice)

    def test_retail_box_or_separate_cover_is_not_electronic_waste(self):
        for kind, category in (('packaging', 'Paper'), ('protective_accessory', 'Plastic')):
            with self.subTest(kind=kind):
                result = self.classify({'special_handling': ['e_waste'], 'recovery': 'recyclable'},
                                       item_kind=kind, category=category)
                self.assertEqual(result.special_handling, [])
                self.assertEqual(result.recovery, 'recyclable')

    def test_hazardous_items_are_not_sent_to_normal_recycling_or_compost(self):
        result = self.classify({'special_handling': ['hazardous'], 'recovery': 'recyclable',
                               'compostability': 'compostable'}, category='Plastic')
        self.assertEqual(result.recovery, 'special_collection')
        self.assertEqual(result.compostability, 'not_compostable')
        self.assertIn('adult', result.disposal_advice)

    def test_uncertain_identification_clears_confident_waste_labels(self):
        for changes in ({'identification_confidence': 'low'}, {'category': 'Unknown'}, {'visual_evidence': []}):
            with self.subTest(changes=changes):
                result = self.classify({'biodegradability': 'biodegradable', 'recovery': 'recyclable',
                                       'special_handling': ['hazardous']}, **changes)
                self.assertEqual(result.biodegradability, 'unknown')
                self.assertEqual(result.recovery, 'unknown')
                self.assertEqual(result.special_handling, [])

    def test_invalid_generated_enums_fail_provider_and_application_validation(self):
        data = {**WasteClassification().model_dump(), 'biodegradability': 'degradable'}
        with self.assertRaises(ProviderUnavailable):
            validate_json(data, WASTE_CLASSIFICATION_SCHEMA)
        with self.assertRaises(ValidationError):
            WasteClassification.model_validate(data)

    def test_missing_assessment_never_invents_an_old_items_properties(self):
        data = {key: value for key, value in ANALYSIS.items() if key != 'waste_classification'}
        result = server.check_identification(server.Analysis.model_validate(data))
        self.assertEqual(result.waste_classification.biodegradability, 'unknown')
        self.assertEqual(result.waste_classification.recovery, 'unknown')
