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
hits=$(grep -rnE 'git-common-dir|gh repo view' --include=SKILL.md "$ROOT/plugins" "$ROOT/plugin-ios" "$ROOT/plugin-factory" | grep -v -e 'skills/triage/' -e 'approved-commands.json' || true)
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
  # 8. conflicting legacy copies: non-zero status, nothing created
  mkdir -p "$T/home/.claude/circle/projects/clash" "$T/home/.codex/circle/projects/clash"
  echo a > "$T/home/.claude/circle/projects/clash/f"; echo b > "$T/home/.codex/circle/projects/clash/f"
  mkrepo "$T/w/clash"
  (cd "$T/w/clash" && HOME=$T/home PATH=$STUB:$PATH "$SH" "$T/pre.body" >/dev/null 2>&1) && bad "$SH: legacy conflict returned success"
  [ ! -e "$(P clash)" ] || bad "$SH: legacy conflict created BASE"
  (cd "$T/w/mig" && HOME=$T/home PATH=$STUB:$PATH "$SH" "$T/pre.body" >/dev/null 2>&1) || bad "$SH: normal run returned a failure"
  # 9. custom project name known only to a legacy config: found, migrated; ignored once the new folder exists
  mkdir -p "$T/home/.claude/circle/projects/oldname"
  printf 'project:\n  repo: o/renamed\n' > "$T/home/.claude/circle/projects/oldname/config.yaml"
  mkrepo "$T/w/renamed"; $G -C "$T/w/renamed" config remote.origin.url git@github.com:o/renamed.git
  mkdir -p "$(P renamed)"; expect "legacy name, new folder exists" "$(run "$SH" "$T/w/renamed")" "$(P renamed)|renamed"
  rmdir "$(P renamed)"; expect "legacy custom name" "$(run "$SH" "$T/w/renamed")" "$(P oldname)|oldname"
  [ -f "$(P oldname)/config.yaml" ] || bad "$SH: legacy custom name not migrated"
  expect "legacy custom name, second run" "$(run "$SH" "$T/w/renamed")" "$(P oldname)|oldname"
  # 10. a legacy name owned by another repository in the new root is not used
  mkdir -p "$(P taken)" "$T/home/.claude/circle/projects/taken"
  printf 'project:\n  repo: org2/api\n' > "$(P taken)/config.yaml"
  printf 'project:\n  repo: org1/api\n' > "$T/home/.claude/circle/projects/taken/config.yaml"
  mkrepo "$T/w/backend"; $G -C "$T/w/backend" config remote.origin.url git@github.com:org1/api.git
  expect "legacy name taken" "$(run "$SH" "$T/w/backend")" "$(P backend)|backend"
  # 11. the ios-review save line after a conflict creates nothing
  { cat "$T/pre.body"; grep 'mkdir -p "$BASE/output/ios-review"' "$ROOT/plugin-ios/skills/ios-review/SKILL.md"; } > "$T/ios.sh"
  (cd "$T/w/clash" && HOME=$T/home PATH=$STUB:$PATH "$SH" "$T/ios.sh" >/dev/null 2>&1)
  [ ! -e "$(P clash)" ] || bad "$SH: ios-review created BASE after a conflict"
  # 12. the whole repo value must match: quotes and a comment are fine, anything else is not
  mkrepo "$T/w/whole"; $G -C "$T/w/whole" config remote.origin.url git@github.com:q/whole.git
  mkdir -p "$(P quoted)"
  while IFS='|' read -r value want; do
    printf 'project:\n  repo: %s\n' "$value" > "$(P quoted)/config.yaml"
    expect "repo value [$value]" "$(run "$SH" "$T/w/whole")" "$(P "$want")|$want"
  done <<'VALUES'
q/whole|quoted
"q/whole"|quoted
'q/whole'  # note|quoted
"q/whole backup"|whole
q/whole backup|whole
q/wh(ole|whole
VALUES
  printf 'e2e:\n  repo: q/whole\n' > "$(P quoted)/config.yaml"
  expect "repo under another key" "$(run "$SH" "$T/w/whole")" "$(P whole)|whole"
  printf 'repo: q/whole\n' > "$(P quoted)/config.yaml"
  expect "repo at top level" "$(run "$SH" "$T/w/whole")" "$(P quoted)|quoted"
  # 13. a failed copy creates no BASE, returns a failure, and the next run migrates everything
  mkdir -p "$T/home/.claude/circle/projects/half" "$T/badcp"; echo x > "$T/home/.claude/circle/projects/half/f"
  printf '#!/bin/sh\nfor d; do :; done\nmkdir -p "$d"; echo part > "$d/part"; exit 1\n' > "$T/badcp/cp"; chmod +x "$T/badcp/cp"
  mkrepo "$T/w/half"
  (cd "$T/w/half" && HOME=$T/home PATH=$T/badcp:$STUB:$PATH "$SH" "$T/pre.body" >/dev/null 2>&1) && bad "$SH: failed copy returned success"
  [ ! -e "$(P half)" ] || bad "$SH: failed copy created BASE"
  (cd "$T/w/half" && HOME=$T/home PATH=$STUB:$PATH "$SH" "$T/pre.body" >/dev/null 2>&1) || bad "$SH: retry after a failed copy failed"
  [ -f "$(P half)/f" ] && [ ! -e "$(P half)/part" ] || bad "$SH: retry did not migrate cleanly"
  echo "shell $SH done"
done
[ $FAIL -eq 0 ] && echo "PASS" || { echo "$FAIL failure(s)"; exit 1; }
