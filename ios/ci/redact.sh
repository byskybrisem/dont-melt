#!/bin/sh
# prints the useful tail of a signing log without names or team ids (the log is public)
grep -iE "error|fail|denied|required|invalid|missing|exist" "$1" | sed -E 's/(Apple|iPhone) (Distribution|Development): [^"]*/\1 \2: [hidden]/g; s/\([A-Z0-9]{10}\)/([hidden])/g; s/[Tt]eam "[^"]*"/team "[hidden]"/g; s/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+/[mail]/g' | tail -30
