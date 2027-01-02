// A computer's monitor with lines that appear letter by letter and a cursor that blinks. Press the button at the time, or Space, to see it go.
//
// The screen is a picture that this script draws anew for each moment. It lies on the glass, and says where that glows too, so it shines by itself.
val time = param("time", 0, { min: 0, max: 12, play: 12, label: "Time, in seconds" })
val rate = param("rate", 30, { min: 5, max: 120, step: 5, label: "Letters a second" })

val FONT = { size: 11, font: "JetBrainsMono-Regular.ttf", line: 1.35 }
val GROUND = "#0b1a12"
val INK = "#7dffa8"
val FAINT = "#3f9a63"

val words = "$ status --all\n" +
    "pump 1     running     1450 rpm\n" +
    "pump 2     standing by\n" +
    "tank       71 % full   18.4 C\n" +
    "valve 3    open\n" +
    "\n" +
    "$ log --last 3\n" +
    "06:12  pump 1 started\n" +
    "06:15  valve 3 opened\n" +
    "07:40  tank above 70 %\n" +
    "\n" +
    "$ "

// What has appeared by now.
val shown = words.slice(0, integer(time * rate))

var screen = picture(640, 400, GROUND)
screen = screen.rectangle(0, 0, 640, 26, "#12402a")
screen = screen.text(14, 18, "STATION 4", INK, { size: 10 })
screen = screen.text(626, 18, "line 1 of 1", FAINT, { size: 10, align: "end" })
screen = screen.circle(320, 13, 10, INK, { outline: 1.5 })
screen = screen.text(14, 56, shown, INK, FONT)

// The cursor stands where the next letter will, and blinks twice in a second once all is written.
val at = text_size(shown, FONT).end

if shown.length < words.length || integer(time * 4) % 2 == 0 then
    screen = screen.rectangle(round(14 + at[0]), 56 + at[1] - 13, 9, 16, INK)

// How full the tank is, along the bottom.
screen = screen.rectangle(14, 366, 612, 18, FAINT, { outline: 1 })
screen = screen.rectangle(17, 369, 606 * 0.71, 12, "#7dffa8a0")

val CASE = "#d8d2c2"

show((box(360, 26, 244) - box(324, 10, 204).at(0, -12, 24)).at(0, 0, 60).colored(CASE))
show(box(320, 4, 200).at(0, -7, 86).colored("#101010").pictured(screen, { wrap: "flat", axis: "y", glow: screen }), { name: "screen" })
show((box(60, 20, 54).at(0, 18, 6) + box(200, 130, 8).rounded(3)).colored(CASE))

camera("front", { at: [0, -640, 190], to: [0, 0, 158], fov: 34, size: [1280, 960], background: "#20242a", creases: 0.5 })
camera("aside", { at: [330, -560, 300], to: [0, 0, 155], fov: 36, size: [1280, 960], background: "#20242a", creases: 0.5 })
