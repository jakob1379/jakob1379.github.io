| Kernel | Mojo, ms | Rust, ms | Blood, ms | Mojo / Rust | Mojo / Blood |
| --- | ---: | ---: | ---: | ---: | ---: |
| `fib_rec` | 78.66 ± 1.24 | 93.18 ± 0.40 | 78.60 ± 0.54 | 0.84 (0.84 to 0.92) :material-check:{ title='clear in both runs' } | 1.00 (1.00 to 1.10) |
| `fib_iter` | 39.11 ± 0.26 | 16.62 ± 0.08 | 16.75 ± 0.11 | 2.35 (2.32 to 2.37) :material-check:{ title='clear in both runs' } | 2.34 (2.31 to 2.36) :material-check:{ title='clear in both runs' } |
| `fib_pair` | 13.61 ± 0.19 | 15.55 ± 0.07 | 17.58 ± 0.10 | 0.88 (0.87 to 0.89) :material-check:{ title='clear in both runs' } | 0.77 (0.76 to 0.78) :material-check:{ title='clear in both runs' } |
| `collatz` | 45.77 ± 0.46 | 40.95 ± 0.23 | 34.90 ± 0.29 | 1.12 (1.10 to 1.14) | 1.31 (1.28 to 1.35) :material-check:{ title='clear in both runs' } |
| `sieve` | 83.94 ± 6.01 | 89.58 ± 2.42 | 75.87 ± 7.42 | 0.94 (0.88 to 1.03) | 1.11 (1.05 to 1.22) :material-check:{ title='clear in both runs' } |
| `sort` | 154.01 ± 0.77 | 102.00 ± 0.58 | 83.73 ± 0.34 | 1.51 (1.45 to 1.52) :material-check:{ title='clear in both runs' } | 1.84 (1.74 to 1.85) :material-check:{ title='clear in both runs' } |
| `crc_bit` | 9.76 ± 0.43 | 9.65 ± 0.36 | 9.49 ± 0.39 | 1.01 (0.95 to 1.03) | 1.03 (0.93 to 1.04) |
| `crc_tab` | 94.29 ± 0.88 | 93.45 ± 0.51 | 93.57 ± 0.42 | 1.01 (1.00 to 1.04) | 1.01 (1.00 to 1.04) |
| `raw` | 25.46 ± 0.42 | 6.63 ± 0.87 | 5.66 ± 0.17 | 3.84 (3.69 to 4.49) :material-check:{ title='clear in both runs' } | 4.50 (4.33 to 4.78) :material-check:{ title='clear in both runs' } |
| `parser` | 144.70 ± 2.35 | 177.14 ± 3.53 | 151.40 ± 2.92 | 0.82 (0.80 to 0.86) :material-check:{ title='clear in both runs' } | 0.96 (0.92 to 0.99) |
| `matrix_int` | 115.88 ± 2.41 | 96.43 ± 1.89 | 114.98 ± 3.01 | 1.20 (1.14 to 1.26) :material-check:{ title='clear in both runs' } | 1.01 (0.94 to 1.02) |
| `matrix_f64` | 278.70 ± 2.67 | 74.73 ± 2.84 | 76.90 ± 5.23 | 3.73 (3.38 to 3.87) :material-check:{ title='clear in both runs' } | 3.62 (3.39 to 3.88) :material-check:{ title='clear in both runs' } |
| `mandel_int` | 34.34 ± 0.59 | 34.55 ± 0.43 | 35.88 ± 0.25 | 0.99 (0.97 to 1.01) | 0.96 (0.95 to 1.00) |
| `mandel_f64` | 34.72 ± 0.87 | 34.34 ± 0.57 | 33.92 ± 0.30 | 1.01 (0.99 to 1.03) | 1.02 (1.01 to 1.05) |
| `nbody` | 78.19 ± 0.35 | 67.01 ± 0.54 | 67.31 ± 0.48 | 1.17 (1.16 to 1.33) :material-check:{ title='clear in both runs' } | 1.16 (1.15 to 1.29) :material-check:{ title='clear in both runs' } |
