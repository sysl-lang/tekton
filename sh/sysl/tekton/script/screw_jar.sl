// A jar and the lid that screws on it, side by side as they are printed: both stand as they are, and neither needs support.
val wide = param("wide", 44, { min: 20, max: 100, step: 1, label: "Width of the opening" })
val tall = param("tall", 40, { min: 25, max: 150, step: 1, label: "Height inside" })
val wall = param("wall", 2, { min: 1.2, max: 4, step: 0.2, label: "Wall" })
val pitch = param("pitch", 4, { min: 2, max: 6, step: 0.5, label: "Pitch of the thread" })
val turns = param("turns", 2, { min: 1, max: 4, step: 0.5, label: "Turns of the thread" })
val clearance = param("clearance", 0.25, { min: 0, max: 0.5, step: 0.05, label: "Clearance of the thread" })

// The thread is round the neck, and a round one is less deep than 0.3 of its pitch.
val deep = 0.3 * pitch
val across = wide + 2 * (wall + deep)
val outside = across + 2 * (wall + 1)

// The neck is at most half of the jar.
val neck = if turns * pitch < tall / 2 then turns * pitch else tall / 2
val fine = { profile: "round", sides: 96 }

// The neck begins a little under the shoulder the lid comes down on.
val under = 1
val shoulder = wall + tall - neck
val body = cylinder(outside, shoulder, { sides: 96 }).chamfered(0.8)
val jar = body + thread(across, pitch, neck + under, fine).at(0, 0, shoulder - under)

// Under the shoulder the room inside is as wide as the wall leaves it, and it narrows at 45 degrees to the opening.
val room = outside / 2 - wall
val narrow = shoulder - wall
val inside = outline([[0, wall], [room, wall], [room, narrow - (room - wide / 2)], [wide / 2, narrow], [wide / 2, wall + tall + 1], [0, wall + tall + 1]])

show((jar - inside.spun({ sides: 96 })).colored("#3a7bd5"), { name: "jar" })

// The lid stands on its top. Its thread is a little longer than the neck, so that it comes down on the shoulder first.
val top = wall + 0.5
val cap = cylinder(outside, top + neck, { sides: 96 }).chamfered(0.8)
val grip = cylinder(2, top + neck + 2).at(outside / 2 + 0.4, 0, -1).in_ring(30)
val inner = thread(across, pitch, neck + 0.5, { profile: "round", sides: 96, inside: true, clearance: clearance })

show((cap - grip - inner.at(0, 0, top - 0.5)).colored("#e0a030").at(outside + 8, 0), { name: "lid" })
