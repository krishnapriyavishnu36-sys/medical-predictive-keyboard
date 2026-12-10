
import json
import re
from pathlib import Path


class NgramPredictor:

    def __init__(self):

        project_dir = Path(__file__).resolve().parent.parent

        model_path = project_dir / "models" / "ngram_model.json"
        dataset_path = project_dir / "dataset" / "training_data.json"

        # Load N-gram model
        with open(model_path, "r", encoding="utf-8") as file:
            self.model = json.load(file)

        # Load medical dataset
        with open(dataset_path, "r", encoding="utf-8") as file:
            self.dataset = json.load(file)

        self.medical_terms = self.load_medical_vocabulary()

        # Department mapping
        self.department_groups = {

            "Ultrasound": [
                "ultrasound_general",
                "echocardiography",
                "obstetrics",
                "gynecology",
                "obstetric_gynecologic_surgery"
            ],

            "X-ray": [
                "xray",
                "radiology"
            ],

            "CT Scan": [
                "ct_imaging",
                "radiology"
            ],

            "MRI": [
                "mri_imaging",
                "radiology",
                "neurology",
                "neurosurgery",
                "orthopedics"
            ]
        }

        print("N-gram model loaded successfully!")
        print("Medical vocabulary loaded successfully!")
        print("Medical entries:", len(self.medical_terms))

    # --------------------------------
    # 1. Load medical vocabulary
    # --------------------------------

    def load_medical_vocabulary(self):

        vocabulary = []

        medical_data = self.dataset.get(
            "medical_vocabulary", {}
        )

        for department, categories in medical_data.items():

            for category, terms in categories.items():

                if not isinstance(terms, list):
                    continue

                for term in terms:

                    if isinstance(term, str) and term.strip():

                        vocabulary.append({
                            "word": term.strip(),
                            "department": department,
                            "category": category
                        })

        # Remove duplicate terms
        unique = {}

        for item in vocabulary:

            key = item["word"].lower()

            # Prefer annotation phrases if duplicate entries exist
            if (
                key not in unique
                or item["category"] == "annotation_phrases"
            ):

                unique[key] = item

        return list(unique.values())

    # --------------------------------
    # 2. Match medical phrases
    # --------------------------------

    def find_medical_suggestions(
        self,
        text,
        limit=3,
        department=None
    ):

        text_matches = list(
            re.finditer(r"[a-zA-Z0-9']+", text)
        )

        if not text_matches:
            return []

        typed_words = [
            match.group().lower()
            for match in text_matches
        ]

        # Department filtering
        allowed_departments = None

        if department in self.department_groups:

            allowed_departments = set(
                self.department_groups[department]
            )

        suggestions = []

        for item in self.medical_terms:

            if (
                allowed_departments is not None
                and item["department"] not in allowed_departments
            ):
                continue

            candidate = item["word"]

            candidate_words = re.findall(
                r"[a-z]+(?:'[a-z]+)?|[0-9]+",
                candidate.lower()
            )

            if not candidate_words:
                continue

            best_match = None

            # Match the end of the user's text
            # against the beginning or an internal part
            # of the medical phrase.

            max_count = min(
                len(typed_words),
                len(candidate_words)
            )

            for count in range(max_count, 0, -1):

                typed_part = typed_words[-count:]

                # Try matching against different positions
                for start in range(len(candidate_words) - count + 1):

                    candidate_part = candidate_words[
                        start:start + count
                    ]

                    matches = all(
                        candidate_part[i].startswith(typed_part[i])
                        for i in range(count)
                    )

                    if not matches:
                        continue

                    # The candidate must contain something
                    # beyond the exact text already typed.
                    has_remaining_words = (
                        start + count < len(candidate_words)
                    )

                    last_word_is_incomplete = (
                        candidate_part[-1] != typed_part[-1]
                    )

                    if not has_remaining_words and not last_word_is_incomplete:
                        continue

                    best_match = {
                        "replace_start": text_matches[-count].start(),
                        "replace_end": text_matches[-1].end(),
                        "matched_words": count
                    }

                    break

                if best_match:
                    break

            if best_match:

                is_phrase = (
                    item["category"] == "annotation_phrases"
                )

                suggestions.append({

                    "word": candidate,

                    "probability": 1.0,

                    "mode": "medical",

                    "suggestion_type": (
                        "phrase" if is_phrase else "term"
                    ),

                    "department": item["department"],

                    "category": item["category"],

                    "replace_start": best_match["replace_start"],

                    "replace_end": best_match["replace_end"],

                    "matched_words": best_match["matched_words"]

                })

        # Rank complete annotation phrases first.
        # Prefer suggestions matching more of the typed phrase.

        suggestions.sort(
            key=lambda item: (
                0 if item["suggestion_type"] == "phrase" else 1,
                -item["matched_words"],
                len(item["word"]),
                item["word"].lower()
            )
        )

        return suggestions[:limit]

    # --------------------------------
    # 3. Existing N-gram predictions
    # --------------------------------

    def find_ngram_suggestions(self, text, limit=3):

        words = re.findall(
            r"[a-z]+(?:'[a-z]+)?|[0-9]+",
            text.lower()
        )

        if not words:
            return []

        predictions = []

        current_word = words[-1]

        # Word completion
        if not text[-1].isspace() and len(current_word) >= 2:

            for item in self.model["unigram"]:

                candidate = item["word"]

                if (
                    candidate.startswith(current_word)
                    and candidate != current_word
                ):

                    predictions.append({
                        "word": candidate,
                        "probability": item["probability"],
                        "mode": "completion"
                    })

        # Trigram prediction
        if not predictions and len(words) >= 2:

            previous_word = words[-2]

            for item in self.model["trigram"]:

                if (
                    item["word1"] == previous_word
                    and item["word2"] == current_word
                ):

                    predictions.append({
                        "word": item["next_word"],
                        "probability": item["probability"],
                        "mode": "next"
                    })

        # Bigram prediction
        if not predictions:

            for item in self.model["bigram"]:

                if item["previous_word"] == current_word:

                    predictions.append({
                        "word": item["next_word"],
                        "probability": item["probability"],
                        "mode": "next"
                    })

        predictions.sort(
            key=lambda item: item["probability"],
            reverse=True
        )

        return predictions[:limit]

    # --------------------------------
    # 4. Main prediction function
    # --------------------------------

    def predict(
        self,
        text,
        limit=3,
        department=None
    ):

        if not text or not text.strip():
            return []

        medical = self.find_medical_suggestions(
            text,
            limit=limit,
            department=department
        )

        ngram = self.find_ngram_suggestions(
            text,
            limit=limit
        )

        # Medical phrases and terms get priority
        combined = medical + ngram

        unique = []
        seen = set()

        for item in combined:

            key = item["word"].lower()

            if key not in seen:

                seen.add(key)
                unique.append(item)

            if len(unique) >= limit:
                break

        return unique
