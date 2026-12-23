# Project resolver

Sets `BASE` (`~/.circle/projects/<project>`) and `PROJECT_NAME`, so standalone reviews are saved in the same place as Circle's other output.

The block is a copy of the Runtime preflight in the core plugin's `resources/soul.md`, because this companion can run without the core. If it reports conflicting legacy state (non-zero status), do not create `$BASE`: ask the user which copy to keep and copy that folder to `$BASE`, or do not save the review when no user can answer. Never edit it here: change `soul.md` and copy the block. `scripts/check-project-resolver.sh` fails when the two differ.

If the caller's prompt has a line `BASE: <absolute path>` and the part after `$HOME/.circle/projects/` is a single name made only of `a-z 0-9 . _ -` characters, put that path between the single quotes of the first line below, literally. In every other case leave the quotes empty. Never change anything else in the block.

```bash
BASE=''
DERIVED=0
CONFLICT=0
case "$BASE" in
  "$HOME"/.circle/projects/?*)
    case "${BASE#"$HOME"/.circle/projects/}" in .|..|*[!a-z0-9._-]*) BASE="" ;; esac ;;
  *) BASE="" ;;
esac

if [ -n "$BASE" ]; then
  PROJECT_NAME=${BASE##*/}
else
  DERIVED=1
  ROOT=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || ROOT=""
  if [ -n "$ROOT" ]; then
    ROOT=${ROOT%/}
    case "${ROOT##*/}" in .git) ROOT=${ROOT%/*} ;; esac
  else
    ROOT=$PWD
  fi
  PROJECT_NAME=$(printf '%s' "${ROOT%/}" | sed 's|.*/||' | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9._-' '-')
  PROJECT_NAME=${PROJECT_NAME%.git}
  PROJECT_NAME=$(printf '%s' "$PROJECT_NAME" | sed 's/^[.-]*//')
  [ -n "$PROJECT_NAME" ] || PROJECT_NAME=project

  # Config match: exact OWNER/REPO equality on the `repo:` value, case-insensitive.
  CIRCLE_PROJECTS="$HOME/.circle/projects"
  OLD_CLAUDE="$HOME/.claude/circle/projects"; OLD_CODEX="$HOME/.codex/circle/projects"
  # Legacy configs count only until this project has a folder under the new root.
  if [ -e "$CIRCLE_PROJECTS/$PROJECT_NAME" ]; then OLD_CLAUDE=$CIRCLE_PROJECTS; OLD_CODEX=$CIRCLE_PROJECTS; fi
  circle_repo_ok() { case "$1" in ""|*[!A-Za-z0-9._/-]*|*/*/*|/*|*/) return 1 ;; */*) return 0 ;; esac; return 1; }
  circle_match() {
    circle_repo_ok "$1" || return 0
    for D in "$CIRCLE_PROJECTS" "$OLD_CLAUDE" "$OLD_CODEX"; do
      find "$D" -mindepth 2 -maxdepth 2 -name config.yaml 2>/dev/null | sort
    done | while IFS= read -r F; do
      awk -v want="$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')" '$1=="repo:"{v=tolower($2); gsub("[^-a-z0-9._/]","",v); if(v==want) f=1} END{exit !f}' "$F" 2>/dev/null || continue
      D=${F%/config.yaml}
      # A legacy name already taken by another repository in the new root is not a match.
      case "$F" in "$CIRCLE_PROJECTS"/*) ;; *) grep -qs '^[[:space:]]*repo:' "$CIRCLE_PROJECTS/${D##*/}/config.yaml" && continue ;; esac
      printf '%s\n' "${D##*/}"; break
    done
  }
  U=$(git remote get-url origin 2>/dev/null); U=${U%/}; U=${U%.git}
  case "$U" in */*|*:*) R=${U##*/}; O=${U%/*}; O=${O##*[/:]}; X="$O/$R" ;; *) X="" ;; esac
  M=$(circle_match "$X")
  if [ -z "$M" ] && command -v gh >/dev/null 2>&1 &&
     [ -n "$(find "$CIRCLE_PROJECTS" "$OLD_CLAUDE" "$OLD_CODEX" -mindepth 2 -maxdepth 2 -name config.yaml -exec grep -ls '^[[:space:]]*repo:' {} + 2>/dev/null | head -n 1)" ]; then
    M=$(circle_match "$(gh repo view --json nameWithOwner -q .nameWithOwner 2>/dev/null)")
  fi
  case "$M" in ""|.|..|*[!a-z0-9._-]*) ;; *) PROJECT_NAME=$M ;; esac
  BASE="$HOME/.circle/projects/$PROJECT_NAME"
fi

if [ "$DERIVED" = 1 ] && [ ! -e "$BASE" ]; then
  CLAUDE_STATE="$HOME/.claude/circle/projects/$PROJECT_NAME"
  CODEX_STATE="$HOME/.codex/circle/projects/$PROJECT_NAME"
  LEGACY_STATE=""

  if [ -d "$CLAUDE_STATE" ] && [ -d "$CODEX_STATE" ]; then
    if diff -qr "$CLAUDE_STATE" "$CODEX_STATE" >/dev/null; then
      LEGACY_STATE="$CLAUDE_STATE"
    else
      echo "Circle found conflicting legacy state in $CLAUDE_STATE and $CODEX_STATE; choose one before continuing." >&2
      CONFLICT=1
    fi
  elif [ -d "$CLAUDE_STATE" ]; then
    LEGACY_STATE="$CLAUDE_STATE"
  elif [ -d "$CODEX_STATE" ]; then
    LEGACY_STATE="$CODEX_STATE"
  fi

  if [ -n "$LEGACY_STATE" ]; then
    mkdir -p "${BASE%/*}" && cp -a "$LEGACY_STATE" "$BASE"
  fi
fi
[ "$CONFLICT" = 0 ]
```

Never delete or modify the legacy source.
