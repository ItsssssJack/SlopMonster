#!/usr/bin/env bash
# Run the three local checks with short, fictional drafts.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
demo=$(mktemp -d)
trap 'rm -rf -- "$demo"' EXIT
cli=(python3 "$root/tools/deslop.py")

printf '%s\n' 'The role requires PostgreSQL and incident response.' > "$demo/posting.txt"
printf '%s\n' 'Migrated the billing database to PostgreSQL.' > "$demo/cv.txt"
printf '\nJob application — look for the requirement without a matching passage.\n'
"${cli[@]}" align "$demo/posting.txt" "$demo/cv.txt" --keyword 'PostgreSQL' --keyword 'incident response'

printf '%s\n' 'Ada, please send the invoice by Friday.' > "$demo/original.txt"
printf '%s\n' 'Ada, please send the invoice by Monday.' > "$demo/edited.txt"
printf '\nEmail — check the change in the deadline.\n'
status=0
"${cli[@]}" compare "$demo/original.txt" "$demo/edited.txt" || status=$?
case $status in
  1) ;; # The sample deliberately changes a date.
  0) echo 'Expected the comparison to flag the changed deadline.' >&2; exit 1 ;;
  *) exit "$status" ;;
esac

printf '\nBlog post — compare the phrase count with its coverage of the body.\n'
"${cli[@]}" seo - --format html --keyword 'roof repair' <<'HTML'
<html><head><title>Roof repair</title></head><body>
<h1>Roof repair</h1><p>Book roof repair today.</p><h2>Call us</h2>
</body></html>
HTML
