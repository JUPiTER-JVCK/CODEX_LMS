#!/bin/zsh
# backup.zsh run     save everything to every repository, thin out old states, check a part of the data
# backup.zsh test    get files back and compare them with the originals
# backup.zsh status  when did it last work?
# Settings are in ~/.config/backup/settings (or $BACKUP_CONF/settings).
set -eu
setopt pipefail

CONF=${BACKUP_CONF:-$HOME/.config/backup}
source $CONF/settings
[[ -n ${RESTIC_PASSWORD_FILE:-} ]] || export RESTIC_PASSWORD_COMMAND=${RESTIC_PASSWORD_COMMAND:-"security find-generic-password -s backup -w"}
CANARY=$FOLDERS[1]/.backup-canary

say() { print -r -- "$(date '+%F %T')  $*" | tee -a $CONF/log.txt }

alarm() {                                       # a backup that fails in silence is worse than none
  say "FAILED: $1"
  if (( $+commands[osascript] )); then
    osascript -e "display notification \"$1\" with title \"Backup failed\" sound name \"Basso\"" || true
  fi
}

run() {
  date '+%F %T' > $CANARY                       # a small file that is different every time
  local repo failed=0
  for repo in $REPOS; do
    say "saving to $repo"
    if restic -r $repo backup --quiet --exclude-caches --exclude-file $CONF/excludes.txt $FOLDERS &&
       restic -r $repo forget --quiet --prune $KEEP &&
       restic -r $repo check --quiet --read-data-subset=2%; then
      say "ok, now $(restic -r $repo snapshots --json | jq length) states"
    else
      alarm "$repo"
      failed=1
    fi
  done
  (( failed )) || date +%s > $CONF/last-success
  return $failed
}

restore_test() {
  setopt local_options extended_glob
  local repo work file bad=0 same=0 changed=0
  local -a sample only
  work=$(mktemp -d)
  trap "rm -rf ${(q)work}" EXIT
  for repo in $REPOS; do
    # the canary and ten files chosen by chance
    sample=($CANARY ${(f)"$(restic -r $repo ls latest --json | jq -r 'select(.type == "file").path' | grep -v backup-canary | sort -R | head -10)"})
    only=()
    for file in $sample; do only+=(--include ${file//(#m)[\\*?\[]/\\$MATCH}); done     # these characters mean something to restic
    restic -r $repo restore latest --target $work $only > /dev/null
    for file in $sample; do
      if [[ ! -f $work$file ]]; then
        say "missing in the copy: $file"; bad=$((bad + 1))
      elif cmp -s $file $work$file; then
        same=$((same + 1))
      elif [[ ! -e $file || $file -nt $CONF/last-success ]]; then
        changed=$((changed + 1))                # you changed or deleted it since: that is what the copy is for
      else
        say "different: $file"; bad=$((bad + 1))
      fi
    done
    rm -rf $work/*
  done
  say "restore test: $same equal, $changed changed since, $bad bad"
  (( bad == 0 )) || { alarm "the restore test found $bad bad files"; return 1 }
}

status_of() {
  local last=$(cat $CONF/last-success 2>/dev/null || print 0) days
  days=$(( ($(date +%s) - last) / 86400 ))
  if (( last == 0 )); then print "never"; return 1; fi
  print "last success $days days ago"
  (( days <= 3 )) || { alarm "no backup for $days days"; return 1 }
}

case ${1:-} in
  run)    run ;;
  test)   restore_test ;;
  status) status_of ;;
  *)      sed -n '2,5s/^# //p' $0; exit 2 ;;
esac
