# Tekton

A 3D modeller with an uncomplicated interface, written in [sysl](https://github.com/sysl-lang/sysl).
*Tekton* is Greek for builder. Site: [tekton3d.org](https://tekton3d.org).

So far: put shapes on a ground plane, orbit around them, select them, move, turn and resize them with handles or
typed numbers, make them solids or holes, group them to join the solids and cut the holes, reshape any of them by its faces, edges and corners, and undo any of it.
[DESIGN.md](DESIGN.md) says what it will be.

## Installing it

On a Mac with Apple silicon:

```
brew install sysl-lang/tap/tekton
```

`tekton` then opens the window, and `tekton --version` says which release it is. The examples are in
`$(brew --prefix)/share/tekton/examples`. The package carries Manifold itself, with its licence and that of oneTBB in `share/tekton/licenses`. Below, `./tekton` is the program built from this repository; the installed one is `tekton`.

## Building and running it

It needs Manifold 4 (Homebrew's `manifold`) and a Mac: the shaders are Metal Shading Language. From a shell
in the desktop session (`launchctl managername` says `Aqua`):

```
sysl build . && ./tekton
```

- **Drag** on empty space to orbit, **right- or middle-drag** to pan, **wheel** to zoom.
- **Click** a shape to select it, or empty space to clear the selection.
- **Drag a shape** to slide it along the ground.
- On the selected shape: the **arrow** above it raises it; the **dots on the corners of its base** resize it and
  the **dot on top** changes its height; the three **curved arrows** turn it about the red, green and blue axes.
- Drags snap to a 1 mm grid and turns to 15 degrees. **Shift** lets go of the snap, and **Option** keeps a resize
  in proportion. No side goes below 1 mm.
- The panel shows the selection's position, size and rotation. Type a number and press Return, or click away;
  Escape puts the old one back, and a value it cannot take is marked and leaves the shape as it was.
- **Shift-click** adds a shape to the selection or takes it away. Several selected show no handles and no numbers:
  dragging any of them moves them all.
- The **swatches** at the end of the panel give the selection a colour. A group has one colour all over, or its parts' with the striped
  swatch, **Each part's own**, which is how what a script made begins.
- **Solid** and **Hole** in the panel say which the selection is. A hole is drawn translucent, and faintly through
  whatever it stands inside, until it is grouped. **A hole cuts only what it is grouped with**: one standing loose
  on the ground cuts nothing, on screen or in an export, and ungrouping a hole frees it to cut nothing.
- **Group** (Cmd+G) makes one thing of what is selected, standing where it stood: the solids joined, the holes cut
  out. **Ungroup** (Cmd+Shift+G) gives the parts back, each where it stands now, and groups nest. A group with no
  solid in it, or holes that would leave nothing, is refused, and the panel says why. A part that a stretched group
  sheared stays in a group of its own, since a shape's transform cannot say a shear.
- **Edit Mesh**, on the toolbar, makes the selected object a skin of flat faces to reshape. Its own settings no longer
  apply, and Undo brings them back. **Click** a face, an edge or a corner to pick it, and **Shift-click** to pick several.
  **Drag** a face to move it the way it looks, an edge or a corner to slide it level, or any of the arrows; or type numbers in the panel.
  **Extrude** (E) pulls a new block out of the picked faces, or pushes them in. An edit that would tear the surface or push it through itself is refused, and
  the status line says why. **Done**, or Escape, and it is an ordinary object again.
- **Delete** or Backspace removes the selection. **Undo** (Cmd+Z) and **Redo** (Cmd+Shift+Z) reach every edit, with
  one drag or one typed number a step, and put the selection back with it. History holds 200 steps, or fewer once
  the meshes only it holds pass 256 MB. While a field has the keyboard, these keys belong to the field.
- **File > Add Script…** adds a part described by a [slate](https://github.com/slate-language/slate) script. Its parameters
  are sliders, fields, check boxes and options in the panel, and changing one runs the script again. **Reload script…**
  takes the script from its file again, keeping the values. A script may use model files that stand beside it
  (`model("mount.stl")`), and files of text and numbers (`text("label.txt")`, `table("points.csv")`), and surfaces as they were drawn (`surface("bottle.obj")`), and the document keeps them, so it opens anywhere. `./tekton hook.sl` opens a new document that holds that script.
- **File > Import Model…** brings in an `.stl`, `.obj` or `.3mf` file another program wrote. The panel says what was mended
  or left out of it. An STL or OBJ does not say what unit it is in, so one that would be very small or very large in
  millimetres is asked about. `./tekton part.stl`, or File > Open, opens a new document that holds the model; saving asks
  where, and never writes over the model.
- `./tekton --demo` opens with one of each shape, in a row on the bed. `--select 3` chooses what is selected (`--select 3,4` for several)
  and `--view 0.3,0.5` sets the camera's turn and tilt in radians. `./tekton --holes` opens with a part with a hole
  cut in it, beside a block with a hole not yet grouped, which cuts nothing until it is.
- `./tekton --demo --shot frame.png --size 1400x900` writes a frame to a PNG and closes its window.
- `./tekton --export part.stl part.tekton` opens no window: it writes the file's solid as STL, or as 3MF when the
  name ends in `.3mf`, and exits. `--demo` or `--holes` in place of the file exports that scene. A failure is one
  line on standard error and exit status 1: a name that ends in neither `.stl` nor `.3mf`, a file that cannot be
  read, or nothing solid to export.
- A window follows its file: when another program writes `part.tekton`, the window shows it within about a second, and
  Undo goes back. Edits not yet saved are never replaced.
- `./tekton --views sheet.png part.tekton` opens no window: it writes six views to one picture,
  angled, front, right and top, and the part sliced both ways. `--size` sets the picture's size (1800x1200 unless given).
- `./tekton --picture part.png part.tekton` writes a picture of the part alone, clear behind it, to print or put on a
  page; `--shadow` keeps its shadow, `--contact` darkens the ground softly close under it, `--creases 0.5` says how dark creases and recesses are, from 0 to 1 (0.8 unless given), `--halo 0.6` puts a soft halo round [parts that glow](DESIGN.md#parts-that-glow), `--light 0.1` turns down the scene's ordinary light so that its [lamps](DESIGN.md#lights) show and `--background 101018` puts a colour behind it, `--view` turns it and `--size` sets how large it is drawn (2400x1800 unless
  given) before it is trimmed to the part. File > Export Picture… does the same from the way the window looks.
- `./tekton --report part.tekton` prints the part's measurements as JSON: size, volume, separate pieces and the gaps
  between them, holes that go through, and the thinnest wall. `--export`, `--views`, `--picture` and `--report` go together in one run.
- `./tekton --views sheet.png --report part.sl` runs a [slate](https://github.com/slate-language/slate) script that
  describes a part and does the same with what it makes; all four options take a script. `--set width=40` sets one of its
  parameters, as often as wanted, `--parameters` prints them as JSON, and `--save part.tekton` writes a document that
  holds the script and its values, to open in the window. What a script prints goes to standard error. The words a
  script has are in [DESIGN.md](DESIGN.md#scripting): shapes, model and data files beside the script, drawn surfaces measured by their groups, changed by tables of numbers, from a file or worked out in the script, or softly where an area is, covered with a layer of even thickness there, and made finer, outlines
  pulled up, spun or lofted, rows and rings, [soft shapes](DESIGN.md#soft-shapes) that melt into each other, and [machines with joints](DESIGN.md#machines) to set and to send to a point:
  `./tekton --picture arm.png sh/sysl/tekton/script/robot_arm.sl` draws a robot arm. Any solid, a model from a file among them,
  [bends by joints put inside it](DESIGN.md#one-solid-with-joints-in-it): `script/lizard.sl` walks and curls its tail. Other solids go with it, soft ones that bend as it does and stiff ones that do not:
  `script/hose.sl` has a sleeve, a bellows, a clamp and a nozzle. Soft volumes under its surface swell as it bends: `script/soft_lever.sl`. A model that comes with how much each corner follows each joint, its skin weights, is bent by those: `script/lamp.sl` reads
  a lamp's from a JSON file beside it.
- **A script's parameter can be played**, where the script says so: `param("angle", 30, { min: 0, max: 360, play: 3 })` goes from
  0 to 360 in three seconds, round and round. Press Play beside it, or Space, and turn the view with the mouse while it runs. Try
  `./tekton sh/sysl/tekton/script/crank_slider.sl`.
- `./tekton --frames film crank_slider.sl` opens no window and writes one picture for each step of that into the new directory `film`,
  `0000.png` and on, all of one size and seen from one place; `--steps` sets how many, and `--view`, `--size`, `--shadow` and `--set` are as
  for `--picture`. [ffmpeg](https://ffmpeg.org) joins them into a film, here on white:
  `ffmpeg -framerate 30 -i film/%04d.png -vf "split[a][b];[a]drawbox=c=white:t=fill:replace=1[w];[w][b]overlay,format=yuv420p" film.mp4`
- **A script can put [cameras](DESIGN.md#cameras-in-the-scene) in its scene**, standing still or carried by a joint:
  `./tekton --camera hook --picture down.png sh/sysl/tekton/script/crane_camera.sl` draws what the one beside a crane's hook sees. The window looks
  through them from the View menu, and a program asks for `GET /tekton/camera?name=hook`.
- **It can put [range finders](DESIGN.md#range-finders-in-the-scene) there too**, which say how far it is to the first thing in their way:
  `./tekton --report sh/sysl/tekton/script/height_gauge.sl` ends with what two on a probe find, and a program asks for
  `GET /tekton/range_finder?name=height`.
- **A scene can [run](DESIGN.md#a-scene-that-runs)**: things are sent to places and joints set, or moved with the mouse, while its cameras and range finders go on answering, and the document
  stays as it was. Press Run beside the script and send `POST /tekton/run/move?name=cart&to=100,0,0&in=2` over the control socket, or write the commands in a file:
  `./tekton --run sh/sysl/tekton/script/yard.txt --frames film sh/sysl/tekton/script/yard.sl`. An arm told `reach?joint=hand&thing=cart` or `aim?camera=eye&thing=cart` works out
  its own joints, `take?joint=hand&thing=cart` has it take hold of that and `release` let it go: `script/pointer.sl` and `script/pointer.txt`. With `&wait=yes` a request is answered when what it sent is there.
- A script finds the faces, edges and corners of a solid by asking and changes them, so a bracket is bent up from one box:
  `box(60, 40, 5).extruded("faces back", 5).extruded("faces up furthest back", 30)`. **A program or an AI does the same to an open
  window** over its control socket: `curl --unix-socket tekton.sock http://tekton/tekton/mesh/extrude -d 'find=faces up' -d by=12`.
  The questions are in [DESIGN.md](DESIGN.md#finding-parts-of-a-mesh-by-asking), and both ways from beginning to end in
  [Modelling with an AI](DESIGN.md#modelling-with-an-ai).
- `./tekton --picture part.png --report part.stl` does the same with a model another program wrote, an `.stl`, `.obj` or
  `.3mf`. `--save part.tekton` writes a document that holds it, and `--import lid.stl` brings one more into whatever
  document is named, as often as wanted: `./tekton --import lid.stl --save both.tekton jar.tekton`. What was mended or
  left out of a model goes to standard error. `--unit inch` (or `mm`, `cm`, `m`) says what an STL's or OBJ's numbers are in.

## Tests

```
sysl test .
```

The document, camera, picking, handle and pointer tests need neither a window nor a GPU. The renderer's draw real
pixels on a device with no window, and outside the desktop session they say they did not run and pass.

## The modules

Under `sh/sysl/tekton/`, and `main.sysl` only wires them:

| module | what | imports |
|---|---|---|
| `space` | vectors, rays, boxes, a matrix | nothing |
| `kernel` | what Tekton asks of every solid: the finest precision for what is made of it, a solid of a mesh, and its closed surfaces one by one, hollows too | Manifold |
| `document` | the tree of operations, its commands and undo, and the kernel's meshes cached per node, each in its node's own space. Nodes are replaced, not edited, so old roots are the history | Manifold |
| `joints` | things with joints: hinges, sliders and balls, their ranges, positions and blends of them, and reaching for a point or aiming at one | quaternion |
| `soft` | soft shapes: eggs and limbs that melt into one another, or are scooped out, as one smooth solid | Manifold, quaternion |
| `data` | data files: a text, and the table of numbers in it | |
| `picture` | pictures: a PNG, and how one is wrapped round a solid or laid on it | png |
| `forms` | one mesh in several forms, what other programs call shape keys: whether meshes are drawn alike, the blend of their forms by amounts, and what a blend comes to | |
| `skinning` | any closed mesh bent by any tree of joints, loose layers over it, and a smooth seam onto another solid | Manifold, quaternion |
| `skin` | a solid as a skin of flat faces: finding its faces, edges and corners by a question, and moving, turning, stretching and extruding them | Manifold, quaternion |
| `camera` | the orbit camera, its clamps, its rays and its matrix | quaternion |
| `lens` | cameras and range finders in the scene: where one stands and which way it faces, its limits, a lens's matrix and a finder's rays, and the cameras as JSON | |
| `picking` | which shape a ray meets first, and which face, edge or corner of an editable mesh is under the pointer | |
| `handles` | where the selection's handles land on the screen, which one a point is on, and what a drag does; the same for what is picked of an editable mesh | quaternion |
| `draft` | the rules of drawing and editing an outline: what a drag of a corner, a handle or an arc does, snapping, measures and undo | |
| `lettering` | words as an outline: the letters of a font laid out in lines, and joined where they meet | Manifold, stb |
| `loft` | the solid from one outline at the bottom to another at the top: which corner goes to which, which opening to which, and whether the sides would cross | Manifold |
| `threads` | screw threads as solids, outside and inside, metric and round | Manifold |
| `board` | the sheet an outline is drawn and edited on: its tools, millimetres to the screen and back, what a press takes hold of, and the picture as paths | Manifold, for what crossing loops enclose |
| `renderer` | draws a document and a handle layout into any targets it is handed | SDL_GPU |
| `interface` | the palette, viewport, selection panel and number fields, a script's parameters, what was done to an imported file, the pointer and the shortcuts | syslUI, syslui-sdl |
| `playing` | the steps of a parameter that is played: which there are, working them out on several threads, and keeping them within a limit | |
| `running` | a scene that runs: where each thing is at a step of its time, its joints, the commands that send them to other places, and its state as JSON | |
| `scenes` | the documents `--demo` and `--holes` start with | quaternion |
| `facts` | what can be measured of the finished solid, what the range finders in a scene find, and both as JSON | Manifold |
| `sheet` | six views and slices of a document in one PNG | Manifold, SDL_GPU |
| `batch` | `--export`, `--views`, `--picture` and `--report`: the document the command line names, or the one its script makes, written, drawn or measured with no window; a script's `--set` and `--parameters`; `--frames`, a picture of each step of a played parameter; `--run`, a scene run by a file of commands; `--save`; and `--import` of a model file | |

## License

[ISC](LICENSE)

The font that `lettering` uses where a script names no other is Barlow Medium, © The Barlow Project Authors
(https://github.com/jpt/barlow), under the [SIL Open Font License 1.1](sh/sysl/tekton/lettering/barlow/OFL.txt). It is in the
program unchanged, and the package has its licence in `share/tekton/licenses/barlow.txt`. The letters the tests measure are of
Inter, © The Inter Project Authors, under the [same licence](sh/sysl/tekton/lettering/inter/OFL.txt). The example `monitor.sl` writes in JetBrains Mono, © The JetBrains Mono
Project Authors (https://github.com/JetBrains/JetBrainsMono), under the [same licence](sh/sysl/tekton/script/JetBrainsMono-OFL.txt) too; its font file and
licence lie beside it.
