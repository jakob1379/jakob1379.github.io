| Kernel | Language | Naive loops, ms | Explicit SIMD, ms | SIMD / naive | SIMD, relative to Rust |
| --- | --- | ---: | ---: | ---: | ---: |
| `collatz` | Rust | 40.25 ± 0.86 | 32.09 ± 0.68 | 0.80 (0.76 to 0.82) :material-check:{ title='clear in both runs' } | 1.00 |
| `collatz` | Mojo | 54.47 ± 0.76 | 34.92 ± 0.66 | 0.64 (0.63 to 0.67) :material-check:{ title='clear in both runs' } | 1.09 (1.07 to 1.13) :material-check:{ title='clear in both runs' } |
| `collatz` | Blood | 39.75 ± 0.76 | 34.99 ± 0.53 | 0.88 (0.85 to 0.90) :material-check:{ title='clear in both runs' } | 1.09 (1.07 to 1.12) :material-check:{ title='clear in both runs' } |
| `raw` | Rust | 6.17 ± 0.20 | 4.99 ± 0.31 | 0.81 (0.71 to 0.88) :material-check:{ title='clear in both runs' } | 1.00 |
| `raw` | Mojo | 30.17 ± 1.44 | 4.81 ± 0.13 | 0.16 (0.15 to 0.17) :material-check:{ title='clear in both runs' } | 0.97 (0.88 to 1.02) |
| `raw` | Blood | 6.64 ± 0.57 | 4.92 ± 0.14 | 0.74 (0.69 to 0.80) :material-check:{ title='clear in both runs' } | 0.99 (0.91 to 1.05) |
| `matrix_int` | Rust | 9.16 ± 0.19 | 9.81 ± 0.54 | 1.07 (1.01 to 1.13) :material-check:{ title='clear in both runs' } | 1.00 |
| `matrix_int` | Mojo | 71.95 ± 1.49 | 9.10 ± 0.18 | 0.13 (0.12 to 0.13) :material-check:{ title='clear in both runs' } | 0.93 (0.90 to 0.98) :material-check:{ title='clear in both runs' } |
| `matrix_int` | Blood | 9.26 ± 0.23 | 9.93 ± 0.60 | 1.07 (1.02 to 1.15) :material-check:{ title='clear in both runs' } | 1.01 (0.96 to 1.08) |
| `matrix_f64` | Rust | 63.61 ± 1.53 | 67.78 ± 3.15 | 1.07 (0.98 to 1.10) | 1.00 |
| `matrix_f64` | Mojo | 304.81 ± 7.16 | 65.79 ± 2.85 | 0.22 (0.20 to 0.23) :material-check:{ title='clear in both runs' } | 0.97 (0.94 to 1.05) |
| `matrix_f64` | Blood | 67.02 ± 3.41 | 66.20 ± 3.17 | 0.99 (0.93 to 1.08) | 0.98 (0.93 to 1.06) |
| `mandel_int` | Rust | 38.98 ± 1.37 | 21.84 ± 1.16 | 0.56 (0.53 to 0.62) :material-check:{ title='clear in both runs' } | 1.00 |
| `mandel_int` | Mojo | 39.09 ± 1.82 | 22.95 ± 1.06 | 0.59 (0.55 to 0.63) :material-check:{ title='clear in both runs' } | 1.05 (0.96 to 1.09) |
| `mandel_int` | Blood | 40.40 ± 2.54 | 22.89 ± 0.93 | 0.57 (0.52 to 0.60) :material-check:{ title='clear in both runs' } | 1.05 (0.95 to 1.09) |
| `mandel_f64` | Rust | 38.31 ± 1.31 | 10.76 ± 0.53 | 0.28 (0.27 to 0.31) :material-check:{ title='clear in both runs' } | 1.00 |
| `mandel_f64` | Mojo | 38.57 ± 1.74 | 11.53 ± 0.37 | 0.30 (0.29 to 0.31) :material-check:{ title='clear in both runs' } | 1.07 (1.00 to 1.10) |
| `mandel_f64` | Blood | 39.81 ± 2.20 | 11.56 ± 0.20 | 0.29 (0.28 to 0.31) :material-check:{ title='clear in both runs' } | 1.07 (0.97 to 1.10) |
| `nbody` | Rust | 78.86 ± 2.73 | 65.58 ± 2.58 | 0.83 (0.79 to 0.85) :material-check:{ title='clear in both runs' } | 1.00 |
| `nbody` | Mojo | 89.54 ± 1.91 | 69.13 ± 2.35 | 0.77 (0.73 to 0.80) :material-check:{ title='clear in both runs' } | 1.05 (0.99 to 1.10) |
| `nbody` | Blood | 67.60 ± 2.32 | 65.66 ± 2.25 | 0.97 (0.93 to 1.01) | 1.00 (0.95 to 1.04) |
