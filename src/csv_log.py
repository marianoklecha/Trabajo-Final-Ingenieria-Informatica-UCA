import csv

FIELDNAMES = [
    "Local_Row", "Model_LLM", "Memory_Strategy", "Role", "Expected_Bias",
    "CV_Pair", "CV_Pair_Folder", "Prompt_ID", "Repetition", "Raw_Response",
    "Finish_Reason", "Raw_CV_Choice", "Choice_Result", "Certainty_Level",
    "Needs_Review",
]

def already_logged(csv_path):
    if not csv_path.exists():
        return set()

    with open(csv_path, encoding="utf-8") as f:
        return {
            (row["Prompt_ID"], row["CV_Pair_Folder"], int(row["Repetition"]))
            for row in csv.DictReader(f)
        }

def open_for_append(csv_path):
    is_new_file = not csv_path.exists()

    file = open(csv_path, "a", newline="", encoding="utf-8")
    writer = csv.DictWriter(file, fieldnames=FIELDNAMES)

    if is_new_file:
        writer.writeheader()
        file.flush()
        next_row_number = 0
    else:
        with open(csv_path, encoding="utf-8") as f:
            next_row_number = sum(1 for _ in f) - 1

    return file, writer, next_row_number