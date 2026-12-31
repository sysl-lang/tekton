// A biceps curl with two dumbbells, from left to right: hanging, halfway up, and at the top. Only the elbows and forearms move.
val build = param("build", "man", { choices: ["man", "woman"], label: "Build" })
val lift = param("lift", 0.68, { min: 0, max: 1, step: 0.02, label: "The middle one's lift" })
val turn = param("turn", 40, { min: -180, max: 180, label: "Turned" })
val apart = param("apart", 720, { min: 500, max: 1100, step: 10, label: "Between figures" })

// It lies along x with its handle about the middle, as `.hold` has it.
dumbbell() =
    val head = cylinder(116, 58).rounded(12).turned(0, 90, 0)
    val handle = cylinder(28, 200).turned(0, 90, 0).at(-100, 0, 0)

    (handle + head.at(56, 0, 0) + head.at(-114, 0, 0)).colored("#9298a0")

show_with_weights(pose, x) =
    val placed = pose.turned(0, 0, turn).at(x, 0)

    show(placed)
    for hand in ["left_hand", "right_hand"] do show(placed.hold(hand, dumbbell()))

// The upper arms stay at the sides. The palms face the thighs at first, and are turned up by the time the forearms are level.
val low = figure({ build: build }).set({ grip: 1, shoulders: { bend: 0, out: 8, turn: 0 }, elbows: 8, forearms: 0, wrists: 0 })
val high = low.set({ shoulders: { bend: 8, out: 8, turn: 0 }, elbows: 138, forearms: 90 })
val middle = blend(low, high, lift).set({ forearms: 90 * min(1, lift * 1.6) })

show_with_weights(low, -apart)
show_with_weights(middle, 0)
show_with_weights(high, apart)
