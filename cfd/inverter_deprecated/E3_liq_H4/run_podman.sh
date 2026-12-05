#!/bin/bash
# usage: [NP=6] ./run_podman.sh [mesh]. The image entrypoint cd's to /home/openfoam, so Allrun is called by its path.
CASE="$(cd "$(dirname "$0")" && pwd)"
podman run --rm --userns=keep-id --ipc=host -e NP="${NP:-16}" -v "$CASE":"$CASE" \
  docker.io/opencfd/openfoam-default:2406 bash "$CASE/Allrun" "$@"
