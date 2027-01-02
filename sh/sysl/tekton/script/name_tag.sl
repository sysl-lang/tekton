// A tag for a key or a box. Its name stands up from it, and a smaller line below is cut into it. Write your own words here.
val name = "WORKSHOP"
val note = "shelf 3 & 4"

val wide = param("wide", 66, { min: 40, max: 120, step: 1, label: "Length" })
val thick = param("thick", 2.4, { min: 1.6, max: 5, step: 0.2, label: "Thickness" })
val size = param("size", 7, { min: 4, max: 10, step: 0.5, label: "Height of the capitals" })
val raised = param("raised", 0.8, { min: 0.4, max: 2, step: 0.2, label: "How high the name stands" })
val cut = param("cut", 0.6, { min: 0.2, max: 1, step: 0.2, label: "How deep the line below goes" })

val tall = 26
val x = wide / 2
val y = tall / 2
val plate = outline([[-x, -y, 5], [x, -y, 5], [x, y, 5], [-x, y, 5]]) - circle(5).at(6 - x, 0)

// Both stand about the middle of what the hole leaves, and their feet are where y is 1 and -8.
val middle = 4
val above = lettering(name, { size: size, align: "middle" }).pulled_up(raised + 1).at(middle, 1, thick - 1)
val below = lettering(note, { size: size * 0.6, align: "middle", spacing: 1.05 }).pulled_up(cut + 1).at(middle, -8, thick - cut)

show((plate.pulled_up(thick) + above - below).colored("#e0a030"))
