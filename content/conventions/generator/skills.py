"""Language Conventions skill map for Years 3, 5, 7 and 9.

Skill ids: C<year>-<S|G|P>-<nn>. Strands follow NAPLAN's three parts of the test.
Each skill has a hint (shown in practice after a first wrong answer) and a default
"mistake if chosen" label for wrong options.
"""
STRANDS = ["Spelling", "Grammar", "Punctuation"]

_RAW = {
    "3": {
        "S-01": ("Short vowels and consonant blends", "Say the word slowly and write a letter for every sound.", "missed or added a letter in a short-vowel word"),
        "S-02": ("Long vowel patterns (ai, ee, oa, igh, magic e)", "Listen for the long vowel sound and think which pattern spells it, such as ai, ee, oa, igh or a magic e.", "used the wrong long vowel pattern"),
        "S-03": ("Consonant digraphs (sh, ch, th, ck, tch, dge, wh)", "Some sounds need two or three letters, like sh, ch, th, ck, tch or dge.", "spelt a two-letter sound wrongly"),
        "S-04": ("Adding endings (-s, -es, -ed, -ing, -er, -y)", "Check the base word first, then add the ending. You may need to double a letter, drop an e or change y to i.", "added an ending without changing the base word"),
        "S-05": ("Compound and longer words", "Break the word into syllables or smaller words and spell each part.", "missed a syllable or part of the word"),
        "S-06": ("Tricky words and homophones", "This word does not sound the way it is spelt. Picture the word and remember its tricky part.", "spelt a tricky word the way it sounds"),
        "G-01": ("Word types: nouns, verbs, adjectives, adverbs", "Ask: does it name something (noun), show an action (verb), describe a noun (adjective) or tell how (adverb)?", "mixed up the word types"),
        "G-02": ("Verb tense: past, present and future", "Look for time words like yesterday, now or tomorrow. Some verbs change in unusual ways in the past.", "used the wrong verb tense"),
        "G-03": ("Subject and verb agreement", "Find who is doing the action. Is it one or more than one?", "the verb doesn't match the subject"),
        "G-04": ("Pronouns", "Read the sentence with just the pronoun on its own to hear if it sounds right.", "chose the wrong pronoun"),
        "G-05": ("Joining words (conjunctions)", "Think about how the two ideas connect: adding (and), contrast (but), reason (because) or result (so).", "chose a joining word with the wrong meaning"),
        "G-06": ("Prepositions (place and time words)", "Picture where or when it happens: in, on, at, under, between.", "chose the wrong place or time word"),
        "G-07": ("Comparing words (-er, -est, more, most)", "Two things: use -er or more. Three or more: use -est or most. Some words change completely.", "used the wrong comparing form"),
        "P-01": ("Capital letters", "Capitals start a sentence and are used for names of people, places, days, months and the word I.", "missed or added a capital letter"),
        "P-02": ("Full stops, question marks and exclamation marks", "Telling sentences end with a full stop, asking sentences with a question mark, strong feelings with an exclamation mark.", "used the wrong end mark"),
        "P-03": ("Commas in lists", "Put a comma between items in a list. Use and before the last item.", "put list commas in the wrong place"),
        "P-04": ("Speech marks", "Only the exact words someone says go inside the speech marks.", "put speech marks around the wrong words"),
        "P-05": ("Apostrophes for short forms", "An apostrophe takes the place of the missing letters, as in don't for do not.", "put the apostrophe in the wrong place or left it out"),
    },
    "5": {
        "S-01": ("Vowel patterns and less common spellings", "This sound has more than one spelling (like au, aw, ou, ow, ie, ei). Think of a word you know with the same pattern.", "used the wrong vowel pattern"),
        "S-02": ("Suffixes and spelling changes", "Find the base word, then add the suffix. Remember: drop the e, double the last letter, or change y to i.", "added a suffix without changing the base word"),
        "S-03": ("Prefixes (un-, re-, dis-, mis-, pre-)", "A prefix is added to the front of a word without changing the word's spelling.", "changed the base word when adding a prefix"),
        "S-04": ("Silent letters and unusual patterns", "Some letters are written but not said, like the k in knee or the b in climb.", "left out a silent letter"),
        "S-05": ("Plurals (-s, -es, -ies, -ves)", "Words ending in s, x, ch or sh add -es. Consonant + y changes to -ies. Many f words change to -ves.", "used the wrong plural ending"),
        "S-06": ("Homophones and commonly confused words", "Homophones sound the same but have different spellings and meanings. Check which meaning fits.", "used a sound-alike word"),
        "S-07": ("Longer words (-tion, -ture, -le, -ous)", "Break the word into syllables. Endings like -tion, -ture and -le are common.", "spelt a word ending wrongly"),
        "G-01": ("Verb tense and keeping tense consistent", "Keep the same tense through the sentence unless the time changes.", "used the wrong tense"),
        "G-02": ("Subject and verb agreement", "Find the main subject, even if other words come between it and the verb.", "the verb doesn't match the subject"),
        "G-03": ("Pronouns and what they refer to", "A pronoun must clearly match the noun it stands for.", "chose the wrong pronoun"),
        "G-04": ("Conjunctions and complex sentences", "Words like although, unless, while and since show how ideas connect.", "chose a conjunction with the wrong meaning"),
        "G-05": ("Adverbs and adverbials", "Adverbs and adverbial phrases tell how, when, where or why.", "mixed up an adjective and an adverb"),
        "G-06": ("Noun groups and adjectives", "In a noun group, describing words come before the noun in a natural order.", "built the noun group wrongly"),
        "G-07": ("Modal verbs (may, might, should, must)", "Modal verbs show how certain or necessary something is.", "chose a modal with the wrong strength"),
        "G-08": ("Prepositions and prepositional phrases", "Prepositions link words to show place, time or direction.", "chose the wrong preposition"),
        "P-01": ("Capital letters for names and titles", "Proper nouns (names, places, days, months, titles of books and events) need capitals.", "missed or added a capital letter"),
        "P-02": ("Apostrophes for short forms and ownership", "For ownership, add 's to one owner, or just ' after the s for more than one owner ending in s.", "put the apostrophe in the wrong place"),
        "P-03": ("Punctuating direct speech", "Speech marks go around spoken words. The comma, question mark or exclamation mark goes inside.", "punctuated speech wrongly"),
        "P-04": ("Commas (lists, after opening words and clauses)", "Use commas in lists and after an opening phrase or clause.", "put a comma in the wrong place"),
        "P-05": ("Sentence boundaries", "Each complete idea needs its own sentence, or a joining word.", "joined or split sentences wrongly"),
    },
    "7": {
        "S-01": ("Suffixes -tion, -sion, -cian, -ous, -ious", "Think about the base word: -cian is for people's jobs, -sion often follows d or s, -tion is the most common.", "used the wrong suffix spelling"),
        "S-02": ("-able/-ible, -ance/-ence, -ant/-ent", "If you can take off -able and still have a whole word, it is usually -able.", "chose the wrong ending (able/ible, ance/ence)"),
        "S-03": ("Doubling and consonant rules", "Double the last consonant when the stress is on the last syllable (begin, beginning).", "doubled or didn't double a consonant"),
        "S-04": ("Greek and Latin word parts", "Find the word part you know (bio, graph, port, aqua) and spell it the same way.", "spelt a word part (root) wrongly"),
        "S-05": ("Silent letters and unstressed vowels", "Say the word in a 'spelling voice' to hear hidden letters and vowels.", "left out a silent letter or unstressed vowel"),
        "S-06": ("Homophones and commonly confused words", "Check the meaning. Sound-alike words have different spellings.", "used a sound-alike word"),
        "S-07": ("Prefixes and how they join", "Keep all the letters of the prefix and the base word (mis + spell = misspell).", "dropped a letter where a prefix joins"),
        "G-01": ("Clauses and complex sentences", "A main clause can stand alone. A dependent clause needs the main clause.", "made an incomplete or tangled sentence"),
        "G-02": ("Relative clauses (who, which, whose, that)", "Use who for people, which for things, whose for ownership.", "chose the wrong relative pronoun"),
        "G-03": ("Verb groups and tense consistency", "Check the time frame of the whole sentence and keep the verbs consistent.", "used an inconsistent tense"),
        "G-04": ("Active and passive voice", "In the passive voice the thing acted on comes first: The window was broken by the ball.", "mixed up active and passive voice"),
        "G-05": ("Modality", "Modal words range from low (might) to high (must) certainty.", "chose the wrong level of modality"),
        "G-06": ("Connectives and cohesion", "However shows contrast, therefore shows result, furthermore adds an idea.", "chose a connective with the wrong meaning"),
        "G-07": ("Agreement (subject-verb and pronoun)", "Find the true subject. Words like everyone and each are singular.", "the verb or pronoun doesn't agree"),
        "G-08": ("Word classes in context", "The same word can be a noun, verb or adjective. Check its job in this sentence.", "mixed up the word class"),
        "P-01": ("Apostrophes (plural ownership, its and it's)", "It's means it is. For plural owners ending in s, put the apostrophe after the s.", "misused an apostrophe"),
        "P-02": ("Commas with clauses and extra information", "Use commas to mark off an opening clause or extra information in the middle of a sentence.", "put a comma in the wrong place"),
        "P-03": ("Colons and semicolons", "A colon introduces a list or explanation. A semicolon joins two closely linked sentences.", "misused a colon or semicolon"),
        "P-04": ("Direct and reported speech", "Direct speech uses speech marks for exact words. Reported speech has no speech marks.", "punctuated speech wrongly"),
        "P-05": ("Dashes, brackets and capitals", "Dashes and brackets set off extra information. Capitals are for proper nouns.", "misused a dash, bracket or capital"),
    },
    "9": {
        "S-01": ("Complex suffixes (-ence, -ance, -ible, -ary, -ery)", "Link the word to a related form you know (confide/confidence, apply/applicable).", "chose the wrong suffix"),
        "S-02": ("Words from Greek (ph, ch, y, rh, ps)", "Greek words often use ph for f, ch for k and y for i.", "spelt a Greek-origin pattern wrongly"),
        "S-03": ("Double consonants in tricky words", "Many tricky words have one double letter or two. Learn the 'double' parts (accommodate: cc and mm).", "missed or added a double letter"),
        "S-04": ("Assimilated prefixes (il-, im-, ir-, ac-, ap-)", "Prefixes often change to match the next letter (in + legal = illegal), making a double letter.", "dropped a letter where a prefix joins"),
        "S-05": ("Unstressed vowels and silent letters", "Think of a related word where the vowel is stressed (define/definite).", "used the wrong unstressed vowel"),
        "S-06": ("Commonly confused words", "Check the meaning and the word class: affect (verb), effect (noun).", "used a confusable word"),
        "S-07": ("Words borrowed from other languages", "Borrowed words keep spellings from their first language (silhouette, bizarre).", "spelt a borrowed word the way it sounds"),
        "G-01": ("Complex and compound-complex sentences", "Check that every clause is complete and correctly joined.", "made an incomplete or run-on sentence"),
        "G-02": ("Agreement with tricky subjects", "Each, neither and every one are singular. Collective nouns usually take a singular verb.", "the verb doesn't agree with the subject"),
        "G-03": ("Pronoun case (who/whom, I/me)", "Use who/I for the doer, whom/me for the receiver. Test by swapping in he or him.", "used the wrong pronoun case"),
        "G-04": ("Verb mood and tense (conditionals, perfect)", "Hypothetical ideas use were and would; completed past actions before another use had.", "used the wrong verb form"),
        "G-05": ("Parallel structure and modifiers", "Items in a list should share the same form, and describing phrases should sit next to what they describe.", "broke the parallel structure or misplaced a modifier"),
        "G-06": ("Nominalisation and formal language", "Formal writing often turns actions into nouns (decide becomes decision).", "chose the wrong word form for formal writing"),
        "G-07": ("Cohesive devices and connectives", "Choose the connective that shows the right relationship: contrast, cause, addition or sequence.", "chose a connective with the wrong meaning"),
        "G-08": ("Voice and modality", "Passive voice hides or delays the doer; modality shows certainty or obligation.", "chose the wrong voice or modality"),
        "P-01": ("Semicolons and colons", "A semicolon links two complete, related sentences. A colon introduces what follows.", "misused a colon or semicolon"),
        "P-02": ("Commas with essential and non-essential information", "Use commas around information that could be removed without changing the meaning.", "put commas in the wrong place"),
        "P-03": ("Apostrophes", "Check whether the word shows ownership, a contraction, or just a plural (no apostrophe).", "misused an apostrophe"),
        "P-04": ("Quotation and speech punctuation", "Punctuation that belongs to the quoted words goes inside the quotation marks.", "punctuated a quotation wrongly"),
        "P-05": ("Hyphens, dashes and brackets", "Hyphenate compound adjectives before a noun (a well-known author).", "misused a hyphen, dash or bracket"),
    },
}

STRAND_OF = {"S": "Spelling", "G": "Grammar", "P": "Punctuation"}
SKILLS, HINTS, LABELS = {}, {}, {}
for y, sks in _RAW.items():
    for k, (name, hint, label) in sks.items():
        sid = f"C{y}-{k}"
        SKILLS[sid] = {"name": name, "strand": STRAND_OF[k[0]]}
        HINTS[sid] = hint
        LABELS[sid] = label
