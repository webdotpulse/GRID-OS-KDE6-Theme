# GRID OS Material You Bash Prompt & `LS_COLORS`

Zero-dependency Material You Bash prompt featuring Grid Blue path highlighting, live Sage/Amber Git branch status, Coral error code badges, and matching `LS_COLORS`.

## Installation

```bash
mkdir -p ~/.config/gridos
cp extras/shell/gridos-bash.sh ~/.config/gridos/
echo '[ -f "$HOME/.config/gridos/gridos-bash.sh" ] && source "$HOME/.config/gridos/gridos-bash.sh"' >> ~/.bashrc
source ~/.bashrc
```
