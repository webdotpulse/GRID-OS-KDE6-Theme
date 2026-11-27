# GRID OS Material You Bash Prompt & LS_COLORS
# Source from ~/.bashrc:
#   [ -f "$HOME/.config/gridos/gridos-bash.sh" ] && source "$HOME/.config/gridos/gridos-bash.sh"

# Material You Truecolor / 256-color LS_COLORS palette
export LS_COLORS="di=1;38;2;138;180;248:ln=38;2;120;217;236:ex=1;38;2;129;201;149:*.tar=38;2;242;139;130:*.gz=38;2;242;139;130:*.zip=38;2;242;139;130:*.xz=38;2;242;139;130:*.zst=38;2;242;139;130:*.deb=38;2;242;139;130:*.png=38;2;197;138;249:*.jpg=38;2;197;138;249:*.jpeg=38;2;197;138;249:*.webp=38;2;197;138;249:*.svg=38;2;197;138;249:*.mp4=38;2;197;138;249:*.mp3=38;2;197;138;249:*.pdf=38;2;253;214;99:*.md=38;2;253;214;99:*.json=38;2;253;214;99:*.py=38;2;129;201;149:*.sh=38;2;129;201;149:*.qml=38;2;120;217;236"

__gridos_git_prompt() {
    local branch
    branch="$(git symbolic-ref --short HEAD 2>/dev/null || git rev-parse --short HEAD 2>/dev/null || true)"
    [[ -z "$branch" ]] && return
    local dirty=""
    if ! git diff --quiet --ignore-submodules HEAD 2>/dev/null; then
        dirty="*"
    fi
    if [[ -n "$dirty" ]]; then
        printf ' \033[38;2;253;214;99m(%s%s)\033[0m' "$branch" "$dirty"
    else
        printf ' \033[38;2;129;201;149m(%s)\033[0m' "$branch"
    fi
}

__gridos_build_prompt() {
    local rc=$?
    local c_reset='\[\033[0m\]'
    local c_blue='\[\033[1;38;2;138;180;248m\]'
    local c_muted='\[\033[38;2;154;160;166m\]'
    local c_coral='\[\033[1;38;2;242;139;130m\]'
    local c_sage='\[\033[1;38;2;129;201;149m\]'

    local err_badge=""
    if [[ $rc -ne 0 ]]; then
        err_badge=" ${c_coral}[${rc}]${c_reset}"
    fi

    local git_part
    git_part="$(__gridos_git_prompt)"

    PS1="${c_blue}\u${c_muted}@\h ${c_blue}\w${c_reset}${git_part}${err_badge}\n${c_sage}❯${c_reset} "
}

if [[ $- == *i* ]]; then
    if [[ -n "${PROMPT_COMMAND:-}" && "$PROMPT_COMMAND" != *"__gridos_build_prompt"* ]]; then
        PROMPT_COMMAND="__gridos_build_prompt; ${PROMPT_COMMAND}"
    else
        PROMPT_COMMAND="__gridos_build_prompt"
    fi
fi
