# Privacy checklist

Shared by the `privacy` audit and the `review` skill's privacy angle. Security asks
"can an attacker get at the data?"; privacy asks "should we have it, who else gets
it, and did we tell the user the truth?". Work from the data, not down the list.

## Data inventory

- What personal data the change collects, derives or stores: account details,
  email, names, IP addresses, device and browser identifiers, location, uploaded
  files and images (and their EXIF: GPS, camera, timestamps), content the user
  types, payment details, usage events.
- Where each piece goes: kept in the browser only, sent to our server, stored in
  the database or storage, sent to a third party, written to logs.
- Many of these apps process files in the browser and say so. Any change that
  sends user content (an image, a document, text) off the device is the most
  important thing to check: 🔴 if the privacy page or UI says it stays local.

## Minimisation and purpose

- Collect only what the feature needs. A new column, event property or form field
  that nothing uses is a finding.
- Precise data where coarse would do (exact location, full birth date, full IP in
  analytics) is a 🟡 finding.
- Uploaded images: strip EXIF metadata before storing or sharing them, unless the
  feature needs it.

## Third parties

- Every new request to another origin from the browser leaks the visitor's IP and
  the page URL: fonts, CDNs, analytics, embeds, error trackers, maps, avatars
  (Gravatar sends an email hash). Self-host where practical; list the rest on the
  privacy page.
- Each third party that receives user data (LLM APIs, email, payments, analytics,
  error tracking) is on the privacy page with what it gets. LLM calls: say whether
  the provider may train on or keep the content, and send only what the prompt needs.
- New SDKs: what they collect by default (session replay, autocapture, device
  fingerprinting), and whether that is turned off.

## Tracking and consent

- Analytics: prefer cookieless, aggregate analytics. Cookies or identifiers that
  aren't strictly necessary need consent where the audience is in the EU or UK
  (ePrivacy/GDPR); a banner that sets them before the user chooses is a finding.
- An opt-out switches off every counter and tracker, not just one of them.
- `sessionStorage` and `localStorage` flags set by analytics count as storage, like
  cookies do: disclose them.
- A same-origin path can relay to another host (rewrites in `vercel.json`, a proxy route),
  so `connect-src 'self'` alone doesn't prove that data stays put.
- When checking in a browser, remember that analytics often turn themselves off on
  localhost and under automation. Map the production host name to the local server and
  hide the automation flag, or a clean result proves nothing.
- No user identifiers, emails or free text in analytics event properties or URLs.
- URLs and query strings don't carry personal data or tokens (they end up in logs,
  history and `Referer` headers); `Referrer-Policy` is `strict-origin-when-cross-origin`
  or stricter.

## Logs, errors and debugging

- Logs and error reports (`console.log` in server code, Sentry, Vercel logs) don't
  contain passwords, tokens, emails, uploaded content or full request bodies.
- Error trackers scrub PII and don't record sessions without consent.
- Debug endpoints and verbose errors are off in production.

## Storage, retention and deletion

- Data in `localStorage`, IndexedDB, cookies or caches has a reason and a way to
  clear it ("Start over" really clears it). Sensitive data isn't kept in
  `localStorage` where any script on the origin can read it.
- Server-side data has a retention rule: uploads, logs and temporary files are
  deleted when no longer needed (a storage lifecycle rule, a cron job).
- Data left from a retired feature or a closed beta has an end date.
- Users can delete their account and data, and export it, where the app has
  accounts. Deletion reaches backups, storage objects and third parties, or the
  privacy page says when it doesn't.

## Telling the truth

- The privacy page, store listings (Chrome Web Store, App Store privacy labels),
  onboarding copy and README claims ("nothing leaves your device", "no tracking")
  still match the code after the change, the summary at the top included. A false claim
  is 🔴 when personal data or user content goes somewhere people were told it wouldn't, and
  🟡 when little is at stake (an incomplete list, an anonymous count that isn't mentioned).
- Children: if the app could reasonably be used by under-13s (or under-16s in the
  EU), flag data collection to Matt rather than guess.
- Email: marketing email needs opt-in and an unsubscribe; transactional email
  carries only what the transaction needs.

## How to grade

- 🔴 user content or personal data sent somewhere the user was told it wouldn't go;
  user content sent to a third party the privacy page doesn't mention;
  secrets or personal data in logs or URLs; tracking before consent where consent
  is required; a false claim about where personal data or user content goes.
- 🟡 a new third party or SDK that gets no user content and isn't on the privacy page; data collected with no use;
  no way to clear or delete new stored data; EXIF kept on shared uploads.
- 🔵 coarser data would do; a self-hosting opportunity; clearer disclosure copy.
