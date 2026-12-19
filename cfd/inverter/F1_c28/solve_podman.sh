#!/bin/bash
CASE="$(cd "$(dirname "$0")" && pwd)"
podman run --rm --userns=keep-id --ipc=host -e NP="${NP:-16}" -v "$CASE":"$CASE" \
  docker.io/opencfd/openfoam-default:2406 bash "$CASE/Allsolve"
