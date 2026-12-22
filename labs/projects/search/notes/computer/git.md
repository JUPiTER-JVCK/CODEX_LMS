# Git, things I always forget
Undo the last commit but keep the changes: git reset --soft HEAD~1
Which commit broke it: git bisect start, then bad, then good.
Get back a deleted branch: git reflog, then git branch name hash.
