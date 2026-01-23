import math
import re

def lerp(a, b, t):
    return a + (b - a) * t

def format(table_latex):
    def max_of_row(row):
        numbers = [float(num) for num in re.findall(r'([0-9]+\.[0-9]+)', row)]
        if not numbers:
            return None
        return max(numbers)

    def color_and_highlight(match, row_max):
        max_v = 50
        offset = 4
        raw_value = float(match.group(1))
        value = raw_value 
        log_value = math.log(value - offset) / math.log(max_v)
        normalized_value = min(max(log_value, 0), 1)
        #4c96c9
        r = 0x4c / 255
        g = 0x96 / 255
        b = 0xc9 / 255

        r = lerp(1.0, r, normalized_value)
        g = lerp(1.0, g, normalized_value)
        b = lerp(1.0, b, normalized_value)

        inner_latex = f"{raw_value:.2f}"
        if raw_value == row_max:
            inner_latex = f"\\underline{{{inner_latex}}}"

        return f"& \\cellcolor[rgb]{{{r},{g},{b}}}{{{inner_latex}}} "

    new_latex = ""
    for line in table_latex.splitlines():
        row_max = max_of_row(line) or 0

        line = re.sub(r'& ([0-9]+\.[0-9]+)', lambda m: color_and_highlight(m, row_max), line)
        
        new_latex += line + "\n"

    return new_latex

with open('table.tex') as f:
    table_latex = f.read()  
    formatted_latex = format(table_latex)
    with open('table_formatted.tex', 'w') as out_f:
        out_f.write(formatted_latex)