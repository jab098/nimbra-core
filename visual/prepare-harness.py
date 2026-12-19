from pathlib import Path
root = Path(__file__).resolve().parent
for variant in ('core',):
    p = root / variant / 'crates/nimbra-core/src/servers.rs'
    s = p.read_text()
    old = '    pub fn is_gmail(&self) -> bool {\n'
    assert s.count(old) == 1
    p.write_text(s.replace(old, old + '''        // Local-only issue 260 protocol fixture (never included in the contribution).
        if self.imap.host == "127.0.0.1" && self.imap.port == 19994
            && self.smtp.host == "127.0.0.1" && self.smtp.port == 19994
            && self.username == "qa@example.com"
        {
            return true;
        }
'''))
d = root / 'desktop'
p = d / 'Cargo.toml'; s = p.read_text(); old = 'nimbra-core = { git = "https://github.com/nimbra-mail/core", tag = "v0.1.100" }'; assert s.count(old) == 1; p.write_text(s.replace(old, old[:-2] + ', features = ["test-support"] }'))
p = d / 'src/main.rs'; s = p.read_text(); old = 'fn main() {\n'; assert s.count(old) == 1
s = s.replace(old, old + '''    // The visual harness is a separate executable with a fresh home and memory-only secrets.
    if std::env::var_os("NIMBRA_260_HARNESS").is_some() {
        assert!(std::env::var("HOME").unwrap().contains("core-260-ui/home-"));
        nimbra_core::testing::keychain_in_memory();
    }
''')
old = '    folders::install();\n'; assert s.count(old) == 1
s = s.replace(old, old + '''    if std::env::var_os("NIMBRA_260_HARNESS").is_some() {
        use crate::servers::{Security, Server, Servers};
        let email = "qa@example.com";
        let id = crate::mail::new_account_id().expect("dummy account id");
        let server = Server::new("127.0.0.1", 19994, Security::Tls);
        let mut prefs = crate::settings::Settings::default();
        prefs.auto_update = false;
        prefs.usage_counts = false;
        prefs.welcomed = true;
        prefs.notify_sound = false;
        prefs.dock_badge = false;
        prefs.notification_pictures = false;
        prefs.check_every = 300;
        prefs.active = id.clone();
        prefs.accounts.push(crate::settings::AccountRef {
            id: id.clone(), email: email.into(), name: "QA Mailbox".into(),
            nickname: "QA test mailbox".into(), color: None, shared_mailboxes: Vec::new(),
            servers: Some(Servers { username: email.into(), imap: server.clone(), smtp: server }),
            oauth: None, aliases: Vec::new(), jmap: None, own: Default::default(),
        });
        crate::settings::save(&prefs).expect("dummy settings");
        crate::settings::flush();
        crate::servers::store_password(&id, "dummy-local-fixture-password").expect("memory-only dummy password");
        eprintln!("issue260: local dummy mailbox configured");
    }
''')
p.write_text(s)
p = d / 'src/app.rs'; s = p.read_text()
s = s.replace('let picture_lookup: Arc<dyn pictures::Lookup> = if demo {','let picture_lookup: Arc<dyn pictures::Lookup> = if demo || std::env::var_os("NIMBRA_260_HARNESS").is_some() {')
s = s.replace('apple: if demo {','apple: if demo || std::env::var_os("NIMBRA_260_HARNESS").is_some() {')
# The harness runs the real Refresh command on demand, and logs the visible rows for verification.
key = '        // NIMBRA_SEARCH=<query> starts with that search already run.'
assert s.count(key) == 1
s = s.replace(key, '''        if let Some(control) = std::env::var_os("NIMBRA_260_CONTROL") {
            let control = std::path::PathBuf::from(control);
            cx.spawn(async move |this, cx| {
                let mut last = String::new();
                loop {
                    cx.background_executor().timer(std::time::Duration::from_millis(250)).await;
                    let command = std::fs::read_to_string(&control).unwrap_or_default();
                    if command == last { continue; }
                    last = command.clone();
                    if this.update(cx, |this, cx| {
                        if command.starts_with("refresh") { this.reload(cx); }
                        if command.starts_with("done") { this.select_mailbox(View::Done, cx); }
                        if command.starts_with("inbox") { this.select_mailbox(View::Inbox, cx); }
                        if command.starts_with("snapshot") {
                            eprintln!("issue260: view={:?}, rows={:?}", this.mailbox,
                                this.visible().iter().filter_map(|index| this.mails.get(*index)).map(|mail| mail.row.subject.as_str()).collect::<Vec<_>>());
                        }
                    }).is_err() { break; }
                }
            }).detach();
        }
''' + key)
# In the actual type, verify access to the subject below, before building.
p.write_text(s)
p=d/'src/apple_contacts.rs'; s=p.read_text(); s=s.replace('if self.is_demo() {\n            return;\n        }\n        let step = self.apple.launch();','if self.is_demo() || std::env::var_os("NIMBRA_260_HARNESS").is_some() {\n            return;\n        }\n        let step = self.apple.launch();'); s=s.replace('if self.is_demo() || !self.apple.on {\n            return;','if self.is_demo() || !self.apple.on || std::env::var_os("NIMBRA_260_HARNESS").is_some() {\n            return;'); p.write_text(s)
