// A handle for a file or a small saw: full in the palm, thinner for the two fingers next to the blade, with a socket for the tang.
val length = param("length", 110, { min: 90, max: 140, step: 1, label: "Length" })
val width = param("width", 32, { min: 26, max: 40, step: 1, label: "Width" })
val tang = param("tang", 6, { min: 3, max: 10, step: 0.5, label: "Hole for the tang" })

// The palm is at the back, where the handle swells, and the fingers close round its flatter front.
val grip = limb([
    { at: [0, 0, 12], width: width, front: width * 0.55, back: width * 0.55 },
    { at: [0, 2, length * 0.35], width: width * 0.95, front: width * 0.5, back: width * 0.75 },
    { at: [0, 2, length * 0.65], width: width * 0.85, front: width * 0.45, back: width * 0.65 },
    { at: [0, 0, length - 10], width: width * 0.7, front: width * 0.38, back: width * 0.4 }
])

// A guard keeps the hand off the blade, and a shallow dip on each side takes the thumb.
val guard = egg(width * 1.25, width * 1.3, 16).at(0, 0, length - 8)
val dip = egg(14, 26, 34).at(width * 0.53, -4, length * 0.72).scooped()

val body = soft([grip, guard, dip, dip.mirrored("x")], { blend: 10 })

// Both ends are cut flat, so that it stands on the plate of a printer.
val flat = box(100, 100, length - 6).at(0, 0, 4)

show((body * flat - cylinder(tang, length * 0.6).at(0, 0, length * 0.45)).at(0, 0, -4).colored("#c8553d"))
