#!/bin/bash
# usage: [NP=6] ./run_podman.sh [mesh]   (flags as in CLAUDE.md). The image entrypoint cd's to /home/openfoam, so Allrun
# is called by its absolute path; the case path is found at run time, so the case can be copied to another machine.
CASE="$(cd "$(dirname "$0")" && pwd)"
podman run --rm --userns=keep-id --ipc=host -e NP="${NP:-16}" -v "$CASE":"$CASE" \
  docker.io/opencfd/openfoam-default:2406 bash "$CASE/Allrun" "$@"
