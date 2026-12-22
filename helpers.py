def youtube_id(url):
    url = url.strip()
    for marker in ["watch?v=", "youtu.be/", "/shorts/"]:
        if marker in url:
            after = url.split(marker)[1]
            code = after[:11]
            if len(code) == 11:
                return code
            return None
    return None


def validate_quiz(questions):
    good_questions = []
    problems = []

    for i, q in enumerate(questions, start=1):
        options = q.get("options", [])
        if len(options) != 4:
            problems.append(f"Q{i}: has {len(options)} options (expected 4)")
            continue

        idx = q.get("correct_index")
        if isinstance(idx, bool) or idx not in (0, 1, 2, 3):
            problems.append(f"Q{i}: correct_index {idx} is out of range")
            continue

        cleaned = {str(opt).strip().lower() for opt in options}
        if len(cleaned) < 4:
            problems.append(f"Q{i}: duplicate options")
            continue

        good_questions.append(q)

    return good_questions, problems



def grade_quiz(questions, answers):
    score = 0
    results = []

    for question, chosen in zip(questions, answers):

        correct = question["options"][
            question["correct_index"]
        ]

        chosen_text = (
            str(chosen).strip()
            if chosen is not None
            else None
        )

        correct_text = str(correct).strip()

        is_correct = (
            chosen_text is not None
            and chosen_text == correct_text
        )

        if is_correct:
            score += 1

        results.append({
            "chosen": chosen_text,
            "correct": correct_text,
            "is_correct": is_correct
        })

    return score, results



def friendly_error(error):
    text = str(error).lower()
    if any(word in text for word in ["429", "quota", "resource_exhausted"]):
        return "Too many requests. Wait a minute and try again."
    if any(word in text for word in ["private", "unlisted", "permission", "not found", "400"]):
        return "Couldn't read this video. Make sure it's a public YouTube video."
    return f"Something went wrong: {error}"


def summarize_log(log):
    total_calls = len(log)
    total_tokens = 0
    total_seconds = 0

    for entry in log:
        total_tokens += entry["input_tokens"] + entry["output_tokens"]
        total_seconds += entry["seconds"]

    total_seconds = round(total_seconds, 1)
    return total_calls, total_tokens, total_seconds
