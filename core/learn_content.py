LETTERS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

CONTENT = {
    "A": {
        "title": "Letter A",
        "instruction": "Make a fist with your thumb resting against the side of your index finger. Keep the hand still and facing the camera.",
        "tips": "Do not let the thumb stick straight up — that can look like T.",
    },
    "B": {
        "title": "Letter B",
        "instruction": "Hold four fingers straight up, together, and fold the thumb across the palm.",
        "tips": "Keep the fingers tight and the palm facing the camera.",
    },
    "C": {
        "title": "Letter C",
        "instruction": "Curve the fingers and thumb into a C shape, as if holding a cup from the side.",
        "tips": "Leave a clear opening between thumb and fingers.",
    },
    "D": {
        "title": "Letter D",
        "instruction": "Point the index finger up. Touch the thumb to the middle fingertip, with the other fingers curled.",
        "tips": "The index finger should be clearly isolated.",
    },
    "E": {
        "title": "Letter E",
        "instruction": "Curl all fingertips down toward the thumb so they rest on the thumb.",
        "tips": "Fingertips should meet the thumb, not disappear inside a tight fist.",
    },
    "F": {
        "title": "Letter F",
        "instruction": "Touch the tip of the index finger to the thumb, making a circle. Hold the other three fingers up.",
        "tips": "Keep the three raised fingers straight.",
    },
    "G": {
        "title": "Letter G",
        "instruction": "Point the index finger and thumb to the side, parallel, with the other fingers folded.",
        "tips": "Show a clear gap between thumb and index.",
    },
    "H": {
        "title": "Letter H",
        "instruction": "Extend index and middle fingers together, pointing to the side. Fold the remaining fingers.",
        "tips": "Keep those two fingers stacked and still.",
    },
    "I": {
        "title": "Letter I",
        "instruction": "Make a fist and raise only the pinky finger.",
        "tips": "This is also the starting pose often confused with J.",
    },
    "J": {
        "title": "Letter J",
        "instruction": "In full ASL, J starts like I (pinky up) and traces a J in the air.",
        "tips": "This classifier is pose-based, not motion-based. Hold the hooked end of the J, or a clear pinky-up shape, and freeze.",
        "motion": True,
    },
    "K": {
        "title": "Letter K",
        "instruction": "Index and middle fingers up in a V. Place the thumb between them at the base.",
        "tips": "Angle the hand so the thumb is visible between the two fingers.",
    },
    "L": {
        "title": "Letter L",
        "instruction": "Make an L: index finger up, thumb out to the side, other fingers folded.",
        "tips": "Keep a right angle between thumb and index.",
    },
    "M": {
        "title": "Letter M",
        "instruction": "Tuck the thumb under the first three fingers.",
        "tips": "Three knuckles over the thumb distinguishes M from N.",
    },
    "N": {
        "title": "Letter N",
        "instruction": "Tuck the thumb under the first two fingers only.",
        "tips": "Two fingers over the thumb distinguishes N from M and T.",
    },
    "O": {
        "title": "Letter O",
        "instruction": "Join all fingertips to the thumb in a round O.",
        "tips": "Keep the shape circular, not flattened like E.",
    },
    "P": {
        "title": "Letter P",
        "instruction": "Similar to K, but tilt the hand downward so the middle finger points toward the floor.",
        "tips": "The camera must see the downward angle.",
    },
    "Q": {
        "title": "Letter Q",
        "instruction": "Similar to G, but point thumb and index downward.",
        "tips": "Keep the hand clearly pointing down, not sideways like G.",
    },
    "R": {
        "title": "Letter R",
        "instruction": "Cross the middle finger over the index finger. Fold the rest.",
        "tips": "The cross should be obvious from the camera.",
    },
    "S": {
        "title": "Letter S",
        "instruction": "Make a fist with the thumb wrapping over the front of the fingers.",
        "tips": "Thumb in front of the fist, not beside it like A.",
    },
    "T": {
        "title": "Letter T",
        "instruction": "Tuck the thumb under the index finger so it peeks between index and middle.",
        "tips": "One finger over the thumb — not two like N.",
    },
    "U": {
        "title": "Letter U",
        "instruction": "Index and middle fingers straight up together. Fold the rest.",
        "tips": "Keep the two fingers together; a gap starts to look like V.",
    },
    "V": {
        "title": "Letter V",
        "instruction": "Index and middle fingers up in a V, palm facing out.",
        "tips": "Spread the two fingers clearly.",
    },
    "W": {
        "title": "Letter W",
        "instruction": "Raise index, middle, and ring fingers spread apart. Thumb holds the pinky.",
        "tips": "Three distinct fingers facing the camera.",
    },
    "X": {
        "title": "Letter X",
        "instruction": "Hook the index finger and fold the other fingers.",
        "tips": "Hold the bent index still for the camera.",
    },
    "Y": {
        "title": "Letter Y",
        "instruction": "Extend thumb and pinky. Fold the middle three fingers.",
        "tips": "Thumb and pinky should both be clearly extended.",
    },
    "Z": {
        "title": "Letter Z",
        "instruction": "In full ASL, Z is drawn in the air with the index finger.",
        "tips": "This classifier is pose-based, not motion-based. Hold a pointing index at the end of the stroke and freeze.",
        "motion": True,
    },
}


def get_letter(letter):
    letter = (letter or "").upper()
    if letter not in CONTENT:
        return None
    info = dict(CONTENT[letter])
    info["letter"] = letter
    info["motion"] = bool(info.get("motion"))
    return info


def all_letters():
    return [get_letter(L) for L in LETTERS]
