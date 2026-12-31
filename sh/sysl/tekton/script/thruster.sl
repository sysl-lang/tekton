// A thruster with two dumbbells, in three positions from left to right: at the shoulders, at the bottom of the squat, and overhead.
val build = param("build", "man", { choices: ["man", "woman"], label: "Build" })
val height = param("height", 1750, { min: 1400, max: 1950, step: 10, label: "Height" })
val turn = param("turn", 40, { min: -180, max: 180, label: "Turned" })
val apart = param("apart", 900, { min: 600, max: 1100, step: 10, label: "Between figures" })

// It lies along x with its handle about the middle, as `.hold` has it.
dumbbell() =
    val head = cylinder(116, 58).rounded(12).turned(0, 90, 0)
    val handle = cylinder(28, 200).turned(0, 90, 0).at(-100, 0, 0)

    (handle + head.at(56, 0, 0) + head.at(-114, 0, 0)).colored("#9298a0")

show_with_weights(pose, x) =
    val placed = pose.turned(0, 0, turn).at(x, 0)

    show(placed)
    for hand in ["left_hand", "right_hand"] do show(placed.hold(hand, dumbbell()))

// The weights beside the shoulders, the palms towards each other and the elbows a little out.
racked(pose) =
    val neck = pose.where("neck")

    pose.reach("hands", [height * 0.134, neck.y - height * 0.092, neck.z + height * 0.026], { thumb: "back", elbow: [0.5, -0.4, -0.8] })

// The feet stay where the squat has them all through.
val down = figure({ height: height, build: build }).posed("squat").pelvis({ lean: 26 })
val up = down.pelvis([0, 7, height * 0.519], { lean: 0 }).set({ neck: { bend: 0 }, upper_spine: { bend: 0 } })

show_with_weights(racked(up), -apart)
show_with_weights(racked(down), 0)
show_with_weights(up.reach("hands", [height * 0.112, height * 0.014, height * 1.185], { thumb: "back", elbow: "out" }), apart)
