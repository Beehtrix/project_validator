- **Dockerfiles are parsed and linted in CI, the linter failing on any finding** (#687): a Dockerfile nothing in CI
  parses (hadolint, `docker build --check`, or a build) fails `data-wellformed`; `docker build --check` counts as a
  static analyzer; `warnings-as-errors` asks Docker's linter to fail on any finding, and hadolint with a
  `--failure-threshold` above `info` warns. A tool serving several checks (hadolint lints and scans) keeps why its run
  is weaker or can't fail for each of them.
