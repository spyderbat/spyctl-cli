#!/bin/bash
RUFF="ruff@0.15.22"

if [ "$1" = "--check" ]; then
    uvx "$RUFF" check --select I
    uvx "$RUFF" format --check
else
    uvx "$RUFF" check --select I --fix
    uvx "$RUFF" format
fi
exit