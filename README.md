# Issue 260 verification evidence

[Core issue #260](https://github.com/nimbra-mail/core/issues/260)

Sample-mail desktop verification for candidate `5a482bab9ef120b5f411c96be19e7107d2b882d6`, against core `d373db15da08f28b52a41b9d04fe4eb2a7dbce20` before the change. All four macOS and Windows builds use desktop revision `7ea0aa49e442c5ae7cb6ffd9528be38f7ab00b9e`.

Each run uses a fresh isolated home, in-memory secrets and a loopback TLS IMAP fixture supporting the Gmail label commands. Its dummy mailbox contains four fictional messages. An unrelated body fetch is delayed (15 seconds on macOS, 20 seconds on Windows) so the desktop is still downloading mail during the separate IMAP client’s archive and the desktop’s normal Refresh. The server independently confirms removal of the Inbox label, then the desktop checks its list. The progress percentage differs between Windows runs because background downloads have asynchronous timing.

| Scenario | Before | After |
| --- | --- | --- |
| Initial Inbox | 3 messages | 3 messages |
| Archive from another IMAP client, then Refresh | Target stays in Inbox | Target leaves Inbox; other 2 remain |
| Done view | — | Target present |
| Restore target with a new Inbox UID | — | Target returns |
| Archive restored target again | — | Target disappears |

## macOS visual evidence

- [Side-by-side screenshot](screenshots/before-after.png) and [video](videos/before-after.mp4)
- [Original before](screenshots/before-refresh.png), [original after](screenshots/after-refresh.png), [Done](screenshots/after-done.png), [restored](screenshots/after-restored.png), [repeat archive](screenshots/after-repeat-archive.png)
- [Test transcript](verification/dummy-account-results.txt), [server events](verification/server-events.jsonl), [core regression and suite results](verification/core-tests.txt)

The video consists of real window-only captures at 3 frames/sec, with the empty reader cropped and explanatory captions added. The original window screenshots remain unmodified. The local fixture reproduces the IMAP protocol behavior using a second IMAP client.

## Windows 11 visual evidence

The same scenario ran in native Nimbra Windows builds on GitHub-hosted Windows runners. Both baseline reproduction and candidate verification passed. Screenshots and videos use captured foreground app pixels; the narrow desktop border is cropped from individual captures, and the empty reader is cropped in the labelled comparison.

- [Side-by-side screenshot](screenshots/windows/before-after.png) and [video](videos/windows/before-after.mp4)
- [Before](screenshots/windows/before-after-refresh.png), [after](screenshots/windows/after-after-refresh.png), [Done](screenshots/windows/after-done.png), [restored](screenshots/windows/after-restored.png), [repeat archive](screenshots/windows/after-repeat-archive.png)
- Full window recordings [before](videos/windows/before.mp4) and [after](videos/windows/after.mp4)
- [Before transcript](verification/windows/before-scenario.txt), [after transcript](verification/windows/after-scenario.txt), [suite results](verification/windows/test-results.txt)

[Windows visual CI](https://github.com/jab098/nimbra-core/actions/runs/50480208765) · [Windows core suite](https://github.com/jab098/nimbra-core/actions/runs/50480253432) · [Windows desktop suite step](https://github.com/jab098/nimbra-core/actions/runs/50478114304/job/155754008884)

The desktop suite passed before an independent test-certificate setup failure in the same earlier job. The final visual run corrected that setup and passed both variants. The core suite checkout was configured to preserve original line endings and passed. No personal mail, accounts or credentials were used.

The separate desktop idea about automatic sync visibility is [discussion #874](https://github.com/nimbra-mail/desktop/discussions/874). The [existing manual Refresh indicator screenshot](screenshots/existing-refresh-animation.png) and [recording](videos/existing-refresh-animation.mp4) illustrate existing app components for that discussion.
