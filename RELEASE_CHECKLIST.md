# Conclave Version 1.0 Release Checklist

Before cutting a new release of Conclave, the Release Manager must ensure all of the following checks have been manually or automatically verified.

## 1. Security & Privacy ✅
- [ ] Verify that no `print()` statements leak the Chain of Thought to the standard output in production.
- [ ] Verify the `telemetry_enabled` setting strictly defaults to `false`.
- [ ] Confirm that `desktop/crashReporter.js` only logs to local `AppData` and does not transmit HTTP requests.
- [ ] Check for hardcoded API keys or secrets in the codebase.

## 2. Performance & Hardware ✅
- [ ] Run the Desktop Application on a device with 8GB RAM to ensure Next.js + FastAPI sidecar does not exceed memory limits.
- [ ] Verify that local Ollama models gracefully fall back to cloud providers if VRAM is exhausted.

## 3. Cross-Platform Desktop Check ✅
- [ ] **Windows (.exe)**: Launch the installer on a clean Windows 11 VM. Verify the desktop shortcut is created.
- [ ] **macOS (.dmg)**: Verify the application is properly code-signed with Apple Developer credentials to avoid Gatekeeper blocks.
- [ ] **Linux (.AppImage)**: Execute on Ubuntu 22.04 and ensure the SQLite database mounts correctly.

## 4. Web & Cloud Check ✅
- [ ] Run `docker-compose up` on a clean machine to verify the Kubernetes/Docker images compile successfully.
- [ ] Verify the `ghcr.io` Docker images are public.
- [ ] Deploy the `website/` to Vercel/Netlify and verify no broken links (specifically the Download buttons).

## 5. Cut the Release
- [ ] Update `version` in `frontend/package.json` and `desktop/package.json`.
- [ ] Create a new GitHub Release with the tag `vX.Y.Z`.
- [ ] The GitHub Action (`docker.yml`) will automatically trigger.
- [ ] Manually attach the `.exe`, `.dmg`, and `.AppImage` to the GitHub Release.
