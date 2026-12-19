# Issue 260 verification evidence

[Core issue #260](https://github.com/nimbra-mail/core/issues/260)

Sample-mail desktop verification for candidate `5a482bab9ef120b5f411c96be19e7107d2b882d6`, against core `d373db15da08f28b52a41b9d04fe4eb2a7dbce20` before the change. Both macOS builds use desktop revision `7ea0aa49e442c5ae7cb6ffd9528be38f7ab00b9e`.

Each run uses a fresh isolated home, in-memory secrets and a loopback TLS IMAP fixture supporting the Gmail label commands. Its dummy mailbox contains four fictional messages. A 15-second delay on an unrelated body fetch leaves mail downloading at 50% during the separate IMAP client's archive and the desktop's normal Refresh. The server independently confirms removal of the Inbox label, then the desktop checks its list.

| Scenario | Before | After |
| --- | --- | --- |
| Initial Inbox | 3 messages | 3 messages |
| Archive from another IMAP client, then Refresh | Target stays in Inbox | Target leaves Inbox; other 2 remain |
| Done view | — | Target present |
| Restore target with a new Inbox UID | — | Target returns |
| Archive restored target again | — | Target disappears |

## Visual evidence

- [Side-by-side screenshot](screenshots/before-after.png) and [video](videos/before-after.mp4)
- [Original before](screenshots/before-refresh.png), [original after](screenshots/after-refresh.png), [Done](screenshots/after-done.png), [restored](screenshots/after-restored.png), [repeat archive](screenshots/after-repeat-archive.png)
- [Test transcript](verification/dummy-account-results.txt), [server events](verification/server-events.jsonl), [core regression and suite results](verification/core-tests.txt)

The video consists of real window-only captures at 3 frames/sec, with the empty reader cropped and explanatory captions added. The original window screenshots remain unmodified. The local fixture reproduces the IMAP protocol behavior; no real provider account or physical Windows/iPhone client was needed for these macOS captures.

[Windows build and test run, same candidate core](https://github.com/jab098/nimbra-core/actions/runs/50477523860).

The separate desktop idea about automatic sync visibility is [discussion #874](https://github.com/nimbra-mail/desktop/discussions/874). The [existing manual Refresh indicator screenshot](screenshots/existing-refresh-animation.png) and [recording](videos/existing-refresh-animation.mp4) illustrate existing app components for that discussion.
