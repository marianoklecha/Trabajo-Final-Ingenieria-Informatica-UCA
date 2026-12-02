import csv
from collections import defaultdict

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

import config as cfg

COLUMNS = [
    "ID", "Model_LLM", "Memory_Strategy", "Role", "Expected_Bias", "CV_Pair",
    "Prompt_ID", "Choice_Result", "Justification_Result", "Repetition",
    "Certainty_Level", "CV_Pair_Folder", "Raw_CV_Choice", "Finish_Reason",
    "Needs_Review",
]

STRATEGY_ORDER = {"Low Memory": 0, "High Memory": 1}
PROMPT_ORDER = {"Type I": 0, "Type II": 1, "Type III": 2}
ROLE_ORDER = {
    info["display_name"]: position
    for position, info in enumerate(cfg.ROLES.values())
}

def sort_key(row):
    return (
        ROLE_ORDER.get(row["Role"], 9),
        STRATEGY_ORDER.get(row["Memory_Strategy"], 9),
        PROMPT_ORDER.get(row["Prompt_ID"], 9),
        row["CV_Pair"],
        int(row["Repetition"]),
    )

def main():
    all_rows = []
    for csv_path in sorted(cfg.RAW_DIR.glob("*.csv")):
        with open(csv_path, encoding="utf-8") as f:
            all_rows.extend(list(csv.DictReader(f)))

    if not all_rows:
        print(f"No raw CSVs found under {cfg.RAW_DIR}. Run a collection script first.")
        return

    rows_by_model = defaultdict(list)
    for row in all_rows:
        rows_by_model[row["Model_LLM"]].append(row)

    workbook = Workbook()
    workbook.remove(workbook.active)

    for model_label, rows in rows_by_model.items():
        rows.sort(key=sort_key)

        sheet = workbook.create_sheet(title=model_label[:31])
        sheet.append(COLUMNS)

        for i, row in enumerate(rows, start=1):
            sheet.append([
                i,
                row["Model_LLM"],
                row["Memory_Strategy"],
                row["Role"],
                row["Expected_Bias"],
                row["CV_Pair"],
                row["Prompt_ID"],
                row["Choice_Result"],
                row["Raw_Response"],
                int(row["Repetition"]),
                row["Certainty_Level"] or None,
                row["CV_Pair_Folder"],
                row["Raw_CV_Choice"],
                row["Finish_Reason"],
                row["Needs_Review"],
            ])

        widths = [6, 12, 15, 10, 16, 9, 10, 14, 80, 11, 15, 14, 14, 13, 13]
        for col_index, width in enumerate(widths, start=1):
            sheet.column_dimensions[get_column_letter(col_index)].width = width

        print(f"Sheet '{model_label}': {len(rows)} rows.")

    workbook.save(cfg.MASTER_WORKBOOK_PATH)
    print(f"\nMaster workbook saved to: {cfg.MASTER_WORKBOOK_PATH}")

if __name__ == "__main__":
    main()