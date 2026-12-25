-- Two things every page needs:
-- 1. The documents of docs/ repeat their title as the first heading, which GitHub needs and Quarto prints twice.
-- 2. Each usage page links to itself in the other language: "en/" plus the same path.
local function counterpart()
  local page = pandoc.path.make_relative(quarto.doc.input_file, quarto.project.directory):gsub("\\", "/")
  if not page:match("%.qmd$") then
    return nil
  end
  local spanish = page:match("^en/(.*)")
  local up = ("../"):rep(select(2, page:gsub("/", "")))
  if spanish then
    return up .. spanish, "es", "Español"
  end
  return up .. "en/" .. page, "en", "English"
end

function Pandoc(doc)
  local first = doc.blocks[1]
  if doc.meta.title and first and first.t == "Header" and first.level == 1 then
    doc.blocks:remove(1)
  end
  local target, lang, name = counterpart()
  if target then
    local link = pandoc.Link(name, target, "", { lang = lang, hreflang = lang, rel = "alternate" })
    doc.blocks:insert(1, pandoc.Div(pandoc.Plain(link), { class = "language-switch" }))
  end
  return doc
end
