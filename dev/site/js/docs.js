// The docs pages are finished HTML, made by dev/site/build.py. This only adds comfort.

// Old style addresses, docs.html?page=safety
const page = new URLSearchParams(location.search).get("page")
if (page && /^[a-z0-9-]+$/.test(page)) {
  const link = [...document.querySelectorAll("#docs-nav a")].find(a => a.getAttribute("href").split("?")[0].endsWith(`${page}.html`))
  if (link) location.replace(link.href + location.hash)
}

// On a phone the menu starts closed, so that the text comes first.
const menu = document.querySelector(".docs-menu")
const narrow = matchMedia("(max-width: 860px)")
const fold = () => { menu.open = !narrow.matches }
fold()
narrow.addEventListener("change", fold)

// A link to a place inside a folded part opens it.
function unfold() {
  const target = document.getElementById(decodeURIComponent(location.hash.slice(1)))
  const details = target?.closest("details")
  if (details && !details.open) {
    details.open = true
    target.scrollIntoView()
  }
}
unfold()
addEventListener("hashchange", unfold)

// Mark the part of the page you are reading.
const links = new Map([...document.querySelectorAll("#docs-toc a")].map(a => [decodeURIComponent(a.hash.slice(1)), a]))
const heads = [...links.keys()].map(id => document.getElementById(id)).filter(Boolean)
let queued = false
function mark() {
  queued = false
  const now = heads.filter(h => h.getBoundingClientRect().top < 120).pop() ?? heads[0]
  for (const [id, a] of links) a.toggleAttribute("data-now", id === now?.id)
}
if (heads.length) {
  addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(mark) } }, { passive: true })
  mark()
}

// Bring the current page into view in a long menu.
document.querySelector('#docs-nav a[aria-current="page"]')?.scrollIntoView({ block: "nearest" })
scrollTo({ top: location.hash ? scrollY : 0 })
