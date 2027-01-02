// A gauge that goes along a beam over four blocks and measures how far down the next thing is, by one ray from its tip and by a fan of them.
//
//     tekton --report --set along=40 height_gauge.sl
val along = param("along", -60, { min: -90, max: 90, step: 1, play: { seconds: 4, back: true }, label: "Along" })

val STEEL = "#9aa5b1"
val DARK = "#3b4252"

val frame = box(240, 40, 8).colored(DARK) + box(12, 24, 130).at(-114, 0, 0).colored(STEEL) + box(12, 24, 130).at(114, 0, 0).colored(STEEL) +
    box(240, 12, 12).at(0, 0, 124).colored(STEEL)

// Each finder is on the face at the end of the probe and measures away from it, so it is not stopped by what it is on.
val gauge = jointed(frame).
    slider("carriage", box(24, 22, 20).at(0, 0, -10).colored(DARK), { at: [0, 0, 124], axis: "x", from: -90, to: 90 }).
    fixed("probe", cylinder(8, 20).colored(STEEL), { on: "carriage", at: [0, 0, -30] }).
    range_finder("height", { on: "probe", along: [0, 0, -1], reach: 200 }).
    range_finder("fan", { on: "probe", along: [0, 0, -1], up: "y", rays: 13, spread: 60, reach: 200 })

show(gauge.set({ carriage: along }))

show(box(30, 30, 20).colored("#c8553d").at(-60, 0, 8))
show(cylinder(30, 45).colored("#3a7bd5").at(-15, 0, 8))
show(tube(30, 30, 6).colored("#5a9e6f").at(30, 0, 8))
show(wedge(30, 24, 36).colored("#8e6bb0").at(75, 0, 8))
