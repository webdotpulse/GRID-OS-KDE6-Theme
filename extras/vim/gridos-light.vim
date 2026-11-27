" GRID OS Material You (Light) Colorscheme for Vim / Neovim
set background=light
hi clear
if exists("syntax_on")
  syntax reset
endif
let g:colors_name = "gridos-light"

if has("termguicolors")
  set termguicolors
endif

hi Normal       guifg=#202124      guibg=#ffffff      ctermfg=254 ctermbg=235
hi CursorLine   guibg=#f8f9fa                      ctermbg=236 cterm=NONE
hi CursorLineNr guifg=#1a73e8  guibg=#f8f9fa gui=bold ctermfg=111
hi LineNr       guifg=#80868b  guibg=#f1f3f4  ctermfg=244
hi SignColumn   guifg=#80868b  guibg=#f1f3f4
hi Visual       guifg=#041e49 guibg=#d3e3fd
hi Search       guifg=#ffffff guibg=#1a73e8
hi IncSearch    guifg=#ffffff guibg=#1765cc gui=bold
hi StatusLine   guifg=#202124      guibg=#edf2fa     gui=bold
hi StatusLineNC guifg=#5f6368   guibg=#f1f3f4
hi VertSplit    guifg=#e8eaed guibg=#ffffff
hi Pmenu        guifg=#202124      guibg=#f8f9fa
hi PmenuSel     guifg=#041e49 guibg=#d3e3fd gui=bold
hi PmenuSbar    guibg=#f1f3f4
hi PmenuThumb   guibg=#dadce0
hi MatchParen   guifg=#041e49 guibg=#d3e3fd gui=bold

hi Comment      guifg=#80868b  gui=italic           ctermfg=245
hi Constant     guifg=#c26401                          ctermfg=221
hi String       guifg=#1e8e3e                          ctermfg=114
hi Character    guifg=#1e8e3e                          ctermfg=114
hi Number       guifg=#c26401                          ctermfg=221
hi Boolean      guifg=#c26401     gui=bold             ctermfg=221
hi Identifier   guifg=#202124                           ctermfg=254
hi Function     guifg=#1a73e8                       ctermfg=111
hi Statement    guifg=#7b4ce2      gui=bold             ctermfg=177
hi Keyword      guifg=#7b4ce2      gui=bold             ctermfg=177
hi PreProc      guifg=#d93025                          ctermfg=210
hi Type         guifg=#007b83                         ctermfg=117
hi Special      guifg=#d93025                          ctermfg=210
hi Error        guifg=#d93025     guibg=#f8f9fa gui=bold
hi Todo         guifg=#ffffff guibg=#c26401  gui=bold
hi DiffAdd      guifg=#1e8e3e      guibg=#f8f9fa
hi DiffChange   guifg=#c26401    guibg=#f8f9fa
hi DiffDelete   guifg=#d93025     guibg=#f8f9fa
