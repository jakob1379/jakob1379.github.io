| Kernel | Language | Naive loops, ms | Explicit SIMD, ms | SIMD / naive | SIMD, relative to Rust |
| --- | --- | ---: | ---: | ---: | ---: |
| `collatz` | Rust | 35.55 ± 0.46 | 27.95 ± 0.27 | 0.79 (0.75 to 0.82) :material-check:{ title='clear in both runs' } | 1.00 |
| `collatz` | Mojo | 48.39 ± 0.82 | 30.60 ± 0.37 | 0.63 (0.61 to 0.65) :material-check:{ title='clear in both runs' } | 1.09 (1.04 to 1.14) :material-check:{ title='clear in both runs' } |
| `collatz` | Blood | 35.67 ± 0.40 | 30.63 ± 0.40 | 0.86 (0.84 to 0.89) :material-check:{ title='clear in both runs' } | 1.10 (1.05 to 1.13) :material-check:{ title='clear in both runs' } |
| `raw` | Rust | 5.85 ± 0.39 | 4.62 ± 0.16 | 0.79 (0.71 to 0.87) :material-check:{ title='clear in both runs' } | 1.00 |
| `raw` | Mojo | 27.46 ± 1.74 | 4.64 ± 0.18 | 0.17 (0.16 to 0.19) :material-check:{ title='clear in both runs' } | 1.00 (0.92 to 1.07) |
| `raw` | Blood | 6.20 ± 0.44 | 4.65 ± 0.18 | 0.75 (0.72 to 0.86) :material-check:{ title='clear in both runs' } | 1.01 (0.92 to 1.09) |
| `matrix_int` | Rust | 8.78 ± 0.48 | 9.04 ± 0.75 | 1.03 (0.94 to 1.08) | 1.00 |
| `matrix_int` | Mojo | 68.36 ± 3.95 | 8.57 ± 0.91 | 0.13 (0.12 to 0.14) :material-check:{ title='clear in both runs' } | 0.95 (0.88 to 1.06) |
| `matrix_int` | Blood | 8.51 ± 0.73 | 8.68 ± 0.49 | 1.02 (0.94 to 1.10) | 0.96 (0.93 to 1.04) |
| `matrix_f64` | Rust | 60.96 ± 4.62 | 64.18 ± 6.25 | 1.05 (0.96 to 1.18) | 1.00 |
| `matrix_f64` | Mojo | 274.10 ± 9.42 | 62.13 ± 3.60 | 0.23 (0.21 to 0.24) :material-check:{ title='clear in both runs' } | 0.97 (0.87 to 1.02) |
| `matrix_f64` | Blood | 62.91 ± 6.99 | 63.29 ± 4.59 | 1.01 (0.94 to 1.11) | 0.99 (0.92 to 1.07) |
| `mandel_int` | Rust | 34.72 ± 0.61 | 18.91 ± 0.12 | 0.54 (0.53 to 0.57) :material-check:{ title='clear in both runs' } | 1.00 |
| `mandel_int` | Mojo | 34.12 ± 0.66 | 19.61 ± 0.39 | 0.57 (0.56 to 0.61) :material-check:{ title='clear in both runs' } | 1.04 (1.02 to 1.08) :material-check:{ title='clear in both runs' } |
| `mandel_int` | Blood | 34.53 ± 0.44 | 20.10 ± 0.42 | 0.58 (0.57 to 0.63) :material-check:{ title='clear in both runs' } | 1.06 (1.05 to 1.18) :material-check:{ title='clear in both runs' } |
| `mandel_f64` | Rust | 34.36 ± 0.65 | 9.57 ± 0.20 | 0.28 (0.27 to 0.31) :material-check:{ title='clear in both runs' } | 1.00 |
| `mandel_f64` | Mojo | 34.22 ± 0.49 | 10.19 ± 0.39 | 0.30 (0.29 to 0.33) :material-check:{ title='clear in both runs' } | 1.07 (0.95 to 1.15) |
| `mandel_f64` | Blood | 34.27 ± 0.65 | 10.16 ± 0.11 | 0.30 (0.29 to 0.32) :material-check:{ title='clear in both runs' } | 1.06 (0.94 to 1.13) |
| `nbody` | Rust | 68.90 ± 1.93 | 57.76 ± 1.22 | 0.84 (0.72 to 0.86) :material-check:{ title='clear in both runs' } | 1.00 |
| `nbody` | Mojo | 80.05 ± 2.20 | 60.50 ± 0.84 | 0.76 (0.69 to 0.78) :material-check:{ title='clear in both runs' } | 1.05 (1.03 to 1.07) :material-check:{ title='clear in both runs' } |
| `nbody` | Blood | 58.41 ± 0.74 | 57.53 ± 0.71 | 0.99 (0.97 to 1.03) | 1.00 (0.98 to 1.05) |
