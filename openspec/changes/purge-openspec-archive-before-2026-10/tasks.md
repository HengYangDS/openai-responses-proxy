# Tasks

## 1. Delete the archive

- [x] 1.1 Remove the 184 archived Change directories dated before 2026-10-01 from
      `openspec/changes/archive/`; done when `ls openspec/changes/archive` lists only names dated
      2026-10-01 or later. (commit `6aae49db`; 184 archived Change directories from 2026-07-30 to
      2026-09-04 removed, 104 dated 2026-10-01 or later kept)
- [x] 1.2 Commit the deletion with the Change; done when the Lane format check passes. (`6aae49db`;
      the Lane format check reports `pass passed`)

## 2. Verification

- [x] 2.1 Check the repository; done when the check and the readiness proof pass. (check ticket
      #59366 queue 2026-12-27 23:57:26, admitted 2026-12-28 00:13:32, released 00:17:45 exit 0;
      readiness reports `pass observed`)
