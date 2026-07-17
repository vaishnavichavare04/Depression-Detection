from django.apps import AppConfig

class WebappConfig(AppConfig):
    name = 'webapp'



























































































































































































































































































































































































































































































































































































































































import re
def constructor(text):
    # -----------------------------
    # Negation words
    # -----------------------------
    negations = {"not", "never", "no", "dont", "didnt", "isnt", "wasnt"}

    # First-person intensifiers
    first_person = {"i", "me", "my", "myself"}

    # -----------------------------
    # Depression Dictionary
    # -----------------------------
    depression_dict = {

        # MILD (1)
        "sad": 1, "upset": 1, "tired": 1, "lonely": 1, "alone": 1,
        "low": 1, "stress": 1, "stressed": 1, "worried": 1,
        "cry": 1, "crying": 1, "unhappy": 1, "down": 1,
        "empty": 1, "lost": 1, "angry": 1, "frustrated": 1,
        "isolated": 1, "insomnia": 1, "exhausted": 1,
        "overthinking": 1, "demotivated": 1, "fear": 1,
        "restless": 1, "irritated": 1, "confused": 1,
        "bored": 1, "moody": 1, "disturbed": 1,
        "uneasy": 1, "shaky": 1, "drained": 1,
        "weak": 1, "fragile": 1, "sensitive": 1,

        # MODERATE (2-3)
        "hopeless": 3, "worthless": 3, "useless": 3,
        "failure": 2, "guilty": 2, "burden": 3,
        "numb": 2, "broken": 2, "trapped": 3,
        "withdrawn": 2, "anxious": 2, "panic": 2,
        "overwhelmed": 2, "meaningless": 3,
        "pointless": 3, "regret": 2,
        "selfhate": 3, "helpless": 3,
        "miserable": 3, "dark": 2,
        "rejected": 2, "ignored": 2,
        "abandoned": 3, "invisible": 2,
        "pathetic": 3, "inferior": 2,
        "insecure": 2, "ashamed": 2,
        "disappointed": 2, "hurt": 2,
        "trauma": 2, "traumatized": 3,
        "hopelessness": 3, "worthlessness": 3,
        "uselessness": 3,
        "depressed": 3, "depression": 3,
        "unloved": 3, "unwanted": 3,
        "crybaby": 2, "isolating": 2,
        "avoid": 2, "avoiding": 2,

        # SEVERE (4-6)
        "suicide": 6, "suicidal": 6,
        "kill": 5, "die": 5, "dying": 5,
        "dead": 4, "harm": 4, "selfharm": 5,
        "cutting": 5, "overdose": 5,
        "hanging": 6, "jump": 5,
        "goodbye": 4, "end": 4,
        "destroy": 4, "disappear": 4,
        "bleeding": 5, "funeral": 4,
        "grave": 4, "coffin": 4,
        "goodbyes": 5, "hopelessly": 4,
        "worthlessly": 4, "suffocating": 4,
        "collapsed": 4, "destroyed": 4,
        "noone": 4, "nobody": 4,
        "nothingness": 4, "unbearable": 4,
        "goodnight": 4, "ending": 5,
        "suicidalthoughts": 6,
        "selfdestruction": 5,
        "deathwish": 6,
        "lifeless": 5,
        "erase": 4,
        "vanish": 4,
        "eliminate": 5
    }

    # -----------------------------
    # Clean Text
    # -----------------------------
    text = text.lower()
    text = re.sub(r'[^a-z\s]', '', text)
    words = text.split()

    score = 0
    matched_words = []

    # -----------------------------
    # Scoring Logic
    # -----------------------------
    for i, word in enumerate(words):

        if word in depression_dict:

            weight = depression_dict[word]

            # Negation handling
            if i > 0 and words[i - 1] in negations:
                weight = -weight

            # Frequency boosting
            occurrences = words.count(word)
            weight = weight * occurrences

            # First-person boost
            if any(fp in words for fp in first_person):
                weight = weight * 1.2

            score += weight
            matched_words.append(word)

    score = round(score)

    # -----------------------------
    # Stage Classification
    # -----------------------------
    if score <= 0:
        stage = "Stage 1: No Risk/Low Risk"
    elif 1 <= score <= 6:
        stage = "Stage 2: Mild to Moderate Risk"
    else:
        stage = "Stage 3: Severe / High Risk"

    return {
        # "Input_Text": text,
        # "Score": score,
        # "Matched_Words": list(set(matched_words)),
        "Stage": stage
    }

