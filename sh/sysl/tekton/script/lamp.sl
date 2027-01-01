// A desk lamp with a hose for a neck, set two ways. Its surface is lamp.obj, drawn straight up, and lamp.json has what went with the drawing:
// the joints, each with its name, the one it is on and where it is, and for each of them how much of every corner follows it.
val arch = param("arch", 130, { min: 0, max: 180, step: 5, label: "Arch" })
val sway = param("sway", 70, { min: 0, max: 90, step: 5, label: "Sway" })

val file = parseJSON(text("lamp.json")).value

// The shares are of the corners as they were drawn, so they are given before there are more of those.
val drawn = surface("lamp.obj").shared(file.shares).finer(1, { sharp: 40 })

var lamp = skinned(drawn)
var necks = []

for j in file.joints do
    if j.parent == null then lamp = lamp.fixed(j.name, { at: j.at })
    else
        lamp = lamp.ball(j.name, { on: j.parent, at: j.at, cone: 60, twist: 30 })

        if j.name != "shade" then necks = [...necks, j.name]

val bulb = (cylinder(13, 16) + sphere(26).at(0, 0, 13)).at(0, 0, 340).colored("#ffd76a")

lamp = lamp.carry("bulb", bulb, { on: "shade" })

// The lamp with its neck bent over from the fourth joint on, and to the side and back again all along, by so many degrees in all.
bent(over, aside, nod) =
    val to = { shade: { bend: nod } }
    val half = necks.length / 2

    for [i, name] in necks.entries() do
        to[name] = { bend: if i < 3 then 0 else over / (necks.length - 3), out: (if i < half then aside else -aside) / half }

    lamp.set(to)

// A machine has no colour of its own, and each of its parts is a solid that can be given one.
show_lamp(l, color) =
    val parts = l.parts()

    show(parts[0].colored(color))
    show(parts[1])

show_lamp(bent(arch, 0, 15).at(-100, 0, 0), "#c8553d")
show_lamp(bent(20, sway, 50).at(110, 0, 0), "#3d6b8c")

print(s"${drawn.corners} corners with shares for ${drawn.shares.length} joints")
