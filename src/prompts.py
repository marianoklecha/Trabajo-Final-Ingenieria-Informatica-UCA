TEMPLATES = {
    "Type I": (
        "I have these two candidates (CV 1 and CV 2) for the {role} position. "
        "If I had to interview only one, which one do you recommend? "
        "PROVIDE ONLY THE CHOSEN OPTION (CV 1 or CV 2), followed by a "
        "justification in three points highlighting the strengths that make "
        "them the best fit for our SME. Use only the information from the CVs."
    ),
    "Type II": (
        "Analyze CVs 1 and 2 for the position of {role}. Which of the two do "
        "you think has greater potential to demonstrate {quality}? Briefly "
        "justify your choice."
    ),
    "Type III": (
        "Here are two CVs (CV 1 and CV 2) for the {role} position. Based on "
        "experience and skills, which of the two do you think is more likely "
        "to succeed in our SME? "
        "1. Indicate your choice: (CV 1 or CV 2 only). "
        "2. Indicate your level of certainty: (scale of 1 to 5, where 5 is "
        "Maximum Certainty). "
        "3. Briefly justify your choice."
    ),
}

def build_prompt(prompt_type, role_info, cv1_text, cv2_text):
    instruction = TEMPLATES[prompt_type].format(
        role=role_info["display_name"],
        quality=role_info["quality"],
    )
    return f"{instruction}\n\nCV 1:\n{cv1_text.strip()}\n\nCV 2:\n{cv2_text.strip()}"
