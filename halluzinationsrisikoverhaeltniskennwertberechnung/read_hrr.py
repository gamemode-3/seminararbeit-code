from pathlib import Path
import re
import pandas as pd


def read_hrr_from_table(table_path: Path) -> pd.DataFrame:
    with open(table_path, "r") as f:
        lines = f.readlines()

    lines = iter(lines)
    while "toprule" not in next(lines):
        continue
    models = re.findall(r"\\multicolumn\{.*?\}\{.*?\}\{(.*?)\}", next(lines))
    pruning_methods = re.findall(r"\\multicolumn\{.*?\}\{.*?\}\{(.*?)\}", next(lines))
    pruning_patterns = [
        c.strip().replace("50\\%", "50%")
        for c in next(lines).split("\\\\")[0].split("&")
        if "2:4" in c or "50\\%" in c
    ]

    records = []

    current_dataset = None

    for line in lines:
        if line.strip() == "":
            continue
        if "\\end{tabular}" in line:
            break
        line = line.split(" \\\\ ")[0]
        cells = iter(line.split("&"))
        dataset = re.sub(
            r"\\multirow\{.*?\}\{.*?\}\{(.*?)\}", r"\1", next(cells).strip()
        )
        if dataset != "":
            current_dataset = dataset
        metric = re.sub(r"(.*?)\\.*?\{(.*?)\}", r"\1 \2", next(cells).strip())

        for i, c in enumerate(cells):
            value = re.findall(r"[0-9]+\.[0-9]+", c)[0]
            if value == None:
                break
            value = float(value)
            record = {
                "Dataset": current_dataset,
                "Model": models[i // 4],
                "Pruning Method": pruning_methods[i // 2],
                "Pruning Pattern": pruning_patterns[i],
                "Metric": metric,
                "Value": value,
            }
            records.append(record)

    df = pd.DataFrame.from_records(records)
    return df


if __name__ == "__main__":
    script_path = Path(__file__).parent
    # table-hrr-fmt.tex Formattiert mit latexindent, manuell angepasst
    file_path = script_path / "table-hrr-fmt.tex"
    df = read_hrr_from_table(file_path)

    res = {"all": {}, "rel": {}}

    avg_hrr = (
        df.where(df["Dataset"] == "Average")
        .dropna()
        .groupby(["Model"])["Value"]
        .mean()
        .reset_index()
    )
    print("Halluzinationsrisikoverhältnisdurchschnitte:")
    print(avg_hrr)
    res["all"]["avg"] = avg_hrr

    min_hrr = df.groupby(["Model"])["Value"].min().reset_index()
    print("\nHalluzinationsrisikoverhältnisminima:")
    print(min_hrr)
    res["all"]["min"] = min_hrr

    max_hrr = df.groupby(["Model"])["Value"].max().reset_index()
    print("\nHalluzinationsrisikoverhältnismaxima:")
    print(max_hrr)
    res["all"]["max"] = max_hrr

    rel_df = (
        df.where(
            (df["Pruning Method"] == "SparseGPT")
            & (df["Pruning Pattern"] == "2:4")
            & (
                (df["Dataset"] == "FactCC")
                | (df["Dataset"] == "Polytope")
                | (df["Dataset"] == "SummEval")
            )
        )
        .dropna()
        .groupby(["Model"])["Value"]
    )

    rel_avg_hrr = rel_df.mean().reset_index()
    print("\n Relevante Durchschnitte (Sparse + 2:4 + FactCC / Polytpe / SummEval)")
    print(rel_avg_hrr)
    res["rel"]["avg"] = rel_avg_hrr

    rel_min_hrr = rel_df.min().reset_index()
    print("\n Relevante Minima (Sparse + 2:4 + FactCC / Polytpe / SummEval)")
    print(rel_min_hrr)
    res["rel"]["min"] = rel_min_hrr

    rel_max_hrr = rel_df.max().reset_index()
    print("\n Relevante Maxima (Sparse + 2:4 + FactCC / Polytpe / SummEval)")
    print(rel_max_hrr)
    res["rel"]["max"] = rel_max_hrr

    table = """\\begin{table}[]
\\begin{tabular}{lllllll}
            & \\multicolumn{3}{l}{Alle Werte}   & \\multicolumn{3}{l}{Relevante Werte} \\\\
            & Durchschnitt & Minimum & Maximum & Durchschnitt  & Minimum  & Maximum  \\\\
"""

    for model in df["Model"].unique():
        table += f"{model:>11}"
        for r in ["all", "rel"]:
            for c in ["avg", "min", "max"]:
                v = res[r][c].loc[res[r][c]['Model'] == model, 'Value'].iloc[0]
                table += " & " + f"{v:<6.4}".replace(".", ",")
        table += " \\\\\n"

    table += """
\\end{tabular}
\\end{table}
"""

    print(table)