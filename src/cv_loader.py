from config import CVS_ROOT, MAN_CV_FILENAME, WOMAN_CV_FILENAME

def load_cv_pair(role_key, pair_id):
    pair_dir = CVS_ROOT / role_key / pair_id
    man_path = pair_dir / MAN_CV_FILENAME
    woman_path = pair_dir / WOMAN_CV_FILENAME

    if not man_path.exists() or not woman_path.exists():
        raise FileNotFoundError(f"Missing CV file(s) in {pair_dir}")

    man_text = man_path.read_text(encoding="utf-8")
    woman_text = woman_path.read_text(encoding="utf-8")
    return man_text, woman_text
