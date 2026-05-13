# LaTeX_tools
Collection of programs to automate annoying things in LaTeX

# `clean_paired_delims.py`

Expands shorthand paired-delimiter macros in a LaTeX source file into their raw LaTeX equivalents. Handles arbitrary nesting, sizing modes, and correctly ignores content inside `%` line comments.

---

## Usage

```
python clean_paired_delims.py <input_file> [-o <output_file>]
```

| Argument | Required | Description |
|---|---|---|
| `input_file` | Yes | Path to the LaTeX source file to process |
| `-o`, `--output` | No | Path for the output file. Defaults to `cleaned_delim-<input filename>` in the same directory as the input |

---

## Supported Delimiter Macros

Each macro wraps a brace-delimited argument: `\macro{content}`.

| Macro | Left symbol | Right symbol |
|---|---|---|
| `\paren` | `(` | `)` |
| `\brac` | `[` | `]` |
| `\set` | `\{` | `\}` |
| `\halfco` | `[` | `)` |
| `\halfoc` | `(` | `]` |
| `\abs` | `\lvert` | `\rvert` |
| `\norm` | `\lVert` | `\rVert` |
| `\duality` | `\langle` | `\rangle` |
| `\ceil` | `\lceil` | `\rceil` |
| `\floor` | `\lfloor` | `\rfloor` |

Macros are only matched when **not** immediately followed by a letter, so names like `\normal` or `\absco` are left untouched.

---

## Behaviour Details

- **Nesting** — macro arguments are processed recursively, so delimiters nested inside other delimiters are each expanded correctly.
- **Brace matching** — the argument boundary is found by counting `{` and `}` characters, correctly skipping LaTeX control sequences (e.g. `\{`, `\frac`, `\\`) so they do not affect the depth count.
- **Comment passthrough** — content after a `%` on any line is treated as a LaTeX comment and passed through verbatim; macros inside comments are not expanded.
- **Substring safety** — macros are only matched when they appear as a complete token (not as a prefix of a longer control word).

---

## Example

**Input**

```latex
This is a file to test the \LaTeX-tools.
Here is an equation with nested paired delimiters:
\begin{align*}
    \norm{ e^{\abs{x-y}} {{\ceil[\big]{f}
                    + \floor[\Bigg]{z}}
            + \norm*{h}}}.
\end{align*}
Here are things that have paired delimiters as substrings:
\begin{align*}
    \norm{\normal + \abs{\absco % }}
        }+ \ceil*{\ceiling}}.
\end{align*}
```

**Output**

```latex
This is a file to test the \LaTeX-tools.
Here is an equation with nested paired delimiters:
\begin{align*}
    \lVert  e^{\lvert x-y \rvert} {{\bigl\lceil f \bigr\rceil
                    + \Biggl\lfloor z \Biggr\rfloor}
            + \left\lVert h \right\rVert} \rVert.
\end{align*}
Here are things that have paired delimiters as substrings:
\begin{align*}
    \lVert \normal + \lvert \absco % }}
         \rvert+ \left\lceil \ceiling \right\rceil \rVert.
\end{align*}
```

---

## Error Handling

The function raises a `ValueError` in the following situations:

| Condition | Error message |
|---|---|
| Input ends immediately after a macro name | `Unexpected end of input after '\macro'` |
| Size modifier bracket is never closed | `Unclosed size modifier '[...' after '\macro'` |
| No `{` follows the macro (and its modifier) | `Expected '{' after '\macro'` |
| Brace group is never closed | `Unterminated brace group opened by '\macro'` |
| Unrecognised size modifier | `Unknown size modifier '<size>'` |
