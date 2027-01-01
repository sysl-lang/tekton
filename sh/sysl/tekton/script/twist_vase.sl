// A vase that is one mesh in three other forms, with a slider for how much of each.
val belly = param("belly", 0.7, { min: -0.5, max: 1.5, step: 0.05, label: "Belly" })
val twist = param("twist", 1, { min: -2, max: 2, step: 0.05, label: "Twist" })
val lip = param("lip", 0.6, { min: 0, max: 1.5, step: 0.05, label: "Lip" })

val rings = 12
val step = 12
val height = rings * step

// The base: a straight prism of twelve rings, one pulled out of the other, so that each has corners of its own.
var base = polygon_prism(60, step, { sides: 16 })

for i in 1..<rings do base = base.extruded("faces up", step)

ring(i) = s"corners in -99,-99,${i * step - 1} to 99,99,${i * step + 1}"

// The same mesh with its rings wider in the middle, turned further the higher they are, and wide at the top.
var round = base
var turned = base

for i in 1..rings
    val wide = 1 + 0.6 * sin(PI * i / rings)

    if i < rings then round = round.stretched(ring(i), wide, wide, 1)
    turned = turned.turned(ring(i), 0, 0, 60 * i / rings)

val open = base.stretched(ring(rings), 1.4, 1.4, 1).stretched(ring(rings - 1), 1.15, 1.15, 1)

val vase = forms(base, { belly: round, twist: turned, lip: open })

print(vase)

// What a blend answers is a solid like any other: a smaller one of the same is its inside.
val body = vase.blend({ belly, twist, lip })

show((body - body.scaled(0.92, 0.92, 1).at(0, 0, 4)).colored("#4f8f8b"))
