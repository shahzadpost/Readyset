"""Reading skill map for Years 3, 5, 7 and 9. Skill ids: R<year>-<code>.

The same eleven skills run through every year (as in NAPLAN's reading framework);
texts get longer and questions get harder from year to year.
"""
STRANDS = ["Finding information", "Inferring and connecting", "Words and language", "Text purpose and structure"]

_SK = {
    "L-01": ("Find information that is stated in the text", "Finding information",
             "Find the key words from the question in the text, then read the sentences around them."),
    "L-02": ("Order of events and steps", "Finding information",
             "Look for time words such as first, then, after and finally, and check where each event appears."),
    "I-01": ("Infer how characters feel and why they act", "Inferring and connecting",
             "Think about what the character says and does. What would you feel in their place?"),
    "I-02": ("Infer causes, reasons and consequences", "Inferring and connecting",
             "Ask why it happened. Look for clues before and after that part of the text."),
    "I-03": ("Main idea and summary", "Inferring and connecting",
             "What is the whole text (or paragraph) mostly about? Pick the answer that covers all of it, not one detail."),
    "I-04": ("Connect ideas across a text or texts", "Inferring and connecting",
             "Look in more than one place in the text and put the pieces together."),
    "W-01": ("Meaning of words and phrases in context", "Words and language",
             "Read the whole sentence and try each answer in place of the word. Which one keeps the meaning?"),
    "W-02": ("Figurative and descriptive language", "Words and language",
             "The words may not mean exactly what they say. What picture or feeling is the writer creating?"),
    "T-01": ("Purpose, audience and type of text", "Text purpose and structure",
             "Ask: is the writer trying to tell a story, give information, explain how, or persuade?"),
    "T-02": ("Text features and structure", "Text purpose and structure",
             "Look at headings, paragraphs, lists, captions and how the text is laid out."),
    "T-03": ("Point of view, tone and persuasion", "Text purpose and structure",
             "What does the writer think? Look for opinion words and how the writer tries to convince you."),
}
SKILLS, HINTS = {}, {}
for y in "3579":
    for k, (name, strand, hint) in _SK.items():
        SKILLS[f"R{y}-{k}"] = {"name": name, "strand": strand}
        HINTS[f"R{y}-{k}"] = hint

# "Mistake if chosen" codes for wrong options
CODES = {
    "D": "chose a detail from the text that doesn't answer the question",
    "N": "chose an idea that isn't in the text",
    "O": "chose the opposite of what the text says",
    "G": "chose an answer that only covers part of the text",
    "L": "read the words too literally",
    "P": "misread the writer's purpose",
    "S": "mixed up the order of events",
}
