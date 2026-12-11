"""Student learning labels, separate from material categories and local bin rules."""
from typing import Literal

from pydantic import BaseModel, Field


class WasteClassification(BaseModel):
    biodegradability: Literal['biodegradable', 'non_biodegradable', 'mixed', 'unknown'] = 'unknown'
    compostability: Literal['compostable', 'not_compostable', 'check_conditions', 'unknown'] = 'unknown'
    recovery: Literal['recyclable', 'composting', 'special_collection', 'residual', 'check_local_rules', 'unknown'] = 'unknown'
    special_handling: list[Literal['e_waste', 'hazardous']] = Field(default_factory=list, max_length=2)
    reason: str = Field(default='', max_length=500)
    disposal_advice: str = Field(default='', max_length=500)


def check_waste_classification(analysis):
    """Reconcile AI labels with the final, evidence-checked item identification."""
    value = analysis.waste_classification.model_copy(deep=True)
    if analysis.category == 'Unknown' or analysis.identification_confidence == 'low':
        return WasteClassification(
            reason='The photo cannot confirm the item or its waste type. Try a clearer view.',
            disposal_advice='Keep the item separate and ask a teacher before sorting it.')
    value.special_handling = list(dict.fromkeys(value.special_handling))
    if analysis.category == 'E-Waste':
        value.biodegradability = 'non_biodegradable'
        value.compostability = 'not_compostable'
        if 'e_waste' not in value.special_handling:
            value.special_handling.append('e_waste')
        value.reason = 'Electronic parts do not readily biodegrade. The outer casing does not change the e-waste route.'
        value.disposal_advice = 'Keep the device intact. Ask an adult about an authorised e-waste collection point; do not remove batteries.'
    else:
        # A product name, packaging picture or a separate cover is not a device.
        value.special_handling = [item for item in value.special_handling if item != 'e_waste']
    if analysis.category in ('Glass', 'Metal'):
        if value.biodegradability not in ('non_biodegradable', 'unknown'):
            value.reason = 'Glass and metal do not readily biodegrade; check the item’s condition and local recovery options.'
        value.biodegradability = 'non_biodegradable'
        value.compostability = 'not_compostable'
    if analysis.category == 'Composite':
        # A photo cannot establish biodegradation of every bonded layer.
        if value.biodegradability == 'biodegradable':
            value.biodegradability = 'unknown'
            value.reason = 'The photo cannot confirm how every bonded layer breaks down. Check the full material composition.'
    if analysis.category == 'Plastic' and value.biodegradability == 'biodegradable':
        value.biodegradability = 'unknown'
        value.reason = 'A photo cannot verify plastic biodegradability. Check the product label and the conditions required.'
    if analysis.category != 'Organic' and value.compostability == 'compostable':
        # Manufactured coatings/additives and compostability certifications
        # cannot be verified by appearance. Show a label/facility check instead.
        value.compostability = 'check_conditions'
        value.reason = 'Packaging appearance cannot verify compostability. Check its material label and the required facility conditions.'
        value.disposal_advice = 'Verify the label requirements and whether your local collection or compost facility accepts this product.'
    if value.compostability == 'compostable' and value.biodegradability != 'biodegradable':
        value.compostability = 'unknown'
    if value.special_handling:
        value.recovery = 'special_collection'
        value.compostability = 'not_compostable'
        if 'hazardous' in value.special_handling:
            value.reason = 'This item may need hazardous-waste handling. It should not go into ordinary recycling or compost.'
            value.disposal_advice = 'Keep it separate. Do not open, mix or empty its contents. Ask an adult or a local hazardous-waste service for collection advice.'
    elif value.recovery == 'special_collection':
        # Other specialist routes may exist; retain the suggestion and qualifier.
        value.disposal_advice = value.disposal_advice or 'Ask your local collector which specialist service accepts this item.'
    if value.recovery == 'composting' and value.compostability != 'compostable':
        value.recovery = 'check_local_rules'
    if not value.reason.strip():
        value.reason = 'Waste type depends on the whole item, including coatings, bonded layers and contamination.'
    if not value.disposal_advice.strip():
        value.disposal_advice = 'Check your school or local collector’s accepted materials before choosing a bin.'
    return value
