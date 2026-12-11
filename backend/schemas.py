"""Strict Responses structured-output schemas; application validation follows."""
def object_schema(properties):
    return {'type': 'object', 'properties': properties,
            'required': list(properties), 'additionalProperties': False}


TEXT = {'type': 'string'}
STRINGS = {'type': 'array', 'items': TEXT}
ELECTRONIC_FEATURES = {
    'charging_contacts': 'charging contacts', 'power_or_data_port': 'a power or data port',
    'earpieces': 'earbud or headphone earpieces', 'speaker_or_microphone': 'a speaker or microphone assembly',
    'electronic_display': 'an electronic display', 'circuit_board': 'a circuit board',
    'battery_compartment': 'a battery compartment', 'power_cord': 'a power cable',
    'status_indicator': 'an electronic status indicator', 'electronic_controls': 'electronic controls',
}
WASTE_CLASSIFICATION_SCHEMA = object_schema({
    'biodegradability': {'type': 'string', 'enum': ['biodegradable', 'non_biodegradable', 'mixed', 'unknown']},
    'compostability': {'type': 'string', 'enum': ['compostable', 'not_compostable', 'check_conditions', 'unknown']},
    'recovery': {'type': 'string', 'enum': ['recyclable', 'composting', 'special_collection', 'residual', 'check_local_rules', 'unknown']},
    'special_handling': {'type': 'array', 'items': {'type': 'string', 'enum': ['e_waste', 'hazardous']}},
    'reason': TEXT, 'disposal_advice': TEXT,
})
ANALYSIS_SCHEMA = object_schema({
    'object_name': TEXT,
    'category': {'type': 'string', 'enum': ['Organic', 'Plastic', 'Paper', 'Metal',
                                         'Glass', 'E-Waste', 'Composite', 'Unknown']},
    'description': TEXT, 'materials': STRINGS, 'sorting_advice': TEXT,
    'category_reason': TEXT,
    'waste_classification': WASTE_CLASSIFICATION_SCHEMA,
    'requires_local_rules': {'type': 'boolean'}, 'uncertainty': TEXT,
    'visible_features': STRINGS, 'modeling_notes': TEXT,
    'item_kind': {'type': 'string', 'enum': ['electronic_device', 'protective_accessory', 'packaging', 'other', 'unclear']},
    'identification_confidence': {'type': 'string', 'enum': ['high', 'medium', 'low']},
    'visual_evidence': STRINGS,
    'electronic_features': {'type': 'array', 'items': {'type': 'string', 'enum': list(ELECTRONIC_FEATURES)}},
    'alternative_identifications': STRINGS, 'needs_another_view': {'type': 'boolean'},
    'geometry_parts': {'type': 'array', 'items': object_schema({
        'name': TEXT, 'shape': TEXT, 'placement': TEXT, 'proportions': TEXT,
        'color': TEXT, 'material': TEXT,
    })},
})
CODE_SCHEMA = object_schema({'code': TEXT})
TIPS_SCHEMA = object_schema({'reduce': TEXT, 'reuse': TEXT})
