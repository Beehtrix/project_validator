"""Docker's practices: a Dockerfile linter stands in for compiler warnings. hadolint fails on any finding unless told
a higher `--failure-threshold`; `docker build --check` fails on any finding."""

from __future__ import annotations

from project_validator.ecosystems.docker import DOCKERFILE_ONLY
from project_validator.facts.practices import Practice, PracticeName, Requirement, Wording, always

DOCKER_LINT_FAILS = Requirement(
    name="hadolint or docker build --check, failing on any finding",
    tools=("hadolint", "Docker build checks"),
    every_finding=True,
)

DOCKER_WARNINGS_AS_ERRORS = Practice(
    name=PracticeName.WARNINGS_AS_ERRORS,
    languages=DOCKERFILE_ONLY,
    requirements=always(DOCKER_LINT_FAILS),
    words=Wording(
        kind="warnings as errors",
        searched="CI configuration",
        hint="run hadolint (it fails on any finding) or docker build --check on the Dockerfiles in CI",
    ),
)
