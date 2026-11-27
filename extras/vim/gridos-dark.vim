" GRID OS Material You (Dark) Colorscheme for Vim / Neovim
set background=dark
hi clear
if exists("syntax_on")
  syntax reset
endif
let g:colors_name = "gridos-dark"

if has("termguicolors")
  set termguicolors
endif

hi Normal       guifg=#e8eaed      guibg=#202124      ctermfg=254 ctermbg=235
hi CursorLine   guibg=#292a2d                      ctermbg=236 cterm=NONE
hi CursorLineNr guifg=#8ab4f8  guibg=#292a2d gui=bold ctermfg=111
hi LineNr       guifg=#80868b  guibg=#1b1c1f  ctermfg=244
hi SignColumn   guifg=#80868b  guibg=#1b1c1f
hi Visual       guifg=#c2e7ff guibg=#004a77
hi Search       guifg=#202124 guibg=#8ab4f8
hi IncSearch    guifg=#202124 guibg=#aecbfa gui=bold
hi StatusLine   guifg=#e8eaed      guibg=#282a2e     gui=bold
hi StatusLineNC guifg=#9aa0a6   guibg=#1b1c1f
hi VertSplit    guifg=#303134 guibg=#202124
hi Pmenu        guifg=#e8eaed      guibg=#292a2d
hi PmenuSel     guifg=#c2e7ff guibg=#004a77 gui=bold
hi PmenuSbar    guibg=#1b1c1f
hi PmenuThumb   guibg=#3c4043
hi MatchParen   guifg=#c2e7ff guibg=#004a77 gui=bold

hi Comment      guifg=#80868b  gui=italic           ctermfg=245
hi Constant     guifg=#fdd663                          ctermfg=221
hi String       guifg=#81c995                          ctermfg=114
hi Character    guifg=#81c995                          ctermfg=114
hi Number       guifg=#fdd663                          ctermfg=221
hi Boolean      guifg=#fdd663     gui=bold             ctermfg=221
hi Identifier   guifg=#e8eaed                           ctermfg=254
hi Function     guifg=#8ab4f8                       ctermfg=111
hi Statement    guifg=#c58af9      gui=bold             ctermfg=177
hi Keyword      guifg=#c58af9      gui=bold             ctermfg=177
hi PreProc      guifg=#f28b82                          ctermfg=210
hi Type         guifg=#78d9ec                         ctermfg=117
hi Special      guifg=#f28b82                          ctermfg=210
hi Error        guifg=#f28b82     guibg=#292a2d gui=bold
hi Todo         guifg=#202124 guibg=#fdd663  gui=bold
hi DiffAdd      guifg=#81c995      guibg=#292a2d
hi DiffChange   guifg=#fdd663    guibg=#292a2d
hi DiffDelete   guifg=#f28b82     guibg=#292a2d
