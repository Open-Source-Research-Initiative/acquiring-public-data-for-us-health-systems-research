# Run from the repository root with Rscript --vanilla research/pa-rht/checks.R.
cases <- read.csv("research/pa-rht/development-cases.csv", stringsAsFactors = FALSE)
stopifnot(
  nrow(cases) == 3L,
  !anyDuplicated(cases$case),
  all(cases$v05_result == "payee_payment_project_allocation_unresolved"),
  all(!cases$project_payment_by_cutoff_verified),
  all(!cases$dated_project_issue_verified),
  sum(cases$displayed_payment_cents) == 155547900L
)

cameron <- cases[cases$case == "cameron", ]
stopifnot(
  cameron$issuer_on == "2026-10-07",
  cameron$listed_cents == 8806872L,
  cameron$displayed_payment_cents - cameron$listed_cents == 28L
)
cat("Three payee payments display $1,555,479. Zero project allocations verified.\n")
cat("Cameron display and listed award differ by 28 cents.\n")
