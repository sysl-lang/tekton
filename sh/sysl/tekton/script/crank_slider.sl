// A crank that turns and drives a slider to and fro. Press the button at the crank's angle, or Space, to see it go.
val angle = param("angle", 30, { min: 0, max: 360, step: 1, label: "Crank angle", play: 3 })
val throw_ = param("throw", 20, { min: 10, max: 30, step: 1, label: "Crank length" })
val rod = param("rod", 80, { min: 70, max: 110, step: 1, label: "Rod length" })

// The crank turns about the origin. Its pin goes round and the slider's keeps to the line y = 0.
val a = angle * PI / 180
val pin = [throw_ * cos(a), throw_ * sin(a)]
val far = pin[0] + sqrt(rod * rod - pin[1] * pin[1])
val lean = atan2(-pin[1], far - pin[0]) * 180 / PI

// The bed stands still: a plate with two rails, as long as the slider needs at the most.
val reach = throw_ + rod + 20
val bed = box(reach + 40, 80, 6).at(reach / 2 - 20, 0, 0)
val rail = box(2 * throw_ + 50, 6, 20).at(rod, 0, 0)
show((bed + rail.at(0, 18, 0) + rail.at(0, -18, 0) + cylinder(10, 12)).colored("#8d939c"))

// What moves, each part drawn where it starts and then put in its place.
val wheel = cylinder(2 * throw_ + 16, 6) + cylinder(8, 20).at(throw_, 0, 0)
show(wheel.turned(0, 0, angle).at(0, 0, 12).colored("#c9a24a"))

val bar = joined([box(rod, 8, 5).at(rod / 2, 0, 0), cylinder(16, 5), cylinder(16, 5).at(rod, 0, 0)]) - cylinder(8.6, 9).at(0, 0, -2) - cylinder(8.6, 9).at(rod, 0, -2)
show(bar.turned(0, 0, lean).at(pin[0], pin[1], 20).colored("#3a7bd5"))

show((box(30, 29, 12).at(0, 0, 7) + cylinder(8, 22).at(0, 0, 8)).at(far, 0, 0).colored("#c0504d"))
