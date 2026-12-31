"""Write the charts and tables of field note 002 from the results in its source archive.

Run `python tools/mojo_blood_rust_figures.py`; `--check` only reports stale fragments.
"""

import json
import math
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "docs/assets/mojo-blood-rust-simd/mojo-blood-rust-bench.tar.gz"
OUT = ROOT / "includes/mojo-blood-rust"
LANGUAGES = ["rust", "mojo", "blood"]
KERNELS = {
    "collatz": "Collatz steps, all numbers below 300,000",
    "raw": "sum of 100 MB of bytes",
    "matrix_int": "500 × 500 matrix product, 32-bit integers",
    "matrix_f64": "800 × 800 matrix product, 64-bit floats",
    "mandel_int": "500 × 250 Mandelbrot, integers",
    "mandel_f64": "500 × 250 Mandelbrot, 64-bit floats",
    "nbody": "orbits of 5 bodies, 1.5 million steps",
}


def load(name):
    with tarfile.open(ARCHIVE) as archive:
        return json.load(archive.extractfile(f"mojo-blood-rust-bench/{name}.json"))["tests"]


def is_clear(*runs):
    """The 95% interval excludes 1 on the same side in every run."""
    return all(r["ci95"][0] > 1 for r in runs) or all(r["ci95"][1] < 1 for r in runs)


def interval(ratio):
    return "{:.2f} to {:.2f}".format(*ratio["ci95"])


def cell(first, second):
    tick = " :material-check:{ title='clear in both runs' }" if is_clear(first, second) else ""
    return f"{second['ratio']:.2f} ({interval(second)}){tick}"


def table(head, rows, words=1):
    align = ["---"] * words + ["---:"] * (len(head) - words)
    return "\n".join("| " + " | ".join(row) + " |" for row in [head, align, *rows]) + "\n"


def milliseconds(cells):
    return f"{cells['kernel_median_ms']:.2f} ± {cells['kernel_mad_raw_ms']:.2f}"


def chart(first, second, series, low, high, ticks, scale, left, right, caption, described):
    def x(value):
        return f"{(scale(value) - scale(low)) / (scale(high) - scale(low)) * 100:.2f}%"

    def mark(name, filled, style=""):
        return f'<i class="bench-mark bench-{name}{" is-clear" if filled else ""}"{style}></i>'

    def row(kind, name, plot, values):
        return f'<div class="bench-row{kind}">{name}{plot}<div class="bench-values">{values}</div></div>'

    legend = "".join(f"<span>{mark(n, True)}{n.title()}</span>" for n, _ in series)
    lines = [
        '<figure class="bench">',
        f"<figcaption>{caption}</figcaption>",
        row(" bench-head", "<div></div>", f'<div class="bench-ends"><span>← {left}</span><span>{right} →</span></div>', legend),
    ]
    grid = "".join(f'<i class="bench-grid{" is-one" if t == 1 else ""}" style="left:{x(t)}"></i>' for t in ticks)
    for kernel, description in KERNELS.items():
        marks, values, spoken = "", "", []
        for i, (name, key) in enumerate(series):
            ratio = second[kernel]["ratios"][key]
            clear = is_clear(first[kernel]["ratios"][key], ratio)
            assert low < ratio["ci95"][0] and ratio["ci95"][1] < high
            top = f"top:calc(50% + {(i - (len(series) - 1) / 2) * 15:g}px)"
            text = f"{name.title()} {ratio['ratio']:.2f}, 95% interval {interval(ratio)}, {'clear' if clear else 'not clear'}"
            low_end, high_end = (x(v) for v in ratio["ci95"])
            marks += f'<i class="bench-interval bench-{name}" style="{top};left:{low_end};right:calc(100% - {high_end})" title="{text}"></i>'
            marks += mark(name, clear, f' style="{top};left:{x(ratio["ratio"])}" title="{text}"')
            values += f"<b>✓ {ratio['ratio']:.2f}</b>" if clear else f"<span>{ratio['ratio']:.2f}</span>"
            spoken.append(text)
        small = f"<small>{description}</small>" if described else ""
        lines += [
            f'<div role="img" aria-label="{kernel}: {"; ".join(spoken)}">',
            row("", f'<div class="bench-name"><b>{kernel}</b>{small}</div>',
                f'<div class="bench-plot" style="min-height:{len(series) * 15 + 12}px">{grid}{marks}</div>', values),
            "</div>",
        ]
    labels = "".join(f'<span style="left:{x(t)}">{t:g}</span>' for t in ticks)
    lines += [row(" bench-head", "<div></div>", f'<div class="bench-axis">{labels}</div>', "<span></span>" * len(series)), "</figure>"]
    return "\n".join(lines) + "\n"


def fragments():
    one, two = load("results-simd-1"), load("results-simd-2")
    before, after = load("results-ports-1"), load("results-ports-2")
    versus = [("mojo", "mojo_simd/rust_simd"), ("blood", "blood_simd/rust_simd")]
    gains = [(n, f"{n}_simd/{n}_base") for n in LANGUAGES]
    pairs = [*versus, ("mojo", "mojo_simd/blood_simd")]
    yield "relative.html", chart(
        one, two, versus, 0.85, 1.2, [0.9, 1, 1.1], lambda v: v, "faster than Rust", "slower",
        "Explicit SIMD, time relative to Rust. Rust is the line at 1. "
        "The axis runs from 0.85 to 1.2, not from 0.", True)
    yield "gain.html", chart(
        one, two, gains, 0.095, 1.4, [0.125, 0.25, 0.5, 1], math.log, "SIMD helps", "loses",
        "Time with explicit SIMD divided by time with naive loops, same language. "
        "Log scale: each gridline to the left halves the time.", False)
    yield "clear.md", table(
        ["Kernel", "Comparison", "Run 1", "Run 2"],
        [[f"`{k}`", " / ".join(p.removesuffix("_simd").title() for p in key.split("/")),
          *(f"{run[k]['ratios'][key]['ratio']:.2f} ({interval(run[k]['ratios'][key])})" for run in (one, two))]
         for k in KERNELS for _, key in pairs if is_clear(one[k]["ratios"][key], two[k]["ratios"][key])], words=2)
    yield "all.md", table(
        ["Kernel", "Language", "Naive loops, ms", "Explicit SIMD, ms", "SIMD / naive", "SIMD, relative to Rust"],
        [[f"`{k}`", n.title(), milliseconds(two[k]["cells"][f"{n}_base"]), milliseconds(two[k]["cells"][f"{n}_simd"]),
          cell(one[k]["ratios"][f"{n}_simd/{n}_base"], two[k]["ratios"][f"{n}_simd/{n}_base"]),
          "1.00" if n == "rust" else cell(one[k]["ratios"][f"{n}_simd/rust_simd"], two[k]["ratios"][f"{n}_simd/rust_simd"])]
         for k in KERNELS for n in LANGUAGES], words=2)
    yield "ports.md", table(
        ["Kernel", "Mojo, ms", "Rust, ms", "Blood, ms", "Mojo / Rust", "Mojo / Blood"],
        [[f"`{k}`", *(milliseconds(after[k]["cells"][b]) for b in ("mojo", "rust", "blood_wrap")),
          *(cell(before[k]["ratios"][r], after[k]["ratios"][r]) for r in ("mojo/rust", "mojo/blood_wrap"))]
         for k in after])


def main():
    stale = []
    for name, text in fragments():
        path = OUT / name
        if "--check" not in sys.argv:
            path.write_text(text)
        elif not path.exists() or path.read_text() != text:
            stale.append(name)
    if stale:
        sys.exit("stale, run tools/mojo_blood_rust_figures.py: " + ", ".join(stale))


if __name__ == "__main__":
    main()
