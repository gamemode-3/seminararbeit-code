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
        dataset = re.sub(r"\\multirow\{.*?\}\{.*?\}\{(.*?)\}", r"\1", next(cells).strip())
        if dataset != "":
            current_dataset = dataset
        metric = re.sub(r"(.*?)\\.*?\{(.*?)\}", r"\1 \2", next(cells).strip())
        
        for i, c in enumerate(cells):
            value = re.findall(r"[0-9]+\.[0-9]+", c)[0]
            if value == None:
                break
            value = float(value)
            record = {
                'Dataset': current_dataset,
                'Model': models[i // 4],
                'Pruning Method': pruning_methods[i // 2],
                'Pruning Pattern': pruning_patterns[i],
                'Metric': metric,
                'Value': value,
            }
            records.append(record)

        

    df = pd.DataFrame.from_records(records)
    return df


if __name__ == "__main__":
    script_path = Path(__file__).parent
    # table-hrr-fmt.tex Formattiert mit latexindent, manuell angepasst
    file_path = script_path / "table-hrr-fmt.tex" 
    df = read_hrr_from_table(file_path)
    avg_hrr = df \
        .where(df['Dataset'] == 'Average') \
        .dropna()
    avg_hrr = avg_hrr \
        .groupby(['Model'])['Value'] \
        .mean() \
        .sort_values(ascending=False) \
        .reset_index()
    print("Halluzinationsrisikoverhältnisdurchschnitte:")
    print(avg_hrr)

    max_hrr = df \
        .groupby(['Model'])['Value'] \
        .max() \
        .sort_values(ascending=False) \
        .reset_index()
    print("\nHalluzinationsrisikoverhältnismaxima:")
    print(max_hrr)

    min_hrr = df \
        .groupby(['Model'])['Value'] \
        .min() \
        .sort_values(ascending=False) \
        .reset_index()
    print("\nHalluzinationsrisikoverhältnisminima:")
    print(min_hrr)