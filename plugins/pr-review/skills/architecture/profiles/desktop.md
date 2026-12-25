# Profile: desktop app (Tauri or Electron)

Read with the general rules in `../checklist.md`, and the web-app profile for the
UI.

- **A narrow bridge.** The commands the UI can call (`#[tauri::command]`, Electron
  `ipcMain` handlers via a `contextBridge` preload) are few, typed and validate
  their arguments. The UI never gets raw filesystem, shell or process access.
- **Capabilities.** Tauri capabilities and scopes allow only the paths and APIs the
  app uses; Electron has `contextIsolation` on, `nodeIntegration` off and
  `sandbox` on. Widening either is 🔴 without a reason in the PR.
- **Native code is layered.** Rust or Node main-process code is split into
  modules (commands, services, platform), not one `main.rs` / `main.js`; long-running
  work is async or on a thread, never blocking the event loop or main thread.
- **Updates and signing.** The updater checks signatures; release config doesn't
  carry secrets.
- **Paths are portable.** Use the platform's app-data and config directories; no
  hard-coded `/Users/...` or `C:\...`.
