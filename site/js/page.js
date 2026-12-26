// Landing page: copy button, film, exploded view.

for (const button of document.querySelectorAll("[data-copy]")) {
  button.addEventListener("click", async () => {
    const source = document.querySelector(button.dataset.copy)
    let copied = true
    try {
      await navigator.clipboard.writeText(source.innerText)
    } catch {
      // Some browsers refuse the clipboard, so select the text and copy it the old way.
      const range = document.createRange()
      range.selectNodeContents(source)
      getSelection().removeAllRanges()
      getSelection().addRange(range)
      copied = document.execCommand("copy")
    }
    button.textContent = copied ? "Copied" : "Press Ctrl+C"
    setTimeout(() => (button.textContent = "Copy"), 1800)
  })
}

// The films play while they are on the screen, but not by themselves for people who asked for less motion.
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches
const watch = new IntersectionObserver(entries => {
  for (const { target: film, isIntersecting } of entries) {
    if (!isIntersecting) film.pause()
    else if (!film.stopped) film.play().catch(() => {})
  }
}, { threshold: 0.1 })
for (const film of document.querySelectorAll(".demo-frame video")) {
  const toggle = film.parentElement.querySelector(".film-toggle")
  const show = () => { toggle.textContent = film.paused ? "Play" : "Pause" }
  film.stopped = calm
  toggle.hidden = false
  toggle.addEventListener("click", () => {
    film.stopped = !film.paused
    film.paused ? film.play() : film.pause()
  })
  film.addEventListener("play", show)
  film.addEventListener("pause", show)
  if (calm) {
    film.removeAttribute("autoplay")
    film.pause()
  }
  watch.observe(film)
  show()
}

// The 3D view loads when it comes near the screen, so the top of the page is fast.
const stage = document.querySelector("#exploded")
new IntersectionObserver((entries, near) => {
  if (!entries.some(e => e.isIntersecting)) return
  near.disconnect()
  import("./exploded.js")
    .then(({ mountExploded }) => mountExploded(stage, { hand: "link" }))
    .catch(error => {
      console.error(error)
      stage.dataset.failed = ""
    })
}, { rootMargin: "600px" }).observe(stage)
