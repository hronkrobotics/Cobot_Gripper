// The docs pages are finished HTML, made by dev/site/build.py. This only adds comfort.

// Old style addresses, docs.html?page=safety
const page = new URLSearchParams(location.search).get("page")
if (page && /^[a-z0-9-]+$/.test(page)) {
  const link = [...document.querySelectorAll("#docs-nav a")].find(a => a.getAttribute("href").split("?")[0].endsWith(`${page}.html`))
  if (link) location.replace(link.href + location.hash)
}

// On a phone the list of all documents starts closed, so that the text comes first.
const menu = document.querySelector(".docs-menu")
const narrow = matchMedia("(max-width: 48rem)")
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
