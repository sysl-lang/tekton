// A front for a clock or a gauge: ripples run out from its middle and die away at the frame, with an opening for what is
// behind it. How far each corner goes and which faces are taken away is worked out here, by the numbers of the corners.
val ripple = param("ripple", 5, { min: 0, max: 6, step: 0.5, label: "Height of the ripples" })
val apart = param("apart", 24, { min: 24, max: 40, step: 1, label: "From crest to crest" })
val opening = param("opening", 60, { min: 20, max: 100, step: 10, label: "Width of the opening" })
val thick = param("thick", 2.4, { min: 1.2, max: 3, step: 0.2, label: "Thickness" })

val wide = 160
val high = 100

// The top of a block in many small faces, 32 along each side.
val block = surface(box(wide, high, 10)).finer(4, { sharp: 40 }).finer(1, { sharp: 40 })
val tops = filter(array(0..<block.corners), i -> block.corner(i).z > 9.9)
val sheet = block.only(block.area(tops)).at(0, 0, -10)

// What is in the opening goes, and a face is in it where all its corners are.
val hidden = filter(tops, i -> abs(sheet.corner(i).x) < opening / 2 + 0.01 && abs(sheet.corner(i).y) < high / 8 + 0.01)
val open = sheet.without(sheet.area(hidden))

// Every corner goes up by the ripple where it is.
height(p) =
    val out = sqrt(p.x * p.x + p.y * p.y)
    val calm = (1 - pow(2 * p.x / wide, 4)) * (1 - pow(2 * p.y / high, 4))

    ripple / 2 * calm * (1 - cos(2 * PI * out / apart))

val moves = table(map(tops, i -> [i, 0, 0, height(open.corner(i))]))
val rippled = open.shifted(moves).finer(1)

show(rippled.cover(rippled.area(), { thick: thick }).solid({ smooth: true }).colored("#3f8f8a"))
