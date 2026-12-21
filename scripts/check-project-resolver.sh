#!/usr/bin/env bash
# BET-005: one shared project resolver (soul.md Runtime preflight).
# Static greps + behavioural run of the extracted preflight under every available shell.
# Uses a temporary HOME and a stub gh; never touches the real ~/.circle.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
SOUL=$ROOT/plugins/circle/resources/soul.md
FAIL=0
bad() { echo "FAIL: $*"; FAIL=$((FAIL+1)); }

# --- static checks -------------------------------------------------------
hits=$(grep -rn 'basename "\$PWD"' "$ROOT/plugins" "$ROOT/plugin-ios" "$ROOT/plugin-factory" || true)
[ -z "$hits" ] || bad "basename \"\$PWD\" still present:"$'\n'"$hits"
hits=$(grep -rnE 'PROJECT_NAME=\$\(' --include=SKILL.md "$ROOT/plugins" "$ROOT/plugin-ios" "$ROOT/plugin-factory" || true)
[ -z "$hits" ] || bad "local PROJECT_NAME derivation in skills:"$'\n'"$hits"
hits=$(grep -rnE 'git-common-dir|gh repo view' --include=SKILL.md "$ROOT/plugins" "$ROOT/plugin-ios" "$ROOT/plugin-factory" | grep -v 'skills/triage/' || true)
[ -z "$hits" ] || bad "local resolver copies in skills:"$'\n'"$hits"

resolver_block() { awk '/^```bash/{on=1;next} on&&/^```/{exit} on' "$1"; }
[ "$(resolver_block "$SOUL")" = "$(resolver_block "$ROOT/plugin-ios/resources/project-resolver.md")" ] ||
  bad "plugin-ios/resources/project-resolver.md differs from the soul.md preflight block"

# --- behavioural checks --------------------------------------------------
T=$(mktemp -d "${TMPDIR:-/tmp}/resolver.XXXXXX"); trap 'rm -rf "$T"' EXIT
awk '/^## Runtime preflight/{s=1} s&&/^```bash/{on=1;next} on&&/^```/{exit} on' "$SOUL" > "$T/pre.body"
[ -s "$T/pre.body" ] || { bad "no preflight block in soul.md"; exit 1; }
STUB=$T/stub; mkdir "$STUB"
printf '#!/bin/sh\ntouch "$GHMARK"\nprintf "%%s\\n" "${FAKE_GH:-}"\n' > "$STUB/gh"; chmod +x "$STUB/gh"
export GHMARK=$T/gh.called GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
G="git -c user.name=t -c user.email=t@t"

# run SHELL DIR [GIVEN]  -> prints "BASE|PROJECT_NAME"; GIVEN is a path under $HOME/.circle/projects or ""
run() {
  local sh=$1 dir=$2 given=${3:-}
  { printf "BASE='%s'\n" "$given"; tail -n +2 "$T/pre.body"; printf 'printf "%%s|%%s\\n" "$BASE" "$PROJECT_NAME"\n'; } > "$T/pre.sh"
  (cd "$dir" && HOME=$T/home PATH=$STUB:$PATH env -u GH_TOKEN -u GITHUB_TOKEN "$sh" "$T/pre.sh" 2>&1)
}
P() { printf '%s/home/.circle/projects/%s' "$T" "$1"; }
expect() { # label got want
  [ "$2" = "$3" ] || bad "$SH: $1: got [$2] want [$3]"
}
mkrepo() { rm -rf "$1"; mkdir -p "$1"; $G -C "$1" init -q; $G -C "$1" commit -q --allow-empty -m i; }

SHELLS=""; for s in bash sh dash zsh; do command -v "$s" >/dev/null 2>&1 && SHELLS="$SHELLS $s"; done
for SH in $SHELLS; do
  rm -rf "$T/home" "$T/w"; mkdir -p "$T/home" "$T/w"
  # 1. hostile and mixed-case directory names; main checkout == linked worktree
  i=0
  while IFS='|' read -r dname want; do
    i=$((i+1)); d=$T/w/$(printf -- "$dname")
    mkrepo "$d"; wt="$T/w/wt$i"; $G -C "$d" worktree add -q "$wt" -b "b$i" 2>/dev/null
    a=$(run "$SH" "$d"); b=$(run "$SH" "$wt")
    expect "name [$dname] main" "$a" "$(P "$want")|$want"
    expect "name [$dname] worktree" "$b" "$a"
  done <<'NAMES'
plain|plain
My Repo|my-repo
it's|it-s
a$b|a-b
-dash|dash
UPPER|upper
nl\nx|nl-x
.hidden|hidden
NAMES
  # 2. bare repo + linked worktree
  rm -rf "$T/w/foo.git"; $G init -q --bare "$T/w/foo.git"
  mkrepo "$T/w/seed"; $G -C "$T/w/seed" push -q "$T/w/foo.git" HEAD:refs/heads/main 2>/dev/null
  $G -C "$T/w/foo.git" worktree add -q "$T/w/bare-wt" main 2>/dev/null
  expect "bare repo" "$(run "$SH" "$T/w/foo.git")" "$(P foo)|foo"
  expect "bare worktree" "$(run "$SH" "$T/w/bare-wt")" "$(P foo)|foo"
  # 3. non-git
  mkdir -p "$T/w/Non Git"; expect "non-git" "$(run "$SH" "$T/w/Non Git")" "$(P non-git)|non-git"
  # 4. config match: exact, anchored, case-insensitive, .git suffix accepted
  mkdir -p "$T/home/.circle/projects/cfgname" "$T/home/.circle/projects/omron-foresight-ios"
  printf 'project:\n  name: x\n  repo: o/foo\n' > "$T/home/.circle/projects/cfgname/config.yaml"
  printf 'project:\n  repo: OmronHealthCare-OHI/Omron-Connect-iOS\n' > "$T/home/.circle/projects/omron-foresight-ios/config.yaml"
  r=$T/w/other; mkrepo "$r"; wt=$T/w/other-wt; $G -C "$r" worktree add -q "$wt" -b ob 2>/dev/null
  setremote() { $G -C "$r" config remote.origin.url "$1"; }
  setremote git@github.com:o/foo.git;  expect "match ssh"   "$(run "$SH" "$r")" "$(P cfgname)|cfgname"
  expect "match from worktree" "$(run "$SH" "$wt")" "$(P cfgname)|cfgname"
  setremote https://github.com/o/foo;  expect "match https" "$(run "$SH" "$r")" "$(P cfgname)|cfgname"
  setremote git@github.com:o/foobar.git; expect "o/foobar vs o/foo" "$(run "$SH" "$r")" "$(P other)|other"
  setremote 'o/.*';                    expect "regex remote" "$(run "$SH" "$r")" "$(P other)|other"
  setremote '';                        expect "empty remote" "$(run "$SH" "$r")" "$(P other)|other"
  setremote git@github.com:omronhealthcare-ohi/omron-connect-ios.git
  expect "omron case-insensitive" "$(run "$SH" "$r")" "$(P omron-foresight-ios)|omron-foresight-ios"
  # 5. gh only as last resort, output validated
  rm -f "$GHMARK"; setremote git@github.com:o/foo.git; run "$SH" "$r" >/dev/null
  [ ! -e "$GHMARK" ] || bad "$SH: gh called although origin matched"
  setremote git@github.com:o/zzz.git
  expect "gh fallback" "$(FAKE_GH=o/foo run "$SH" "$r")" "$(P cfgname)|cfgname"
  expect "gh bad output" "$(FAKE_GH='o/.*' run "$SH" "$r")" "$(P other)|other"
  # 6. caller-given BASE
  expect "given ok"  "$(run "$SH" "$r" "$T/home/.circle/projects/good-name")" "$(P good-name)|good-name"
  for g in . .. 'a b' a/b ''; do
    expect "given [$g] rejected" "$(run "$SH" "$r" "$T/home/.circle/projects/$g")" "$(P other)|other"
  done
  expect "given outside home" "$(run "$SH" "$r" /etc/x)" "$(P other)|other"
  # 7. migration only when derived; no exit on conflict; no config dir under zsh
  mkdir -p "$T/home/.claude/circle/projects/mig" "$T/home/.claude/circle/projects/given1"
  touch "$T/home/.claude/circle/projects/mig/f" "$T/home/.claude/circle/projects/given1/f"
  mkrepo "$T/w/mig"; run "$SH" "$T/w/mig" >/dev/null; [ -f "$(P mig)/f" ] || bad "$SH: derived migration did not copy"
  run "$SH" "$r" "$T/home/.circle/projects/given1" >/dev/null; [ ! -e "$(P given1)" ] || bad "$SH: migration ran for given BASE"
  mkdir -p "$T/h2"; mkrepo "$T/w/nocfg"
  out=$(cd "$T/w/nocfg" && HOME=$T/h2 PATH=$STUB:$PATH "$SH" "$T/pre.sh" 2>&1); expect "no config dir" "$out" "$T/h2/.circle/projects/nocfg|nocfg"
  echo "shell $SH done"
done
[ $FAIL -eq 0 ] && echo "PASS" || { echo "$FAIL failure(s)"; exit 1; }
