# Makeconf
gentoo eselect-makeconf candidate 


## Templates

- `templates/symlink-selector.eselect` - skeleton eselect module that manages one
  symlink pointing at one of N candidate files (`list`, `show`, `set`, `update`).
  Copy it, edit only the CONFIG block at the top. Root-safe (works with
  `ROOT=`/chroots) and switches the link atomically. Checked against mock
  helpers only (`tests/mock-harness.sh`); try it under real `eselect` before
  relying on it.
