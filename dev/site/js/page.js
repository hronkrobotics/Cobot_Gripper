// Front page: films, the row of clips and the 3D view.
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches

// A film plays while it is on the screen. Films that the reader stopped stay stopped, and nothing starts by itself for people who asked for less motion.
// The bar of the player shows only while someone points at the film.
const stopped = new WeakSet(), ours = new WeakSet()
const pause = film => { if (!film.paused) { ours.add(film); film.pause() } }
const watch = new IntersectionObserver(entries => {
  for (const { target: film, isIntersecting } of entries) isIntersecting && !stopped.has(film) ? film.play().catch(() => {}) : pause(film)
}, { threshold: 0.25 })
for (const film of document.querySelectorAll("video")) {
  if (calm) stopped.add(film)
  film.addEventListener("pause", () => { if (!ours.delete(film)) stopped.add(film) })
  film.addEventListener("play", () => stopped.delete(film))
  if (film.controls && !calm) {
    film.controls = false
    film.tabIndex = 0
    for (const e of ["pointerenter", "focus"]) film.addEventListener(e, () => { film.controls = true })
    for (const e of ["pointerleave", "blur"]) film.addEventListener(e, () => { film.controls = false })
  }
  watch.observe(film)
}

// The row of clips moves on by itself, waits while you point at it, and has a button that stops it.
const strip = document.querySelector(".strip"), clips = [...strip.querySelectorAll("video")], stop = document.querySelector(".strip-stop")
let on = !calm
const show = () => { stop.textContent = on ? "Pause" : "Play" }
stop.addEventListener("click", () => {
  on = !on
  for (const film of clips) { on ? stopped.delete(film) : stopped.add(film); on ? film.play().catch(() => {}) : pause(film) }
  show()
})
setInterval(() => {
  if (!on || document.hidden || strip.matches(":hover, :focus-within")) return
  const end = strip.scrollLeft + strip.clientWidth > strip.scrollWidth - 8
  strip.scrollTo({ left: end ? 0 : strip.scrollLeft + clips[0].clientWidth, behavior: "smooth" })
}, 4000)
stop.hidden = false
show()

// The 3D view loads when it comes near the screen, so the top of the page is fast.
const stage = document.querySelector("#exploded")
new IntersectionObserver((entries, near) => {
  if (!entries.some(e => e.isIntersecting)) return
  near.disconnect()
  import("./exploded.js").then(({ mountExploded }) => mountExploded(stage, { hand: "link" })).catch(error => console.warn("3D view off:", error))
}, { rootMargin: "600px" }).observe(stage)
