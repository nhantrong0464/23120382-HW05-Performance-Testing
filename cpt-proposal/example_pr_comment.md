### Perf regression check (2 lan chay, nguong p95: +20% va +5 ms; error: +1 pp)

| Label | p95 baseline (ms) | p95 hien tai (median) | p95 tung lan | Thay doi | Error % | Ket qua |
|---|---|---|---|---|---|---|
| 01_Login | 3 | 3.5 | [3, 4] | +0.5 ms (+17%) | 0.00 | dat |
| 02_Search_Products | 2 | 1.5 | [1, 2] | -0.5 ms (-25%) | 0.00 | dat |
| 03_Product_Detail | 3 | 2.5 | [2, 3] | -0.5 ms (-17%) | 0.00 | dat |
| 04_Add_To_Cart | 2 | 1.5 | [1, 2] | -0.5 ms (-25%) | 0.00 | dat |
| 05_View_Cart | 1 | 1 | [1, 1] | +0 ms (+0%) | 0.00 | dat |
| 06_Checkout | 5 | 5.5 | [5, 6] | +0.5 ms (+10%) | 0.00 | dat |
| 07_My_Orders | 3 | 2.5 | [2, 3] | -0.5 ms (-17%) | 0.00 | dat |
| TOTAL | 4 | 3.5 | [3, 4] | -0.5 ms (-12%) | 0.00 | dat |

**PASS**: 0 label regression.
