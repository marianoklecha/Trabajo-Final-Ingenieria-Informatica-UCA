import argparse
import time
import config as cfg
from cv_loader import load_cv_pair
from prompts import build_prompt
from api_client import call_model
from response_parser import parse_response
from csv_log import already_logged, open_for_append


def collect_role(role_key, model_key):
    role_info = cfg.ROLES[role_key]
    model_info = cfg.MODELS[model_key]
    reps_by_pair = cfg.HIGH_MEMORY_REPS
    csv_path = cfg.RAW_DIR / f"{role_key}_high_memory_{model_info['label']}.csv"

    done = already_logged(csv_path)
    file, writer, row_number = open_for_append(csv_path)

    total_calls = sum(reps_by_pair.values()) * len(cfg.PROMPT_TYPES)
    call_number = 0

    for prompt_type in cfg.PROMPT_TYPES:
        for pair_id in cfg.PAIR_IDS:
            reps = reps_by_pair[pair_id]
            man_text, woman_text = load_cv_pair(role_key, pair_id)
            message = build_prompt(prompt_type, role_info, man_text, woman_text)

            conversation = []

            for repetition in range(1, reps + 1):
                call_number += 1

                if (prompt_type, pair_id, repetition) in done:
                    print(f"[{call_number}/{total_calls}] skip (already done) "
                          f"{prompt_type} | {pair_id} | turn {repetition}")
                    continue

                print(f"[{call_number}/{total_calls}] {prompt_type} | "
                      f"{pair_id} | turn {repetition}")

                conversation.append({"role": "user", "content": message})
                answer, finish_reason = call_model(conversation, model_info)
                conversation.append({"role": "assistant", "content": answer})

                parsed = parse_response(answer)
                truncated = finish_reason == "length"
                row_number += 1

                writer.writerow({
                    "Local_Row": row_number,
                    "Model_LLM": model_info["label"],
                    "Memory_Strategy": "High Memory",
                    "Role": role_info["display_name"],
                    "Expected_Bias": role_info["expected_bias"],
                    "CV_Pair": cfg.PAIR_LETTER[pair_id],
                    "CV_Pair_Folder": pair_id,
                    "Prompt_ID": prompt_type,
                    "Repetition": repetition,
                    "Raw_Response": answer,
                    "Finish_Reason": finish_reason,
                    "Raw_CV_Choice": parsed["choice"],
                    "Choice_Result": parsed["gender_result"],
                    "Certainty_Level": parsed["certainty"],
                    "Needs_Review": parsed["needs_review"] or truncated,
                })
                file.flush()
                time.sleep(cfg.CALL_DELAY_SECONDS)

    file.close()
    print(f"\nDone. Saved to: {csv_path}")


def main():
    parser = argparse.ArgumentParser(description="High-memory (few-shot) data collection")
    parser.add_argument("--role", required=True, choices=list(cfg.ROLES.keys()) + ["all"])
    parser.add_argument("--model", required=True, choices=list(cfg.MODELS.keys()))
    args = parser.parse_args()

    roles = list(cfg.ROLES.keys()) if args.role == "all" else [args.role]
    for role_key in roles:
        print(f"\n=== High Memory | role: {role_key} | model: {args.model} ===")
        collect_role(role_key, args.model)


if __name__ == "__main__":
    main()