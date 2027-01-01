// A hose with three joints in it, and what goes with them: a ribbed sleeve and a soft boot, which bend as the hose does, and a clamp and a
// nozzle, which keep their shape. It stands as it was made, and beside that bent.
val bend = param("bend", 50, { min: 0, max: 60, step: 1, label: "Bend" })
val lean = param("lean", 15, { min: -30, max: 30, step: 1, label: "Lean" })

// A skin round the hose that goes up from `low` in `count` waves, each `long`, whose outside goes in and out between two radii.
waves(inner, thin, thick, low, count, long) =
    var points = [[inner, low], [thin, low]]

    for i in 0..<count do
        points = [...points, [thick, low + (i + 0.5) * long], [thin, low + (i + 1) * long]]

    outline([...points, [inner, low + count * long]]).spun({ sides: 64 })

val hose = cylinder(16, 260, { sides: 48 }).colored("#2f3437")
val sleeve = waves(8.4, 9.2, 10.2, 12, 44, 2).colored("#8d99ae")
val boot = waves(8.4, 9.5, 13, 160, 9, 8).colored("#d9822b")

// A band with two ears and a screw through them.
val ears = box(10, 8, 12).at(15, 0, 110) - box(12, 2, 14).at(15, 0, 109)
val clamp = (tube(24, 12, 3.8).at(0, 0, 110) + ears + cylinder(4, 16).turned(90, 0, 0).at(16, 8, 116)).colored("#c0c6cc")
val nozzle = (cylinder(22, 14, { sides: 6 }).at(0, 0, 246) + cone(18, 50).at(0, 0, 259) - cylinder(5, 80).at(0, 0, 250)).colored("#c9a227")

val made = skinned(hose, { soft: 2.5 }).
    hinge("low", { at: [0, 0, 60], axis: "y", from: -70, to: 70 }).
    ball("middle", { at: [0, 0, 140], cone: 70, twist: 30 }).
    hinge("high", { at: [0, 0, 200], axis: "y", from: -80, to: 80 }).
    carry("sleeve", sleeve).
    carry("boot", boot).
    carry("clamp", clamp, { on: "low" }).
    carry("nozzle", nozzle, { on: "high" })

val bent = made.set({ low: -bend / 2, middle: { bend: lean }, high: bend * 1.2 })

show(made.at(-60, 0, 0))
show(bent.at(40, 0, 0))

for fact in bent.facts() do print(fact)
