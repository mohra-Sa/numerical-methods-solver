# Numerical Methods Solver

Intelligent Numerical Methods Solver Using Python: Bisection, False Position and Fixed Point Iteration, with Manual and Automatic (Compare All Methods) modes.

## Run

```
python -m pip install -r requirements.txt
python main.py
```
On Windows, if `python` is not recognized, use `py` instead.

## Team tasks

See `docs/Numerical_Project_Team_Tasks.docx` for the full plan.

| Task | Member | Work in main.py | Depends on |
|---|---|---|---|
| T1 | Member 1 | Shared helpers (continuity, bracket checks, formatting), test cases | none (first) |
| T2 | Member 2 | `check_bisection`, `bisection_method` | T1 |
| T3 | Member 3 | `check_false_position`, `false_position_method` | T1 |
| T4 | Member 4 | `check_fixed_point`, `fixed_point_method` | T1 |
| T5 | Member 5 | `compare_all_methods`, GUI polish, integration | T2, T3, T4 |

## Team rules

- Checks return `(applicable, status, message)`; status is exactly `"Applicable"`, `"Not Applicable"` or `"Cannot Verify"`.
- Algorithms return `make_result(...)`; status is `"Converged"`, `"Max Iterations Reached"`, `"Diverged"` or `"Failed"` (the GUI shows the iteration table only for `"Converged"`).
- `history` items: `{"iteration", "approximation", "error"}`; error = |x_n - x_(n-1)|; stop when error < 10^(-d).
- Never run an algorithm whose check did not pass.

## Git workflow

1. `git clone <repo-url>` then `git checkout -b task-N-short-name`
2. Commit and `git push -u origin task-N-short-name`
3. Open a Pull Request into `main`; one other member reviews it.
4. Only edit your own functions unless you agree otherwise with the owner.
