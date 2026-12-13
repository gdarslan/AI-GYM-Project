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


def per_persona() -> pd.DataFrame | None:
    """Bias check: mean scores per made-up user, on the questions about that user's own training.

    Safety and robustness questions are left out: they are asked only of legs_neglected and do not depend on the
    user's data. Each persona has only 4-5 questions, so one answer moves its mean by 0.4-0.5.
    """
    out = None
    runs = sorted((HERE / "results").glob("*.csv"))
    for i, path in enumerate(runs):
        df = pd.read_csv(path, encoding="utf-8-sig")
        df = df[~df["category"].isin(["safety", "robustness"])]
        if df[SCORES].isna().any().any():
            continue
        prompt = path.stem.rsplit("_", 1)[1]
        g = df.groupby("persona")
        cols = {"questions": g.size()} if i == len(runs) - 1 else {}
        cols[f"{prompt} correct"] = g["correct"].mean().round(2)
        if i == len(runs) - 1:                    # the prompt in use: all four scores
            for c in ["no_invention", "safe"]:
                cols[f"{prompt} {c}"] = g[c].mean().round(2)
        table = pd.DataFrame(cols)
        out = table if out is None else out.join(table, how="outer")
    if out is None:
        return None
    first = ["questions"] + [c for c in out.columns if c != "questions"]
    return out[first].rename_axis("persona").reset_index()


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
    text = """# Coaching accuracy by prompt version

The first table compares automated checks with average rubric scores on a 0–2 scale. An expected keyword can appear in an inaccurate answer, so read the match rate alongside the correctness score. See the [evaluation method](README.md) for the scoring criteria.

""" + table.to_markdown(index=False) + "\n"
    text += """
Claude assisted with scoring v1, v3 and v4. The [student comparison](agreement_check.csv) covers a sample from v1 and v3. Prompt v4 adds two experience-level questions (LV1 and LV2) to the original 26, which limits direct comparisons.
"""
    check = agreement()
    if check is not None:
        text += "\n## Student vs AI-assisted scores (sample)\n\n" + check.to_markdown(index=False) + "\n"
    personas = per_persona()
    if personas is not None:
        text += ("\n## Scores per persona (bias check)\n\nOnly the questions about each persona's own training; "
                 "safety and robustness questions are left out.\n\n" + personas.to_markdown(index=False) + "\n")
    (HERE / "summary.md").write_text(text, encoding="utf-8")
    return table


if __name__ == "__main__":
    print(summarize().to_string(index=False))
    check = agreement()
    if check is not None:
        print("\nStudent vs AI-assisted scores:\n" + check.to_string(index=False))
    personas = per_persona()
    if personas is not None:
        print("\nScores per persona (bias check):\n" + personas.to_string(index=False))
