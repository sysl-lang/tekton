// A rib for the wing of a model aeroplane. Its outline is a file of points that stands beside this script, drawn for a
// length of 1, so another wing needs only another file.
val chord = param("chord", 150, { min: 80, max: 250, step: 1, label: "Front to back" })
val thick = param("thick", 4, { min: 1, max: 10, step: 0.5, label: "Thickness" })
val spar = param("spar", 6, { min: 2, max: 7, step: 0.1, label: "Spar" })

val points = table("wing_rib.csv")
val section = outline(map(array(0..<points.rows), i -> [points.at(i, "x") * chord, points.at(i, "y") * chord]))

// The points below are at the same places as those above, the other way round. The spar goes half way between two of them,
// where the wing is thickest.
val above = points.row(11)
val below = points.row(points.rows - 1 - 11)
val hole = circle(spar).at(above[0] * chord, (above[1] + below[1]) / 2 * chord)

show((section - hole).at(-chord / 2, 0).pulled_up(thick))
