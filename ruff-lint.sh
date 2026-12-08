#!/bin/bash
RUFF="ruff@0.15.22"

if [ "$1" = "--check" ]; then
    uvx "$RUFF" check
elif [ "$1" = "--summary" ]; then
    uvx "$RUFF" check --statistics
else
    uvx "$RUFF" check --fix
fi
exit