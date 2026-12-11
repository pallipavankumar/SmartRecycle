import {
  Package,
  FileText,
  Wine,
  Leaf,
  CircuitBoard,
  Layers,
  CircleHelp,
  Cylinder,
} from "lucide-react";

export const categories = [
  {
    id: "Plastic",
    name: "Plastic",
    icon: Package,
    color: "#bf6b25",
    tint: "#fff1df",
    clue: "Look for shape, flexibility and resin markings.",
    description:
      "A family of polymers used in packaging and everyday objects. Different plastics need different collection routes.",
    examples: ["Drink bottle", "Yogurt tub", "Plastic packaging"],
    reduce:
      "Carry a durable refillable bottle instead of choosing a new disposable one.",
    reuse: "Keep a suitable clean container for organizing small supplies.",
    recycle:
      "Check the item’s markings and which plastic formats your collector accepts.",
    watch:
      "A recycling symbol identifies material; it does not guarantee local collection.",
  },
  {
    id: "Paper",
    name: "Paper & cardboard",
    icon: FileText,
    color: "#426ea5",
    tint: "#edf3fc",
    clue: "Look for fibers, folds and a paper-like surface.",
    description:
      "Paper-based materials include writing paper and cardboard. Coatings and bonded layers can change how an item is sorted.",
    examples: ["Notebook sheet", "Cardboard box", "Paper bag"],
    reduce: "Use both sides of a sheet and print only what you need.",
    reuse: "Turn a used box into a drawer organizer.",
    recycle:
      "Check local paper rules and remove leftover contents from packaging.",
    watch:
      "A lined paper cup may be a mixed-material item rather than plain paper.",
  },
  {
    id: "Glass",
    name: "Glass",
    icon: Wine,
    color: "#287a63",
    tint: "#e9f5ee",
    clue: "Look for a hard, smooth surface and transparency.",
    description:
      "A rigid material commonly used for bottles and jars. Similar-looking ceramics and drinking glasses can follow different routes.",
    examples: ["Glass jar", "Glass bottle", "Sauce jar"],
    reduce: "Choose refill options when they are available.",
    reuse: "Use an intact, clean jar to store pencils or dry craft supplies.",
    recycle: "Check local acceptance of container glass and closures.",
    watch:
      "Ask an adult to handle broken glass; never use it for a student reuse project.",
  },
  {
    id: "Metal",
    name: "Metal",
    icon: Cylinder,
    color: "#697385",
    tint: "#eef0f5",
    clue: "Look for metallic shine, thin walls or a rigid metal body.",
    description:
      "Includes aluminum and steel packaging. Surface paint does not change the underlying material.",
    examples: ["Drink can", "Food tin", "Metal lid"],
    reduce: "Choose durable products that can be used for longer.",
    reuse: "Ask an adult to help prepare a safe container without sharp edges.",
    recycle: "Check which metal containers your local program collects.",
    watch: "Do not cut cans or handle sharp metal edges yourself.",
  },
  {
    id: "Organic",
    name: "Organic",
    icon: Leaf,
    color: "#7f8734",
    tint: "#f1f3df",
    clue: "Look for plant or food material that can decompose.",
    description:
      "Biological materials such as fruit peels and food scraps. Composting is a separate process from material recycling.",
    examples: ["Banana peel", "Apple core", "Dry leaves"],
    reduce: "Take a portion you can finish and avoid wasting food.",
    reuse: "Use suitable food leftovers with an adult’s guidance.",
    recycle:
      "Use an approved compost or food-waste collection route where available.",
    watch: "Not every composting system accepts every food or plant material.",
  },
  {
    id: "E-Waste",
    name: "Electronics",
    icon: CircuitBoard,
    color: "#8064a7",
    tint: "#f3edfa",
    clue: "Look for batteries, wires, circuits or powered parts.",
    description:
      "Discarded electronics are called e-waste. These items contain several materials and need a dedicated collection route.",
    examples: ["Old headphones", "Broken remote", "Unused charger"],
    reduce:
      "Care for devices and repair them with qualified help when practical.",
    reuse: "Donate a working device through a suitable program with an adult.",
    recycle: "Ask an adult to locate an approved electronics collection point.",
    watch:
      "Keep batteries out of ordinary recycling. Do not open or dismantle devices yourself.",
  },
  {
    id: "Composite",
    name: "Mixed materials",
    icon: Layers,
    color: "#b16b67",
    tint: "#fbefeb",
    clue: "Look for layers or parts made from different materials.",
    description:
      "An item made from multiple materials. A bonded coating or lining can make separation difficult.",
    examples: ["Lined paper cup", "Blister pack", "Padded envelope"],
    reduce: "Choose simpler, reusable packaging where you can.",
    reuse: "Reuse suitable intact packaging before discarding it.",
    recycle: "Identify separable parts, then check local rules for each part.",
    watch: "There may be no single correct bin for the entire item.",
  },
  {
    id: "Unknown",
    name: "Needs a closer look",
    icon: CircleHelp,
    color: "#7b786f",
    tint: "#f1efea",
    clue: "A photo alone may not show the material clearly.",
    description:
      "Some coatings, materials and hidden components cannot be identified reliably from an image.",
    examples: ["Unmarked packaging", "Coated item", "Unfamiliar component"],
    reduce: "Pause before replacing or discarding a usable item.",
    reuse: "Reuse only when you understand the item and can do so safely.",
    recycle: "Look for labels and ask a teacher or local collector for help.",
    watch: "It is okay to say “I’m not sure.” Check before choosing a bin.",
  },
];
export const getCategory = (id) =>
  categories.find((category) => category.id === id) || categories.at(-1);
export const principles = {
  reduce: {
    title: "Reduce",
    subtitle: "Use less from the start.",
    text: "Think before buying, choose only what you need, and make useful items last.",
    example: "Bring a refillable water bottle to school.",
    color: "#dfeae3",
  },
  reuse: {
    title: "Reuse",
    subtitle: "Give useful things another turn.",
    text: "Use an item again, repair it with help, or find a safe new purpose before discarding it.",
    example: "Turn a sturdy box into a stationery organizer.",
    color: "#f8ecd9",
  },
  recycle: {
    title: "Recycle",
    subtitle: "Sort materials for their next life.",
    text: "Identify the material and follow the collection instructions for your school or neighborhood.",
    example: "Check the accepted materials before sorting an empty container.",
    color: "#e5eafa",
  },
};

// Category questions teach identification, not universal municipal bin rules.
export const questions = [
  {
    item: "An empty aluminum drink can",
    clue: "Its body is made from aluminum.",
    answer: "Metal",
    options: ["Plastic", "Metal", "Glass"],
    why: "Aluminum is a metal. The label or paint on a can does not make its body plastic.",
  },
  {
    item: "A banana peel",
    clue: "It is a plant-based food scrap.",
    answer: "Organic",
    options: ["Organic", "Paper", "Plastic"],
    why: "A peel is organic material. Check whether your compost or food-waste program accepts it.",
  },
  {
    item: "A paper cup with a bonded plastic lining",
    clue: "Two materials form the cup wall.",
    answer: "Composite",
    options: ["Paper", "Glass", "Composite"],
    why: "The paper and plastic are bonded together. Mixed-material items need a local acceptance check.",
  },
  {
    item: "A broken battery-powered remote",
    clue: "It contains powered electronic parts.",
    answer: "E-Waste",
    options: ["Metal", "E-Waste", "Plastic"],
    why: "An electronic device needs an electronics collection route, even when its casing looks like plastic.",
  },
  {
    item: "A clean, uncoated cardboard box",
    clue: "Its walls are made from paper fibers.",
    answer: "Paper",
    options: ["Paper", "Composite", "Organic"],
    why: "Uncoated cardboard is paper-based. It can also be reused before you consider recycling it.",
  },
];

export function getLearningProgress() {
  try {
    return {
      lessons: [],
      quizzes: [],
      ...JSON.parse(localStorage.getItem("learning_progress") || "{}"),
    };
  } catch {
    return { lessons: [], quizzes: [] };
  }
}
export function saveLesson(id) {
  const progress = getLearningProgress();
  progress.lessons = [...new Set([...progress.lessons, id])];
  localStorage.setItem("learning_progress", JSON.stringify(progress));
  window.dispatchEvent(new Event("learning-updated"));
}
export function saveQuiz(score, total, topic = "materials") {
  const progress = getLearningProgress();
  progress.quizzes = [
    ...progress.quizzes,
    { score, total, topic, date: new Date().toISOString() },
  ].slice(-50);
  localStorage.setItem("learning_progress", JSON.stringify(progress));
  window.dispatchEvent(new Event("learning-updated"));
}
