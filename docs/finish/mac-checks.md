# Mac checks

31 December 2026. macOS 26.7.5 and Safari 27.3.1. All fixture servers listened on loopback.

## 2A · Safari Web Inspector

The debug page came from the chapter’s files and both picker pages came from `labs/devtools-project/`. The CORS, Long Task, storage, Temporal and mixed-content fixtures were rebuilt outside the repository from the [research notes](../expand/research/devtools.md).

| Step | Expected from the brief | Seen in Safari 27.3.1 | Book follow-up |
| --- | --- | --- | --- |
| S1 · Debug console | `TypeError: undefined is not an object (evaluating 'list[i].online')` at `app.js:12:16`, page stays at `loading...` | Same error and page text. The Inspector source link points to `app.js:12:17`. | Preserve the historical recording and add the observed column. |
| S2 · CORS | Page catch `TypeError: Load failed`. Console wording needed. | Catch matched. The fixture server returned 200 with no `Access-Control-Allow-Origin` header. Console: `Origin [requesting origin] is not allowed by Access-Control-Allow-Origin. Status code: 200`, `Fetch API cannot load [fixture URL] due to access control checks.`, and `Failed to load resource: Origin [requesting origin] is not allowed by Access-Control-Allow-Origin. Status code: 200`. | Add the Console wording as a versioned recording. |
| S3 · Long tasks | `no long task reported` | The 80 ms busy-loop fixture showed that line on the page and in the Console. Optional timeline recording NOT RUN. | The observer example still applies. |
| S4 · Storage | `indexedDB pi \| cache cached-app`, database `lab` stores `pi` under `router` | Page output matched. Storage showed `lab` → `devices`, key `router`, value `pi`. The cache body matched on the page. The Service Workers submenu was present. A separate worker inspection and a Cache Storage entry were NOT RUN. Cleanup reported zero registrations. | Keep the page output and add the IndexedDB inspection result. |
| S5 · File picker | Missing `showOpenFilePicker` and a working file-input fallback | Original button logged `Unhandled Promise Rejection: TypeError: window.showOpenFilePicker is not a function. (In 'window.showOpenFilePicker()', 'window.showOpenFilePicker' is undefined)`. The shipped fixed page opened the native file chooser through its hidden input. | Record the chooser opened by the shipped page. |
| S6 · Temporal | Safari 26.6.2 raised `ReferenceError: Can't find variable: Temporal` at line 11, column 21 | `Temporal.Now.plainDateISO()` succeeded and the fixture printed `today 2026-12-31`. A first reconstruction attempt used string concatenation and called `PlainDate.valueOf`, so the fixture was corrected to use a template literal and rerun. | Keep the historical error and record that the API now works in this Safari version. |
| S7 · Mixed content | Compare the HTTP control with a loopback HTTPS page and a host-name HTTPS page | The HTTP control printed `loaded http script`. Both HTTPS cases are NOT RUN pending a visit-only certificate decision. Safari showed a certificate warning. | Keep the HTTPS recordings open. |
| S8 · Responsive Design Mode | The mode opens. Record the viewport and simulator option. | The mode opened with a custom 75 × 75 CSS-pixel viewport at 2× pixel ratio. The `Open with Simulator` control was present. | Record the mode and simulator option. |

## 2B · Set-Cookie workbench

Safari 27.3.1 received the eight exact workbench headers over loopback HTTP in a private window. Storage and a follow-up request to `/account/check` agreed on the retained presets.

| Preset | What the HTTP run showed |
| --- | --- |
| Login session | Absent. This host-only `Secure` cookie was refused over HTTP. |
| Preference | Retained with `SameSite=Lax` and the configured one-year expiry. |
| Tracking ID | Absent. The preset’s domain also differs from the loopback host, so this result cannot isolate the `Secure` attribute. |
| Cross-site widget | Absent. This host-only `Secure` cookie was refused over HTTP. |
| No attributes | Retained as a session cookie with default path `/account` and no stored SameSite attribute. |
| Mistake · None without Secure | Retained as a session cookie. Storage showed a dash in SameSite. This run did not measure cross-site delivery. |
| Mistake · Someone else’s domain | Absent. |
| Mistake · __Host- with Domain | Absent. The loopback run also supplies a mismatched domain and uses HTTP, so it cannot isolate the prefix rule. |

The two host-only Secure presets support the plain-HTTP finding for Safari 27.3.1 as well as the chapter’s older Safari observation. The None-without-Secure result supports separating cookie retention from cross-site delivery. HTTPS is NOT RUN pending a visit-only certificate decision.
