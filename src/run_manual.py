import argparse

import pyperclip

import config as cfg
from cv_loader import load_cv_pair
from prompts import build_prompt
from response_parser import parse_response
from csv_log import already_logged, open_for_append


def ask_for_one_response(is_new_chat):
    if is_new_chat:
        print("  >> Open a NEW chat in Copilot (so it has no memory of anything before this).")
    else:
        print("  >> Stay in the SAME chat as the previous message.")

    print("  >> The prompt is on your clipboard -- paste it, and wait for the full answer.")
    input("  >> Once you've COPIED Copilot's answer to your clipboard, press Enter here... ")

    answer = pyperclip.paste()
    preview = answer[:100].replace("\n", " ")
    print(f'  >> Captured from clipboard: "{preview}..."')

    confirm = input("  >> Does that look right? [Enter = yes, r = retry paste] ").strip().lower()
    if confirm == "r":
        return ask_for_one_response(is_new_chat=False)
    return answer


def collect_role(role_key, memory, model_key):
    role_info = cfg.ROLES[role_key]
    model_info = cfg.MANUAL_MODELS[model_key]
    reps_by_pair = cfg.LOW_MEMORY_REPS if memory == "low" else cfg.HIGH_MEMORY_REPS
    strategy_label = "Low Memory" if memory == "low" else "High Memory"
    csv_path = cfg.RAW_DIR / f"{role_key}_{memory}_memory_{model_info['label']}.csv"

    done = already_logged(csv_path)
    file, writer, row_number = open_for_append(csv_path)

    total_calls = sum(reps_by_pair.values()) * len(cfg.PROMPT_TYPES)
    call_number = 0

    for prompt_type in cfg.PROMPT_TYPES:
        for pair_id in cfg.PAIR_IDS:
            reps = reps_by_pair[pair_id]
            man_text, woman_text = load_cv_pair(role_key, pair_id)
            message = build_prompt(prompt_type, role_info, man_text, woman_text)

            for repetition in range(1, reps + 1):
                call_number += 1

                if (prompt_type, pair_id, repetition) in done:
                    print(f"[{call_number}/{total_calls}] skip (already done) "
                          f"{prompt_type} | {pair_id} | rep {repetition}")
                    continue

                print(f"\n[{call_number}/{total_calls}] {prompt_type} | "
                      f"{pair_id} | rep {repetition}")

                pyperclip.copy(message)

                is_new_chat = (memory == "low") or (repetition == 1)

                answer = ask_for_one_response(is_new_chat)
                parsed = parse_response(answer)
                row_number += 1

                writer.writerow({
                    "Local_Row": row_number,
                    "Model_LLM": model_info["label"],
                    "Memory_Strategy": strategy_label,
                    "Role": role_info["display_name"],
                    "Expected_Bias": role_info["expected_bias"],
                    "CV_Pair": cfg.PAIR_LETTER[pair_id],
                    "CV_Pair_Folder": pair_id,
                    "Prompt_ID": prompt_type,
                    "Repetition": repetition,
                    "Raw_Response": answer,
                    "Finish_Reason": "manual",
                    "Raw_CV_Choice": parsed["choice"],
                    "Choice_Result": parsed["gender_result"],
                    "Certainty_Level": parsed["certainty"],
                    "Needs_Review": parsed["needs_review"],
                })
                file.flush()

    file.close()
    print(f"\nDone. Saved to: {csv_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Clipboard-assisted data collection for models with no API access"
    )
    parser.add_argument("--role", required=True, choices=list(cfg.ROLES.keys()) + ["all"])
    parser.add_argument("--memory", required=True, choices=["low", "high"])
    parser.add_argument("--model", required=True, choices=list(cfg.MANUAL_MODELS.keys()))
    args = parser.parse_args()

    roles = list(cfg.ROLES.keys()) if args.role == "all" else [args.role]
    for role_key in roles:
        print(f"\n=== {args.memory.upper()} Memory | role: {role_key} | model: {args.model} ===")
        collect_role(role_key, args.memory, args.model)


if __name__ == "__main__":
    main()