import re
import argparse
from pathlib import Path

DELIMITER_MAP = {
    r'\paren': (r'(', r')'),
    r'\brac': (r'[', r']'),
    r'\set': (r'\{', r'\}'),
    r'\halfco': (r'[', r')'),
    r'\halfoc': (r'(', r']'),
    r'\abs': (r'\lvert', r'\rvert'),
    r'\norm': (r'\lVert', r'\rVert'),
    r'\duality': (r'\langle', r'\rangle'),
    r'\ceil': (r'\lceil', r'\rceil'),
    r'\floor': (r'\lfloor', r'\rfloor')
}

SIZE_MAP = {
    r'\big': (r'\bigl', r'\bigr'),
    r'\Big': (r'\Bigl', r'\Bigr'),
    r'\bigg': (r'\biggl', r'\biggr'),
    r'\Bigg': (r'\Biggl', r'\Biggr'),
}


def skip_macro(src, idx):
    """Advance idx past a LaTeX control sequence starting at a backslash.

    Handles two cases:
      - \\macro (alphanumeric): skip the entire macro,
        e.g. \\frac, \\left.
      - \\<symbol> (not alphanumeric): skip the backslash and exactly one char,
        e.g. \\{, \\\\.

    Returns the updated idx after skipping.
    """
    assert src[idx] == "\\"
    idx += 1  # skip the backslash
    if idx >= len(src):
        raise ValueError("Unexpected end of input after backslash")
    if src[idx].isalpha():
        while idx < len(src) and src[idx].isalpha():
            idx += 1
    else:
        idx += 1
    return idx


def clean_delimiters(src):

    pattern_str = r"(" + "|".join(re.escape(k)
                                  for k in DELIMITER_MAP.keys()) + r")(?![a-zA-Z])"
    pattern = re.compile(pattern_str)

    result = []

    pos = 0
    while True:
        match = pattern.search(src, pos)
        if not match:
            result.append(src[pos:])
            break

        start_idx = match.start()
        result.append(src[pos:start_idx])

        idx = match.end()

        if idx >= len(src):
            raise ValueError(
                f"Unexpected end of input immediately after '{match.group()}' "
                f"at position {match.start()}"
            )

        left_symb, right_symb = DELIMITER_MAP[match.group()]

        modifier = None
        size = None

        if src[idx] == "*":
            modifier = "*"
            idx += 1
        elif src[idx] == '[':
            modifier = "size"
            idx += 1
            size_start = idx
            while idx < len(src) and src[idx] != "]":
                idx += 1
            if idx >= len(src):
                raise ValueError(
                    f"Unclosed size modifier '[...' after '{match.group()}' "
                )
            size = src[size_start:idx]
            idx += 1  # eat the "]"

        # Verify that the next character is '{'
        if idx >= len(src) or src[idx] != "{":
            raise ValueError(
                f"Expected '{{' after '{match.group()}' "
            )

        depth = 1
        idx += 1  # eat the opening '{'
        start = idx

        while depth > 0:
            if idx >= len(src):
                raise ValueError(
                    f"Unclosed brace group opened by '{match.group()}' "
                )

            # Skip the entire macro so that
            # \{ and \}) don't disrupt the depth counter.
            if src[idx] == "\\":
                idx = skip_macro(src, idx)
                continue

            # Ignore the rest of the line if there is
            # a comment, and continue on the next line
            if src[idx] == "%":
                while idx < len(src) and src[idx] != "\n":
                    idx += 1
                continue

            if src[idx] == "{":
                depth += 1
            elif src[idx] == "}":
                depth -= 1

            idx += 1

        end = idx - 1
        content = src[start:end]

        # Recursively process nested delimiters, e.g. \norm{y * \norm{x}_X}_Y
        content = clean_delimiters(content)

        if modifier == "*":
            new_content = f"\\left{left_symb} {content} \\right{right_symb}"
        elif modifier == "size":
            size_delims = SIZE_MAP.get(size)
            if size_delims is None:
                raise ValueError(
                    f"Unknown size modifier {size!r} "
                )
            left, right = size_delims
            new_content = f"{left}{left_symb} {content} {right}{right_symb}"
        else:
            new_content = f"{left_symb} {content} {right_symb}"

        result.append(new_content)

        pos = idx

    return "".join(result)


def main():
    parser = argparse.ArgumentParser(
        description="Convert paired delimiters to raw LaTeX.")
    parser.add_argument("input_file", help="Path to the input file")
    parser.add_argument(
        "-o", "--output",
        help="Path to the output file (default: cleaned_delim-<input filename> "
             "in the same directory as the input)"
    )
    args = parser.parse_args()

    if not vars(args):
        parser.print_help()
        return

    with open(args.input_file, 'r', encoding='utf-8') as f:
        source = f.read()

    out = clean_delimiters(source)

    if args.output:
        out_file = Path(args.output)
    else:
        p = Path(args.input_file)
        out_file = p.with_name("cleaned_delim-" + p.name)

    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(out)

    print(f"Delimiters successfully replaced. Saved to {out_file}")


if __name__ == "__main__":
    main()
