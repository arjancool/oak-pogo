#!/usr/bin/env bash
# Keeps one GitHub issue about a failing CI run on main, called by the last job of ci.yml.
#
# A failed run publishes no image, and from 30 November 2026 that went unnoticed for five weeks.
# So a failure opens an issue assigned to the owner, which makes GitHub send a notification. While
# main keeps failing, every run adds a comment to that same issue. The first run in which every
# job succeeds closes it.
#
# Expects GH_TOKEN, REPO, OWNER, RUN_ID, RUN_URL, SHA, EVENT and NEEDS (the needs context as JSON).
set -euo pipefail

TITLE="CI op main mislukt"

# Anyone can open an issue in a public repository, so only one made by the workflow itself counts.
issue=$(gh api --paginate "repos/$REPO/issues?state=open&per_page=100" | jq -rs --arg title "$TITLE" '
  add // []
  | map(select(.title == $title and .user.login == "github-actions[bot]" and (has("pull_request") | not)))
  | .[0].number // empty')

comment() {
  jq -n --arg body "$1" '{body: $body}' | gh api "repos/$REPO/issues/$issue/comments" --input - >/dev/null
}

# On main every job has to succeed. A skipped job is one that waited for a job that failed.
if jq -e 'all(.[]; .result == "success")' <<<"$NEEDS" >/dev/null; then
  if [ -n "$issue" ]; then
    comment "De CI op \`main\` slaagt weer: [deze run]($RUN_URL) voor commit \`${SHA:0:7}\`. De nieuwe image is gepubliceerd."
    jq -n '{state: "closed", state_reason: "completed"}' \
      | gh api -X PATCH "repos/$REPO/issues/$issue" --input - >/dev/null
    echo "main is weer groen. Issue #$issue is gesloten."
  else
    echo "main is groen."
  fi
  exit 0
fi

failed=$(gh api --paginate "repos/$REPO/actions/runs/$RUN_ID/jobs?per_page=100" | jq -rs '
  [.[].jobs[] | select(.conclusion != null and .conclusion != "success" and .conclusion != "skipped")]
  | map("- **\(.name)**: " + ([.steps[]? | select(.conclusion == "failure") | .name] | join(", ") | if . == "" then "geen stap bekend" else . end))
  | join("\n")')

if [ "$EVENT" = "schedule" ]; then run="De wekelijkse CI-run"; else run="De CI-run"; fi
if jq -e '.release.result == "success"' <<<"$NEEDS" >/dev/null; then
  image="De nieuwe image is wel gepubliceerd."
else
  image="Er is geen nieuwe image gepubliceerd. \`latest\` blijft de vorige versie, zonder de updates van daarna."
fi
body="$run op \`main\` is mislukt: [bekijk de run]($RUN_URL), commit \`${SHA:0:7}\`.

${failed:-"- Welke job het is, staat in de run."}

$image"

if [ -n "$issue" ]; then
  comment "$body"
  echo "Opmerking geplaatst bij issue #$issue."
else
  body="$body

Mislukt een controle op bekende kwetsbaarheden? Dan lossen de losse pull requests van Dependabot soms elk maar een deel op, en blijven ze allemaal geblokkeerd. Zet ze dan samen in één pull request.

Dit issue sluit vanzelf zodra een run op \`main\` weer slaagt."
  number=$(jq -n --arg title "$TITLE" --arg body "$body" --arg owner "$OWNER" \
    '{title: $title, body: $body, assignees: [$owner]}' | gh api "repos/$REPO/issues" --input - --jq .number)
  echo "Issue #$number aangemaakt."
fi
