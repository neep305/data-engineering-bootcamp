#!/usr/bin/env bash
set -e

if [ "$ROLE" = "producer" ]; then
    exec python producer.py
elif [ "$ROLE" = "worker" ]; then
    exec python worker.py
else
    exec "$@"
fi
