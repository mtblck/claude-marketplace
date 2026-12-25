# Profile: browser extension

Manifest V3 (Chrome, Edge, Firefox). Read with the general rules in
`../checklist.md` and, for the popup or options UI, the web-app profile.

- **Least permission.** Every entry in `permissions` and `host_permissions` is used;
  prefer `activeTab` and optional permissions to `<all_urls>`. A new permission is a
  🟡 finding unless the PR says why (it changes the install warning users see).
- **Thin content scripts.** Content scripts read and change the page and pass
  messages; logic lives in the service worker or shared modules. They don't trust
  the page: data from the DOM or `postMessage` is untrusted input.
- **Stateless service worker.** MV3 workers are killed when idle: no state kept in
  module variables between events. Persist in `chrome.storage`; register listeners
  at the top level, synchronously.
- **One message protocol.** Message types and payloads are defined once (a typed
  union) and shared by sender and receiver; every handler checks `sender`.
- **No remote code.** No `eval`, remote scripts or `innerHTML` with page data; CSP
  stays the default or stricter.
- **Storage.** `storage.sync` only for small settings; data has a schema version
  and a migration on update (`runtime.onInstalled`).
- **Store listing.** The privacy disclosure and permission justifications match
  what the code does.
