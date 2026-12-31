---
authors:
 - jsg
date: 2026-12-31
description: How far naive loops get you in Mojo, Blood and Rust, and what explicit SIMD changes.
---

<div class="post-header" markdown>

<p class="post-meta">Field note 002 / Performance / 31 December 2026</p>

# Mojo, Blood and Rust: naive loops vs explicit SIMD

<p class="post-deck">With naive loops, Mojo can take up to 8 times as long as Rust. Write the SIMD
yourself, and typed, Python-like code performs on par with both Blood and Rust.</p>

</div>

I have seen the craze about the new Blood programming language and found
[an article by David Krcek comparing it to Rust][article]. It's worth a read. The
[test programs][testlabor] are public, so anyone can join in on the fun, and the conclusion is a
sober one: "For production software, Rust remains the obvious choice."[^ratios]

I have always liked Python for how easy it is to implement almost anything, knowing its shortcomings
compared to the likes of Rust in terms of speed. Hence my interest in [Polars](https://pola.rs/) and
other modules that help on these pain points. On multiple occasions I have also tried Mojo to compile
Python-like code, and the speed improvements are usually quite impressive, but I never got to
benchmarking. Until today.

So I took the benchmark from the article and added Mojo to it, to answer two questions: how far do
naive loops get you, and what changes when you write the SIMD yourself?

## Firstly, naive loops

By naive I mean the loop you would write without thinking about the processor, leaving the rest to
the compiler. The benchmark has 15 small tests, or kernels, and the Mojo versions are ported as
literally as possible. All programs must print the same answers before anything is timed.

Here is the middle of the integer matrix product. If you know Python, the Mojo version should look
familiar:

=== "Mojo"

    ``` { .mojo title="mojo/main.mojo" linenums="194" hl_lines="5 6" }
    var j = 0
    while j < columns:
        var sum: UInt32 = 0
        var k = 0
        while k < inner:
            sum = sum + a[i * inner + k] * b[k * columns + j]
            k += 1
        c.append(sum)
        j += 1
    ```

=== "Rust"

    ``` { .rust title="rust/main.rs" linenums="227" hl_lines="5 6" }
    let mut j = 0;
    while j < columns {
        let mut sum: u32 = 0;
        let mut k = 0;
        while k < inner {
            sum = sum.wrapping_add(a[i * inner + k].wrapping_mul(b[k * columns + j]));
            k += 1;
        }
        c.push(sum);
        j += 1;
    }
    ```

=== "Blood"

    ``` { .rust title="blood/programme.blood" linenums="194" hl_lines="5 6" }
    let j: u64 = 0
    while j < columns {
        let sum: u32 = 0
        let k: u64 = 0
        while k < inner {
            sum = sum.wrapping_add(a[i * inner + k].wrapping_mul(b[k * columns + j]))
            k += 1
        }
        c.push(sum)
        j += 1
    }
    ```

The three are practically the same, but the timings are not. Mojo was clearly slower than Rust on 7 of
the 15 kernels and clearly faster on 2. The worst were summing bytes at 4.58 times Rust's time and the
floating-point matrix at 3.54 times. Against Blood (with overflow checks off on both sides) Mojo was
clearly slower on 6 and clearly faster on none.

??? note "All 15 kernels, naive loops"

    Time divided by time, so above 1 Mojo is slower. The 95% interval is in parentheses, and
    :material-check: marks a difference that is clear in both runs. The values are from run 2.

    <div class="sortable" markdown>

    --8<-- "mojo-blood-rust/ports.md"

    </div>

So if you want to stay with naive loops, do not pick Mojo for the speed.

## Now to explicit SIMD

SIMD means that one processor instruction works on several numbers at once. A good compiler can do this
to a naive loop for you, which is called vectorizing, but you have to hope that it does. With explicit
SIMD you write it yourself. Luckily, all three languages have something for it:

<div class="grid cards" markdown>

- __Mojo 1.3.0__

    `SIMD` is a normal type in the language. The build needs `--fp-mode contract=off`, or two
    results differ in the last digits.

- __Rust 1.101.0__

    `std::simd` is experimental. `RUSTC_BOOTSTRAP=1` enables it on the stable compiler.

- __Blood 0.0.25__

    `std.simd` is already there, early pre-alpha or not. There is no public module for vectors of
    64-bit integers.

</div>

Seven of the kernels got an explicit version. This is the same matrix product again, cut where it says
`...`, and the tabs follow the language you picked above:

=== "Mojo"

    ``` { .mojo title="mojo/simd.mojo, shortened" hl_lines="2 3 4" }
    # ... add_scaled[8]
    var old = into.unsafe_load[width=width](j)  # (1)!
    var right = source.unsafe_load[width=width](j)
    into.unsafe_store(j, old + SIMD[dtype, width](left) * right)

    # ... matrix_int
    var unrolled = 0 if BASE else columns - columns % 32  # (2)!
    # ...
    while k < inner:  # (3)!
        # ...
        while j < unrolled:
            add_scaled[8](into, source, left, j)
            add_scaled[8](into, source, left, j + 8)
            # ... the same for j + 16 and j + 24
            j += 32
        # ... remaining elements, one at a time
    ```

    1. `width` is 8: eight 32-bit integers in one 256-bit register. `SIMD[...](left)` copies one number
       to all eight, and each loop step handles four such vectors.
    2. `BASE` is set when building and leaves the naive version.
    3. `k` is now outside `j`, so the rows are read in order. More on that below.

=== "Rust"

    ``` { .rust title="rust/simd.rs, shortened" hl_lines="2 3 4" }
    // ... add_scaled
    let old = into.add(j).cast::<u32x8>().read_unaligned(); // (1)!
    let right = from.add(j).cast::<u32x8>().read_unaligned();
    into.add(j).cast::<u32x8>().write_unaligned(old + u32x8::splat(left) * right);

    // ... multiply
    let unrolled = if cfg!(base) { 0 } else { columns - columns % 32 }; // (2)!
    // ...
    while k < inner { // (3)!
        // ...
        while j < unrolled {
            add_scaled(into, from, left, j);
            add_scaled(into, from, left, j + 8);
            // ... the same for j + 16 and j + 24
            j += 32;
        }
        // ... remaining elements, one at a time
    }
    ```

    1. Eight 32-bit integers in one 256-bit register. `splat` copies one number to all eight, and each
       loop step handles four such vectors.
    2. `base` is set when building and leaves the naive version.
    3. `k` is now outside `j`, so the rows are read in order. More on that below.

=== "Blood"

    ``` { .rust title="blood_simd/simd.blood, shortened" hl_lines="2 3 4" }
    // ... add_scaled_u32
    let old = std.simd.u32x8.load_slice(into, j) // (1)!
    let right = std.simd.u32x8.load_slice(from, j)
    std.simd.u32x8.store_slice(old + std.simd.u32x8.splat(left) * right, mut into, j)

    // ... matrix_int_simd
    while k < inner { // (2)!
        // ...
        while !BASE && columns - j >= 32 { // (3)!
            add_scaled_u32(mut into, from, left, j)
            add_scaled_u32(mut into, from, left, j + 8)
            // ... the same for j + 16 and j + 24
            j += 32
        }
        // ... remaining elements, one at a time
    }
    ```

    1. Eight 32-bit integers in one 256-bit register. `splat` copies one number to all eight, and each
       loop step handles four such vectors.
    2. `k` is now outside `j`, so the rows are read in order. More on that below.
    3. `BASE` is a constant that the build script flips. It leaves the naive version.

### Keeping it fair

The first SIMD version of this kernel was about 12 times faster than the naive one, in all three
languages. That would have been a nice title, but it was not a fair comparison.

!!! warning "Where the 12x came from"

    A matrix is stored row by row. The naive version looped over `i`, `j`, `k` and jumped down a column
    of `b`, while the SIMD version looped over `i`, `k`, `j` and walked along the rows. That order is
    easier on the cache, and it also lets the compiler vectorize: the naive Rust loop went from 118 to
    49 ms by the order alone, and to 16 ms when the compiler vectorized it.

    With the same order on both sides, SIMD gave about 1.3x in Rust, nothing in Blood and 7.7x in Mojo.
    These are quick timings, only used to find the problem. The real ones are below.

The floating-point matrix had a similar problem, as the gain in Rust and Blood came from how memory was
allocated and aligned. The fix was boring: the naive version is now the same source as the explicit
one, with only the vector code switched off.[^nbody] Same loops, same memory, same input.[^collatz]

``` mermaid
flowchart TD
  A["One source per language, 7 kernels"] -->|vector code off| B["Naive loops"]
  A -->|vector code on| C["Explicit SIMD"]
  B --> D{{"Same answers?"}}
  C --> D
  D -->|yes| E["Run 1"]
  D -->|yes| F["Run 2"]
  E --> G["Clear only if both runs agree"]
  F --> G
```

## The results

I'm a proper scientist, so the numbers need their uncertainty to be comparable. Everything was timed in
two full runs, and a difference only counts if both of them agree.

!!! note "How to read the charts"

    Below 1 the first one is faster. The bar through a mark is its 95% interval, from resampling the
    measurements. A filled mark and a ✓ mean that the difference is clear: the interval excludes 1,
    on the same side, in both runs. A hollow mark is not clear. This is checked before rounding, so
    a clear interval can end at 1.00. The charts show run 2.

### Naive against explicit

--8<-- "mojo-blood-rust/gain.html"

Mojo gains on all seven, Rust on five and Blood on four. It is quite easy to spot where Mojo gains the
most: 7.9 times faster on `matrix_int`, 6.3 times on `raw` and 4.6 times on `matrix_f64`. Those are also
the three where its naive loops fall behind, taking 7.9, 4.9 and 4.8 times as long as Rust.[^medians]

The reason is that Mojo's compiler left all three loops scalar, meaning one number at a time, which
shows in the disassembly. It is not because the loops are impossible to vectorize, as `clang -O3` did it
to all three when given Mojo's own LLVM IR. Mojo just does not do it unless you ask.

Rust and Blood are more forgiving. On the matrix products their compilers had already vectorized the
naive loops, so writing it by hand gains nothing. On `matrix_int` it even made them about 7% slower, and
I do not know why.

That does not mean you can always trust the compiler. None of the three vectorized the naive Mandelbrot
loops, and there explicit SIMD takes a bit more than half the time for integers and less than a third
for floating point, in every language.

### Language against language

With explicit SIMD everywhere, this is what is left between the languages:

--8<-- "mojo-blood-rust/relative.html"

Every median is within about 11% of Rust, in both runs. Counting Mojo against Blood, which is not in
the chart, 5 of 21 comparisons are clear:

--8<-- "mojo-blood-rust/clear.md"

Rust is ahead on `collatz`, Mojo is ahead on `matrix_int`, and Blood is ahead of Mojo on `nbody`. In
other words, nobody wins.

??? abstract "All the numbers, run 2"

    Median ± MAD in milliseconds per round, and ratios with their 95% interval. Click a heading to
    sort.

    <div class="sortable" markdown>

    --8<-- "mojo-blood-rust/all.md"

    </div>

??? info "How a kernel time is calculated"

    Each program is timed with \(N\) rounds of the kernel and also with none. The difference removes
    start-up and the time it takes to prepare the input:

    $$
    t = \frac{\operatorname{median}(T_N) - \operatorname{median}(T_0)}{N}
    $$

    The spread is the median absolute deviation, combined for the two measurements:

    $$
    \mathrm{MAD} = \operatorname{median}\bigl(\lvert x - \operatorname{median}(x) \rvert\bigr)
    $$

    $$
    \mathrm{MAD}_t = \frac{\sqrt{\mathrm{MAD}_N^2 + \mathrm{MAD}_0^2}}{N}
    $$

    hyperfine 2.0.0 took 12 passes of 2 samples per program in each run. All three compilers built
    for AVX2 with full optimization and without FMA. The LLVM IR check used clang 23.1.7.

### Limits

This ran on one laptop, a Ryzen 7 PRO 5850U with the powersave governor, which was also doing other
work (load average 2.5 to 5.3 before and after the runs). There are 42 intervals and no correction
for looking at that many, so the small differences may be chance.

## So, is Mojo fast?

Yes, but you have to ask for it. With naive loops it can take up to 8 times as long as Rust, and with
explicit SIMD it is on par with both Rust and Blood, in typed, Python-like code.

I would still start with the naive loop, as it is easier to read and sometimes the compiler does the
work for you. Then measure, and write the SIMD where it matters. In Mojo that is just a bit sooner than
in the other two.

## Reproduce it

The sources, the harness and the raw results are in one archive. It needs Nix and x86-64 Linux with
AVX2.

[:material-download: Download the source archive](../../assets/mojo-blood-rust-simd/mojo-blood-rust-bench.tar.gz){ .md-button download }

```bash
tar xzf mojo-blood-rust-bench.tar.gz
cd mojo-blood-rust-bench
nix develop

./build.sh            # builds everything and compares the output
python3 bench.py --simd --cpu 0 --out my-results.json
```

`--cpu` is the logical processor to pin to. The script expects a processor with SMT
(hyper-threading) turned on. A full run took 16 minutes here. The Blood and Rust
programs are derived from David Krcek's [blood-testlabor][testlabor], and his MIT licence is in the
archive as `LICENSE-upstream`.

[article]: https://www.rotecodefraktion.de/en/blog/blood-programmiersprache-rust-vergleich/
[testlabor]: https://codeberg.org/rotecodefraktion/blood-testlabor

[^ratios]: Measured on an Apple M3 Max with macOS. Four of his ten published Blood/Rust ratios did not
    reproduce on my machine, which has another processor, operating system and memory allocator. That
    is not an error in his article.
[^nbody]: With one exception. In `nbody` the explicit version also writes out the ten pairs of bodies
    by hand, so its change is not from vectors alone.
[^collatz]: `collatz` also got a cheaper overflow test, in all three languages. It took Blood from 41.19 to
    34.68 ms, while Rust gained 4% and Mojo did not change.
[^medians]: These are ratios of medians, without intervals. In the literal ports `matrix_int` only took 1.23
    times as long as Rust, as the old loop order kept the Rust compiler from vectorizing it too.

*[SIMD]: Single instruction, multiple data: one instruction works on several values at once
*[MAD]: Median absolute deviation: the typical distance of a sample from the median
*[FMA]: Fused multiply-add: one instruction that multiplies and adds, and rounds only once
*[AVX2]: The 256-bit vector instructions of x86 processors
*[LLVM IR]: The intermediate code that LLVM-based compilers optimize before they produce machine code
