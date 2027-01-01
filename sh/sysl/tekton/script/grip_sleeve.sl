// A screwdriver with a soft sleeve to slide over its handle. The sleeve is a cover over part of the handle's own surface, so it
// follows the waist and the swell whatever they are, and a window in it leaves room for a name on the handle.
val thick = param("thick", 2, { min: 0.8, max: 4, step: 0.1, label: "Thickness of the sleeve" })
val long = param("long", 62, { min: 30, max: 76, step: 1, label: "Length of the sleeve" })
val window = param("window", 26, { min: 0, max: 40, step: 1, label: "Length of the window" })

val high = 100
val steps = 100

// Half of the handle cut through: in at the bottom, up the side with its waist near the top, and in again round the shoulder.
side(t) = 13 + 2 * sin(PI * (2 * t - 0.1)) - 2 * t
rounded(t) =
    val left = 1 - min(1, 10 * min(t, 1 - t))

    sqrt(1 - left * left)

val outer = map(array(0..steps), i -> [max(0.01, side(i / steps) * (0.55 + 0.45 * rounded(i / steps))), high * i / steps])
val handle = outline([[0, 0], ...outer, [0, high]]).spun({ sides: 128 })

// What is covered is a band round the middle, less the window. Each fades, and the edge of the cover runs where an area is at
// one half, which is half of the fade outside the shape: so it runs smoothly between the corners.
val drawn = surface(handle)
val extent = drawn.box()
val band = drawn.inside({ min: [extent.min.x, extent.min.y, (high - long) / 2 + 1], max: [extent.max.x, extent.max.y, (high + long) / 2 - 1] }, { fade: 2 })
val reach = max(0, window - 12) / 2
val opening = drawn.along([0, extent.min.y, high / 2 - reach], [0, extent.min.y, high / 2 + reach], 5, { fade: 2 })
val sleeve = drawn.cover(if window > 0 then band - opening else band, { thick: thick, gap: 0.2 })

// The shaft is ground flat on two sides at its tip.
val ground = box(8, 8, 14).at(0, 4.6, high + 75)
val shaft = cylinder(6, 90).at(0, 0, high - 5) - ground - ground.turned(0, 0, 180)

show((handle + shaft).colored("#3b4148"))
show(sleeve.solid().colored("#e8862e"))
