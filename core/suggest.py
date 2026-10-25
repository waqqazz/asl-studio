import re


# Common English words useful for basic ASL communication.
WORDS = [
    "A", "AM", "ARE", "AS", "AT", "BE", "CAN", "COME", "DO", "DOING",
    "FINE", "FOOD", "GOOD", "HAPPY", "HELLO", "HELP", "HERE", "HOME",
    "HOW", "HUNGRY", "I", "IS", "ME", "MY", "NAME", "NEED", "NO",
    "OKAY", "PLEASE", "READY", "THANK", "THANKS", "THE", "TIRED", "TO",
    "TODAY", "VERY", "WANT", "WATER", "WHAT", "WHERE", "WHO", "WHY",
    "YES", "YOU", "YOUR",
]


# Full phrases used by the local, rule-based sentence suggestion feature.
# A suggestion is shown when the recognized text is the beginning of a phrase.
SENTENCE_OPTIONS = [
    "HOW ARE YOU?",
    "HOW ARE YOU DOING?",
    "HOW CAN I HELP YOU?",
    "ARE YOU OKAY?",
    "ARE YOU HAPPY?",
    "ARE YOU READY?",
    "ARE YOU HUNGRY?",
    "ARE YOU TIRED?",
    "I AM FINE",
    "I AM HAPPY",
    "I AM OKAY",
    "I AM HUNGRY",
    "I AM TIRED",
    "I WANT FOOD",
    "I WANT WATER",
    "I WANT HELP",
    "I WANT TO GO HOME",
    "I NEED HELP",
    "I NEED WATER",
    "I NEED FOOD",
    "I NEED TO GO HOME",
    "CAN YOU HELP ME?",
    "CAN YOU HELP ME PLEASE?",
    "CAN YOU COME HERE?",
    "THANK YOU",
    "THANK YOU VERY MUCH",
    "THANK YOU FOR HELPING",
    "WHERE ARE YOU?",
    "WHERE IS THE BATHROOM?",
    "WHAT IS THIS?",
    "WHAT DO YOU WANT?",
    "WHAT IS YOUR NAME?",
    "PLEASE HELP ME",
    "PLEASE COME HERE",
    "PLEASE WAIT",
    "GOOD MORNING",
    "GOOD NIGHT",
    "GOOD TO SEE YOU",
]

# Keep the existing prefix groups for suggestions that are useful even when
# the input phrase itself is not the beginning of the completed sentence.
SENTENCES = {
    "HOW": [
        "HOW ARE YOU?",
        "HOW CAN I HELP YOU?",
        "HOW ARE YOU DOING?",
    ],
    "I WANT": [
        "I WANT FOOD",
        "I WANT WATER",
        "I WANT HELP",
        "I WANT TO GO HOME",
    ],
    "I NEED": [
        "I NEED HELP",
        "I NEED WATER",
        "I NEED FOOD",
        "I NEED TO GO HOME",
    ],
    "HELP": [
        "I NEED HELP",
        "CAN YOU HELP ME?",
        "PLEASE HELP ME",
    ],
    "THANK": [
        "THANK YOU",
        "THANK YOU VERY MUCH",
        "THANK YOU FOR HELPING",
    ],
    "WHERE": [
        "WHERE ARE YOU?",
        "WHERE IS THE BATHROOM?",
    ],
    "WHAT": [
        "WHAT IS THIS?",
        "WHAT DO YOU WANT?",
        "WHAT IS YOUR NAME?",
    ],
}


def _normalise_text(text):
    """Uppercase text, remove punctuation, and collapse repeated spaces."""
    if text is None:
        return ""
    cleaned = re.sub(r"[^A-Z\s]", " ", str(text).upper())
    return " ".join(cleaned.split())


def get_current_word(text):
    """Get the current incomplete word at the end of the recognized text."""
    if not text:
        return ""

    # A trailing space means the last word is complete, so do not offer
    # partial-word completions for it.
    raw_text = str(text).upper()
    if raw_text.endswith((" ", "\t", "\n")):
        return ""

    match = re.search(r"([A-Z]+)$", raw_text)
    return match.group(1) if match else ""


def word_suggestions(text, limit=5):
    """Return known words beginning with the current partial word."""
    current_word = get_current_word(text)
    if not current_word:
        return []

    suggestions = [
        word for word in WORDS
        if word.startswith(current_word) and word != current_word
    ]
    return suggestions[:limit]


def next_letter_suggestions(text, limit=5):
    """Return likely next letters for the current partial word."""
    current_word = get_current_word(text)
    if not current_word:
        return []

    letters = []
    for word in WORDS:
        if word.startswith(current_word) and len(word) > len(current_word):
            next_letter = word[len(current_word)]
            if next_letter not in letters:
                letters.append(next_letter)

    return letters[:limit]


def sentence_suggestions(text, limit=3):
    """Suggest phrase completions based on all recognized words so far.

    Trailing spaces are intentionally ignored, so text like "ARE YOU " still
    produces completions for "ARE YOU". Suggestions must continue the current
    text rather than merely matching its first word.
    """
    current = _normalise_text(text)
    if not current:
        return []

    candidates = []
    seen = set()

    # First, match phrases that literally continue what the user has written.
    for sentence in SENTENCE_OPTIONS:
        normalised_sentence = _normalise_text(sentence)
        if normalised_sentence.startswith(current) and normalised_sentence != current:
            if sentence not in seen:
                candidates.append(sentence)
                seen.add(sentence)

    # Preserve helpful legacy suggestions such as typing just "HELP".
    # These are used only if direct prefix matching found nothing.
    if not candidates:
        for prefix, sentences in SENTENCES.items():
            if current == prefix or current.startswith(prefix + " "):
                for sentence in sentences:
                    if _normalise_text(sentence) != current and sentence not in seen:
                        candidates.append(sentence)
                        seen.add(sentence)

    return candidates[:max(0, int(limit))]
