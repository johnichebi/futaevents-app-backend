#!/usr/bin/env bash
# Open the futaevents database, or run one query: ./db.sh "SELECT * FROM users;"
DB=futaevents

if [ $# -eq 0 ]; then
  sudo -u postgres psql -d "$DB"
else
  sudo -u postgres psql -d "$DB" -c "$1"
fi
