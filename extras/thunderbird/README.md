# GRID OS Material You for Mozilla Thunderbird

Auto-adapts between **GRID OS Material Light** and **Dark** (`prefers-color-scheme`) across Thunderbird's tabs, Spaces bar, folder pane, message list, and `about:` views.

## Installation

1. Copy `userChrome.css` and `userContent.css` into `~/.thunderbird/<profile>/chrome/`.
2. Enable custom stylesheets in `~/.thunderbird/<profile>/user.js`:
   ```js
   user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);
   ```
3. Restart Thunderbird.
