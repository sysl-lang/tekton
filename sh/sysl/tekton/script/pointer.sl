// An arm that is told what to point at, what to come to and what to fetch, among three things on a board. It is set in no way here: the scene is run, and the
// arm works out for itself what its joints have to be.
//
//     tekton --run pointer.txt --frames film pointer.sl
val STEEL = "#8b939f"
val DARK = "#3b4252"

val arm = jointed(cylinder(70, 14).rounded(4).colored(DARK)).
    hinge("base", cylinder(50, 16).colored(STEEL), { at: [0, 0, 14], from: -170, to: 170 }).
    hinge("shoulder", box(20, 20, 130).rounded(6).colored(STEEL), { at: [0, 0, 20], axis: "y", from: -30, to: 110 }).
    hinge("elbow", box(16, 16, 110).rounded(5).colored("#d9a62b"), { at: [0, 0, 124], axis: "y", from: 0, to: 150, start: 70 }).
    hinge("roll", cylinder(18, 20).colored(DARK), { at: [0, 0, 108] }).
    hinge("wrist", cylinder(12, 40).rounded(3).colored("#c8553d"), { at: [0, 0, 20], axis: "y", from: -110, to: 110, start: 40 }).
    range_finder("tip", { on: "wrist", at: [0, 0, 40], along: "z" })

show(arm, { name: "arm" })
show(box(40, 40, 40).colored("#3a7bd5").at(150, 60, 0), { name: "crate" })
show(sphere(46).colored("#3da35d").at(90, -130, 0), { name: "ball" })
show(cylinder(36, 70).colored("#b98a5a").at(-120, 110, 0), { name: "post" })
show(box(420, 420, 6).colored("#e5e9f0").at(0, 0, -6))

camera("side", { at: [420, -420, 330], to: [0, 0, 60], fov: 45, size: [800, 600], background: "#eef1f5" })
