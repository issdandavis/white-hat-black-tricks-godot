#!/bin/bash
for s in "$@"; do ./dev.sh $s 560 12; done
echo DEVDONE
