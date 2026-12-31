# The mesh of a person

`make.py` makes `sh/sysl/tekton/figure/person.bin`, the body that `figure()` bends. It needs Python 3 with numpy, and MakeHuman's
base mesh and ten of its targets in one folder:

```sh
python3 tools/person/make.py <folder with the source files> sh/sysl/tekton/figure/person.bin
```

The same source files give the same bytes on the same machine and numpy (made with Python 3.15.2 and numpy 2.5.5). Another build of
numpy may round a last digit differently.

## The source files

They are not kept here. All come from <https://github.com/makehumancommunity/makehuman>, as they were at commit
`a8bc2d54ff0ac92e78ff71431b1023eda42bf482`: `base.obj` from `makehuman/data/3dobjs/`, the targets from
`makehuman/data/targets/macrodetails/`. **Every one says in its first lines**:

> This asset was explicitly released as CC0 in september 2020. The license text for CC0 can be found in the root of this repository.

Their SHA-256 sums, as `shasum -a 256 -c` reads them (the two for average muscle are alike, since neither moves anything):

```
92d61eeb3c164b421fd5a7c3537ee45e7e1a51de4d49bf312e19c3df2be1d8fc  african-female-young.target
894abc1fbb3d28543a51fef16f89d5d4bdf9aa2e1534413339811a3d47818b7d  african-male-young.target
095fe79694fa19e1fe98d93009ec116199bd524e081c640351a10eccf2cca1eb  asian-female-young.target
ed2e8c191cb6b87b4a2d97c80486acb2604fa549316c7aa2a738a5d5a14334dc  asian-male-young.target
8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c  base.obj
118379f6e8ba9266247fdb8788a20e1df40a239f97ced0b9905bcbcc74f6e820  caucasian-female-young.target
70e228ba7164737dae664454394536fc5935fa48d333c1a97d77e2dc6eacc5f5  caucasian-male-young.target
4ba5396ddabda448ece15650a566fbebfbb10239256ccb201e8f883429e12249  universal-female-young-averagemuscle-averageweight.target
2e56b09b44a8497b927585447fdaac5ea7293521d1f3a3df1059495873c53f4e  universal-female-young-maxmuscle-averageweight.target
4ba5396ddabda448ece15650a566fbebfbb10239256ccb201e8f883429e12249  universal-male-young-averagemuscle-averageweight.target
c171ff9cc95e96273beb3e3b1969a01988c2d4982ebc6fe04bf81cf72ee3b295  universal-male-young-maxmuscle-averageweight.target
```

## What it does

`body.py` reads the drawing and averages the targets, so that the body is like nobody. It works out how far each corner goes with
each bone, and fits the body to the lengths of Tekton's skeleton. `surface.py` makes a mesh finer, smooths and cuts it. `make.py` takes away
nails and what clothes should not show, makes the shirt and the shorts as layers over the skin, cuts everything out, and writes it.
DESIGN.md (§ Skins on joints) says how the shares are worked out and what Tekton does with them. The form of the file is described in
`sh/sysl/tekton/figure/person_data.sysl`.

Tekton is not affiliated with the MakeHuman project.
