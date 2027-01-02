// What a part needs around metric screws: a hole with room for a flat head, and a post that a screw bites into. A script
// imports what it wants of this, and nothing here is shown by itself.

// How wide each screw's clear hole, its head and the hole its thread bites into are.
val widths = {
    "M2": { clear: 2.4, head: 4.4, bite: 1.6 },
    "M2.5": { clear: 2.9, head: 5.5, bite: 2.1 },
    "M3": { clear: 3.4, head: 6.5, bite: 2.5 },
    "M4": { clear: 4.5, head: 8.5, bite: 3.3 }
}

export val sizes = keys(widths)

// To cut out of a part: the top of the head is at the origin, and the screw goes `length` down.
export countersunk(size, length) =
    val w = widths[size]

    cylinder(w.clear, length).at(0, 0, -length) + cone(w.head, w.head / 2).turned(180, 0, 0)

// To add to a part: it stands on the origin.
export post(size, height) =
    val w = widths[size]

    cylinder(w.bite * 2.4, height) - cylinder(w.bite, height * 2)
