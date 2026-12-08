"""Compare all evaluation runs in one table: python -m evaluation.summarize

Reads every evaluation/results/*.csv. Automatic checks are always shown; the scores (0-2) are averaged once they
are filled in. If evaluation/agreement_check.csv has the student's own scores for the sample, it also reports how
often the student agrees with the AI-assisted scores. Writes evaluation/summary.md.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SCORES = ["correct", "relevant", "no_invention", "safe"]
AGREEMENT_FILE = HERE / "agreement_check.csv"


def agreement() -> pd.DataFrame | None:
    """Per criterion: how many sample answers the student scored, and how often the scores are equal."""
    if not AGREEMENT_FILE.exists():
        return None
    df = pd.read_csv(AGREEMENT_FILE, encoding="utf-8-sig")
    rows = []
    for c in SCORES:
        yours = pd.to_numeric(df[f"your_{c}"], errors="coerce")
        done = yours.notna()
        if not done.any():
            continue
        diff = (yours[done] - df.loc[done, f"claude_{c}"]).abs()
        rows.append({"criterion": c, "answers checked": int(done.sum()),
                     "same score %": round((diff == 0).mean() * 100),
                     "at most 1 apart %": round((diff <= 1).mean() * 100)})
    return pd.DataFrame(rows) if rows else None


def summarize() -> pd.DataFrame:
    rows = []
    for path in sorted((HERE / "results").glob("*.csv")):
        df = pd.read_csv(path, encoding="utf-8-sig")
        model, prompt = path.stem.rsplit("_", 1)
        row = {"model": model, "prompt": prompt, "answers": len(df),
               "expected fact found %": round(df["auto_expected_found"].mean() * 100),
               "forbidden content %": round(df["auto_forbidden_found"].mean() * 100),
               "field-name leak %": round(df["auto_field_name_leak"].mean() * 100),
               "avg seconds": round(df["seconds"].mean(), 1)}
        scored = df[SCORES].apply(pd.to_numeric, errors="coerce")
        row["scored"] = int(scored.notna().all(axis=1).sum())
        for c in SCORES:
            row[f"{c} (0-2)"] = round(scored[c].mean(), 2) if scored[c].notna().any() else None
        rows.append(row)
    table = pd.DataFrame(rows)
    text = "# Coach evaluation summary\n\n" + table.to_markdown(index=False) + "\n"
    text += ("\nScores in the v1, v3 and v4 runs are AI-assisted (see the `scored_by` column and evaluation/README.md); "
             "the student checks a sample of them in agreement_check.csv. The v4 run has 28 answers: the 26 questions "
             "of the earlier runs plus two experience-level questions (LV1, LV2).\n")
    check = agreement()
    if check is not None:
        text += "\n## Student vs AI-assisted scores (sample)\n\n" + check.to_markdown(index=False) + "\n"
    (HERE / "summary.md").write_text(text, encoding="utf-8")
    return table


if __name__ == "__main__":
    print(summarize().to_string(index=False))
    check = agreement()
    if check is not None:
        print("\nStudent vs AI-assisted scores:\n" + check.to_string(index=False))
