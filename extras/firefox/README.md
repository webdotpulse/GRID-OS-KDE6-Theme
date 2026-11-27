# GRID OS Material You for Firefox

Matches Firefox's tabs, pill address bar, toolbar buttons, and popup menus to **GRID OS KDE 6 Theme** (auto-adapting to Light & Dark mode).

## Installation

1. Open `about:config` in Firefox and set:
   ```
   toolkit.legacyUserProfileCustomizations.stylesheets = true
   ```
2. Find your profile directory in `about:profiles` (usually `~/.mozilla/firefox/<profile>.default-release/`).
3. Copy `userChrome.css` into `<profile>/chrome/userChrome.css`:
   ```bash
   mkdir -p ~/.mozilla/firefox/*.default-release/chrome
   cp extras/firefox/userChrome.css ~/.mozilla/firefox/*.default-release/chrome/
   ```
4. Restart Firefox.
