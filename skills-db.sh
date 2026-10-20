#!/bin/bash
# skills-db.sh - check, update and provision the skills.db artifact of this collection.
#
# Compatible with macOS /bin/bash 3.2 (Apple Silicon and Intel) and with Bash on Linux.
# Offline. Requires git, python3 (3.10+, standard library only) and shasum or sha256sum.
# It never edits sources.json of the consumer, never pushes, never executes skill content.
#
#   ./skills-db.sh status             quick report: tree, artifact, provenance, verdict
#   ./skills-db.sh check              full verification: collection check, artifact verify, freshness
#   ./skills-db.sh update             rebuild dist/skills.db from a clean commit, then verify
#   ./skills-db.sh install DIR        copy the verified artifact into DIR as skills-<digest12>.db
#   ./skills-db.sh entry              print the candidate sources.json reviewed[] entry
#
# Options: --db PATH (default dist/skills.db, or $SKILLS_DB), --allow-dirty (dev builds only).
# Exit codes: 0 success/current, 1 failure or stale artifact, 2 usage error.
set -euo pipefail

ROOT="$(CDPATH='' cd "$(dirname "$0")" && pwd -P)"
PYTHON_BIN="${PYTHON:-python3}"
DB_FILE="${SKILLS_DB:-$ROOT/dist/skills.db}"
ALLOW_DIRTY=0
export PYTHONDONTWRITEBYTECODE=1
export PYTHONUTF8=1

usage() {
  sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'
}
say()  { printf '%s\n' "$*"; }
warn() { printf 'skills-db: warning: %s\n' "$*" >&2; }
fail() { printf 'skills-db: %s\n' "$*" >&2; exit 1; }
need() { command -v "$1" >/dev/null 2>&1 || fail "$1 is required and was not found in PATH"; }

sha256_file() {
  if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | cut -d ' ' -f 1
  elif command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d ' ' -f 1
  else fail "shasum or sha256sum is required"
  fi
}
file_size() { wc -c < "$1" | tr -d ' '; }
is_git() { [ -d "$ROOT/.git" ]; }
git_head() { git -C "$ROOT" rev-parse --verify HEAD 2>/dev/null || true; }
git_dirty() {
  if [ -n "$(git -C "$ROOT" status --porcelain 2>/dev/null)" ]; then echo 1; else echo 0; fi
}

# Reads the manifest row of a database read-only and prints tab-separated fields.
# Fields: digest, commit (or "null"), dirty, skills, categories, pairs, resources, builder, sqlite, updated
read_manifest() {
  "$PYTHON_BIN" -B - "$1" <<'PY'
import pathlib, sqlite3, sys
path = pathlib.Path(sys.argv[1]).resolve()
db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
try:
    row = db.execute(
        "SELECT content_digest, upstream_commit, build_dirty, skill_count, category_count, "
        "relation_pair_count, resource_count, builder, sqlite_version, updated FROM manifest"
    ).fetchone()
finally:
    db.close()
if row is None:
    sys.exit("skills-db: the database has no manifest row")
values = ["null" if value is None else str(value).replace("\t", " ") for value in row]
print("\t".join(values))
PY
}

load_manifest() {
  [ -f "$DB_FILE" ] || fail "artifact not found: $DB_FILE (run: ./skills-db.sh update)"
  local line
  line="$(read_manifest "$DB_FILE")" || fail "could not read the manifest of $DB_FILE"
  IFS=$'\t' read -r MF_DIGEST MF_COMMIT MF_DIRTY MF_SKILLS MF_CATEGORIES MF_PAIRS MF_RESOURCES MF_BUILDER MF_SQLITE MF_UPDATED <<EOT
$line
EOT
  DB_SHA="$(sha256_file "$DB_FILE")"
  SHORT_DIGEST="${MF_DIGEST%"${MF_DIGEST#????????????}"}"
}

# Verdict about the artifact relative to the working tree and HEAD. Sets VERDICT and VERDICT_TEXT.
freshness() {
  local head dirty
  VERDICT="CURRENT"; VERDICT_TEXT="artifact matches HEAD and the tree is clean"
  if ! is_git; then
    VERDICT="NO_GIT"; VERDICT_TEXT="the collection is not a Git repository; provenance cannot be established"; return
  fi
  head="$(git_head)"; dirty="$(git_dirty)"
  if [ "$MF_COMMIT" = "null" ] || [ "$MF_DIRTY" != "0" ]; then
    VERDICT="DIRTY_BUILD"; VERDICT_TEXT="artifact was built without a clean commit (not production-eligible)"
  elif [ "$MF_COMMIT" != "$head" ]; then
    VERDICT="STALE"; VERDICT_TEXT="artifact was built from $MF_COMMIT but HEAD is $head"
  elif [ "$dirty" = "1" ]; then
    VERDICT="UNCOMMITTED"; VERDICT_TEXT="artifact matches HEAD but the tree has uncommitted changes"
  fi
}

print_entry() {
  local file_name="${1:-skills-$SHORT_DIGEST.db}"
  "$PYTHON_BIN" -B - "$MF_DIGEST" "$MF_COMMIT" "$DB_SHA" "$file_name" <<'PY'
import json, sys
digest, commit, sha, name = sys.argv[1:5]
print(json.dumps({"content_digest": digest, "upstream_commit": None if commit == "null" else commit, "db_sha256": sha, "file": name}, indent=2))
PY
}

cmd_status() {
  say "collection : $ROOT"
  say "platform   : $(uname -s) $(uname -m), $("$PYTHON_BIN" -c 'import platform, sqlite3; print("python " + platform.python_version() + ", sqlite " + sqlite3.sqlite_version)')"
  if is_git; then
    say "tree       : HEAD $(git_head) ($([ "$(git_dirty)" = "1" ] && echo 'uncommitted changes' || echo 'clean'))"
  else
    say "tree       : not a Git repository"
  fi
  if [ ! -f "$DB_FILE" ]; then
    say "artifact   : missing ($DB_FILE)"
    say "verdict    : MISSING - run ./skills-db.sh update"
    return 1
  fi
  load_manifest
  say "artifact   : $DB_FILE ($(file_size "$DB_FILE") bytes)"
  say "db_sha256  : $DB_SHA"
  say "digest     : $MF_DIGEST"
  say "provenance : commit $MF_COMMIT, dirty $MF_DIRTY, builder $MF_BUILDER, sqlite $MF_SQLITE, updated $MF_UPDATED"
  say "counts     : $MF_SKILLS skills, $MF_CATEGORIES categories, $MF_PAIRS relation pairs, $MF_RESOURCES resources"
  local provenance="${DB_FILE%.db}.provenance.json"
  if [ -f "$provenance" ]; then
    if grep -q "\"db_sha256\": \"$DB_SHA\"" "$provenance"; then say "record     : $provenance matches the artifact"
    else say "record     : $provenance does NOT match the artifact hash"; fi
  else
    say "record     : no provenance record next to the artifact"
  fi
  freshness
  say "verdict    : $VERDICT - $VERDICT_TEXT"
  [ "$VERDICT" = "CURRENT" ]
}

cmd_check() {
  say "== 1/3 collection check (structure, graph, lint, syntax, catalogs, tests)"
  "$ROOT/collection.sh" check
  say "== 2/3 artifact verification against the Markdown tree"
  [ -f "$DB_FILE" ] || fail "artifact not found: $DB_FILE (run: ./skills-db.sh update)"
  "$ROOT/collection.sh" db --verify "$DB_FILE" >/dev/null
  load_manifest
  say "verified   : $DB_FILE (digest $MF_DIGEST, sha256 $DB_SHA)"
  say "== 3/3 provenance freshness"
  freshness
  say "verdict    : $VERDICT - $VERDICT_TEXT"
  if [ "$VERDICT" = "CURRENT" ]; then
    say "entry      :"; print_entry; return 0
  fi
  if [ "$ALLOW_DIRTY" = "1" ] && [ "$VERDICT" != "STALE" ]; then
    warn "accepted with --allow-dirty; this artifact must not be pinned in production"; return 0
  fi
  say "next       : commit the tree, then ./skills-db.sh update"
  return 1
}

cmd_update() {
  need git
  if ! is_git; then
    [ "$ALLOW_DIRTY" = "1" ] || fail "not a Git repository; the artifact would carry no provenance. Run make github-bootstrap first, or pass --allow-dirty for a development build."
    warn "building without Git provenance (--allow-dirty)"
  elif [ "$(git_dirty)" = "1" ]; then
    [ "$ALLOW_DIRTY" = "1" ] || fail "the tree has uncommitted changes; commit them first (make github-push) so the artifact records a clean commit, or pass --allow-dirty for a development build."
    warn "building from a dirty tree (--allow-dirty); the result is not production-eligible"
  fi
  local output
  output="$DB_FILE"
  say "== building $output"
  "$ROOT/collection.sh" db --output "$output" >/dev/null
  say "== verifying"
  "$ROOT/collection.sh" db --verify "$output" >/dev/null
  load_manifest
  freshness
  say "built      : $output ($(file_size "$output") bytes)"
  say "digest     : $MF_DIGEST"
  say "db_sha256  : $DB_SHA"
  say "provenance : commit $MF_COMMIT, dirty $MF_DIRTY"
  say "verdict    : $VERDICT - $VERDICT_TEXT"
  say "entry      :"; print_entry
  say "next       : review, then ./skills-db.sh install /path/to/AGENTS_DB_DIR and enter the entry in sources.json of the consumer"
}

cmd_install() {
  local target_dir="${1:-}"
  [ -n "$target_dir" ] || { usage; exit 2; }
  [ -d "$target_dir" ] || fail "target directory does not exist: $target_dir"
  [ -L "$target_dir" ] && fail "target directory must not be a symlink: $target_dir"
  "$ROOT/collection.sh" db --verify "$DB_FILE" >/dev/null
  load_manifest
  freshness
  if [ "$VERDICT" != "CURRENT" ] && [ "$VERDICT" != "UNCOMMITTED" ]; then
    [ "$ALLOW_DIRTY" = "1" ] || fail "refusing to install: $VERDICT_TEXT (pass --allow-dirty for a development copy)"
    warn "installing a non-production artifact (--allow-dirty)"
  fi
  local name target
  name="skills-$SHORT_DIGEST.db"
  target="$(CDPATH='' cd "$target_dir" && pwd -P)/$name"
  if [ -e "$target" ]; then
    if [ "$(sha256_file "$target")" = "$DB_SHA" ]; then
      say "unchanged  : $target already holds this exact artifact"
    else
      fail "refusing to overwrite $target: a different file with the same digest-based name exists"
    fi
  else
    cp "$DB_FILE" "$target.tmp"
    chmod 0644 "$target.tmp"
    [ "$(sha256_file "$target.tmp")" = "$DB_SHA" ] || { rm -f "$target.tmp"; fail "copy verification failed"; }
    mv "$target.tmp" "$target"
    say "installed  : $target"
  fi
  say "entry      : (add to reviewed[] in the consumer's sources.json and set active to the digest)"
  print_entry "$name"
}

cmd_entry() {
  load_manifest
  print_entry
}

main() {
  local command=""
  local positional=""
  while [ $# -gt 0 ]; do
    case "$1" in
      --db) [ $# -ge 2 ] || { usage; exit 2; }; DB_FILE="$2"; shift 2 ;;
      --allow-dirty) ALLOW_DIRTY=1; shift ;;
      -h|--help|help) usage; exit 0 ;;
      status|check|update|install|entry)
        [ -z "$command" ] || { usage; exit 2; }; command="$1"; shift ;;
      *)
        if [ "$command" = "install" ] && [ -z "$positional" ]; then positional="$1"; shift
        else usage; exit 2; fi ;;
    esac
  done
  [ -n "$command" ] || { usage; exit 2; }
  need "$PYTHON_BIN"
  case "$(uname -s)/$(uname -m)" in
    Darwin/arm64) ;;
    Darwin/*) warn "running on macOS $(uname -m); the artifact format does not depend on the architecture" ;;
    *) ;;
  esac
  case "$command" in
    status) cmd_status ;;
    check) cmd_check ;;
    update) cmd_update ;;
    install) cmd_install "$positional" ;;
    entry) cmd_entry ;;
  esac
}
main "$@"
