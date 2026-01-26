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
    
    print(models)
    print(pruning_methods)
    print(pruning_patterns)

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
                print(f"WARNING: invalid value: {c}")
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
    avg = df \
        .where(df['Dataset'] == 'Average') \
        .dropna()
    avg = avg \
        .groupby(['Model'])['Value'] \
        .mean() \
        .reset_index()
    print(avg)