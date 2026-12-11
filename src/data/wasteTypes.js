export const biodegradabilityLabels = {
  biodegradable: "Biodegradable",
  non_biodegradable: "Non-biodegradable",
  mixed: "Mixed biodegradability",
  unknown: "Not confirmed",
};

export const compostabilityLabels = {
  compostable: "Compostable under suitable conditions",
  not_compostable: "Not for composting",
  check_conditions: "Check the label & compost facility",
  unknown: "Not confirmed from the photo",
};

export const recoveryLabels = {
  recyclable: "Potentially recyclable · check locally",
  composting: "Check an accepted compost route",
  special_collection: "Special collection",
  residual: "Residual waste · check local options",
  check_local_rules: "Check local collection options",
  unknown: "Ask before sorting",
};

export const handlingLabels = { e_waste: "E-waste", hazardous: "Hazardous · adult help" };

// Older saved discoveries stay available without inventing an assessment.
export function getWasteClassification(model) {
  const value = model.wasteClassification;
  return {
    assessed: !!value,
    biodegradability: Object.hasOwn(biodegradabilityLabels, value?.biodegradability) ? value.biodegradability : "unknown",
    compostability: Object.hasOwn(compostabilityLabels, value?.compostability) ? value.compostability : "unknown",
    recovery: Object.hasOwn(recoveryLabels, value?.recovery) ? value.recovery : "unknown",
    special_handling: [...new Set((Array.isArray(value?.special_handling) ? value.special_handling : [])
      .filter((key) => Object.hasOwn(handlingLabels, key)))],
    reason: value?.reason || "This older discovery has no waste-type assessment. Scan it again to learn more.",
    disposal_advice: value?.disposal_advice || "Check your school or local collector’s instructions before sorting.",
  };
}

export const wasteTypes = [
  {
    id: "biodegradable", name: "Biodegradable", symbol: "leaf", tone: "green",
    description: "Microorganisms can break it down under suitable conditions.",
    examples: "Fruit peels, leaves and food scraps.",
    remember: "Biodegradable does not automatically mean suitable for your home compost. Conditions and ingredients matter.",
  },
  {
    id: "non_biodegradable", name: "Non-biodegradable", symbol: "layers", tone: "blue",
    description: "Does not readily break down through biological processes.",
    examples: "Conventional plastic, glass and metal.",
    remember: "It may still be recyclable. An aluminium can is non-biodegradable, but suitable collection can recover its metal.",
  },
  {
    id: "compostable", name: "Compostable", symbol: "sprout", tone: "green",
    description: "Can break down into compost under specific composting conditions.",
    examples: "Vegetable scraps and dry leaves in a suitable system.",
    remember: "Industrial composting and home composting are different. Check packaging labels and whether the receiving facility accepts the item.",
  },
  {
    id: "recyclable", name: "Recyclable", symbol: "recycle", tone: "blue",
    description: "Can be processed into new materials through a suitable recycling system.",
    examples: "Clean cardboard, aluminium cans and accepted bottles.",
    remember: "Material, coatings, contamination and local acceptance all matter. A recycling symbol does not promise collection.",
  },
  {
    id: "residual", name: "Residual / non-recyclable", symbol: "bin", tone: "sand",
    description: "Has no accepted recycling or composting route in the available local system.",
    examples: "Some multilayer wrappers or contaminated packaging, depending on local options.",
    remember: "Check local alternatives first. Never treat batteries, chemicals or electronics as ordinary residual waste.",
  },
  {
    id: "hazardous", name: "Hazardous", symbol: "alert", tone: "sand",
    description: "May contain substances needing special handling or collection.",
    examples: "Some batteries, paint and pesticide products.",
    remember: "Keep it separate. Ask an adult or qualified collection service; do not open containers or mix their contents.",
  },
  {
    id: "e_waste", name: "Electronic waste", symbol: "circuit", tone: "purple",
    description: "Electrical or electronic devices that have reached the end of their use.",
    examples: "CMF Buds, phones, chargers and circuit boards.",
    remember: "The casing does not decide the collection route. Keep devices intact and check authorised e-waste collection.",
  },
];

export const wasteTypeQuestions = [
  {
    question: "A banana peel can be broken down by microorganisms. Which label describes this?",
    options: ["Biodegradable", "Non-biodegradable", "E-waste"], answer: "Biodegradable",
    why: "Plant matter can biodegrade under suitable conditions. Check what your compost system accepts before adding it.",
  },
  {
    question: "An aluminium drink can is non-biodegradable. Does that mean it cannot be recycled?",
    options: ["Yes, it must be residual waste", "No, it may be recyclable locally", "It belongs in compost"],
    answer: "No, it may be recyclable locally",
    why: "Biodegradability and recyclability describe different properties. Metal can be recovered where an appropriate collection route exists.",
  },
  {
    question: "A plastic package says biodegradable. Is it automatically suitable for home compost?",
    options: ["Yes, any compost works", "No, check the label and conditions", "Only its colour matters"],
    answer: "No, check the label and conditions",
    why: "Biodegradable and compostable are different claims. Some products need industrial conditions, and a photo cannot verify certification.",
  },
  {
    question: "A worn-out CMF Buds charging case has a plastic shell. Which collection route should you check?",
    options: ["Ordinary plastic recycling", "Home composting", "An authorised e-waste service"],
    answer: "An authorised e-waste service",
    why: "It is an electronic device even though its outside is plastic. Keep it intact; do not remove the battery.",
  },
  {
    question: "A pesticide container still holds product. What should a student do?",
    options: ["Empty it into a drain", "Ask an adult about hazardous-waste collection", "Mix it with food scraps"],
    answer: "Ask an adult about hazardous-waste collection",
    why: "Contents can need specialist handling. Do not open, empty or mix them; ask for qualified collection advice.",
  },
];
