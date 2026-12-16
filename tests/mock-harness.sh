#!/usr/bin/env bash
# Exercise an eselect symlink-selector module against mock eselect helpers.
# NOT the real eselect library - a quick logic check only.
# Usage: tests/mock-harness.sh templates/symlink-selector.eselect
set -u
export EROOT=$(mktemp -d)
inherit(){ :; }
die(){ [[ ${1:-} == -q ]] && shift; echo "die: $*" >&2; exit 1; }
canonicalise(){ readlink -f "$1"; }
is_number(){ [[ $1 =~ ^[0-9]+$ ]]; }
write_list_start(){ echo "$*"; }
highlight_marker(){ echo "$1 *"; }
write_numbered_list(){ shift 2; local i=1; for x in "$@"; do echo "  [$i] $x"; ((i++)); done; }
source "$1"
mkdir -p "$EROOT$CAND_DIR"; touch "$EROOT$CAND_DIR"/{alpha,beta,gamma}
echo "== show (unset)"; do_show
echo "== update";       do_update; do_show
echo "== set 2";        do_set 2;  do_show
echo "== set gamma";    do_set gamma; do_list
echo "== bad name"; (do_set nope); echo "rc=$?"
echo "== bad number"; (do_set 9); echo "rc=$?"
echo "== link text:";   readlink "$EROOT$LINK_PATH"
echo "== dangling -> update repairs"; rm "$EROOT$CAND_DIR/gamma"; do_show; do_update; do_show
