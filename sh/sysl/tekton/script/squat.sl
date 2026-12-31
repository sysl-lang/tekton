// A squat, as deep as the slider says: a blend from standing to the bottom, the feet staying where they are.
val depth = param("depth", 0.6, { min: 0, max: 1, step: 0.01, label: "Depth" })
val build = param("build", "man", { choices: ["man", "woman"], label: "Build" })
val height = param("height", 1750, { min: 1400, max: 1950, step: 10, label: "Height" })

val low = figure({ build: build, height: height }).posed("squat")
val high = low.pelvis([0, height * 0.004, height * 0.519], { lean: 0 }).set({ neck: { bend: 0 }, upper_spine: { bend: 0 } })
val arms_down = high.set({ shoulders: { bend: 0, out: 12, turn: 0 }, elbows: 12, forearms: 0, wrists: 0 })

show(blend(arms_down, low, depth))
