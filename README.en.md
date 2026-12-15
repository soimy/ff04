# FF04 · An ITX case you can size to your GPU

[简体中文](README.md) · **English** · [English build guide (PDF)](docs/FF04-Guide-en.pdf) · [中文手册 PDF](docs/FF04-Guide-zh-CN.pdf)

Have an **ASUS PRIME RX 9070 or 9070 XT** and like the FF04’s exposed fans? This parametric FreeCAD model lets you resize the case, line up the mounts and check cable routing before you commit to a full print.

[Download the case](https://github.com/soimy/ff04/raw/refs/heads/main/RX9070/cad/FF04_PRIME_2x3x_Adaptive.FCStd) · [Get the print pack](https://github.com/soimy/ff04/raw/refs/heads/main/RX9070/print/FF04_PRIME_2x3x_Adaptive_Print.zip) · [Measured dimensions](RX9070/measurements/RX9070_Measure_实测.pdf) · [Case STEP](RX9070/step/FF04_PRIME_2x3x_Adaptive.step)

![The complete case, the exposed frame with three orange power adapters, and the PRIME RX 9070 XT on its own](RX9070/preview/assembly.png)

*Left to right, the case, the frame with the shell removed, and the card. Orange blocks on the GPU show the space reserved for power adapters and wiring. This is a CAD render. The RX build still needs a physical test fit.*

### How we got here

[Xikii designed the FF04](https://xikii.com/products/xikii-industry-ff04) around the RTX 4080 ProArt. [Qiyun recreated it for 3D printing](https://makerworld.com/en/models/1424388-xikii-ff04-itx). Audibly Tacit then built [FF04MOD BLOCK I](https://makerworld.com/en/models/2377491-ff04mod-block-i) for a PRIME RTX 5070 Ti and shared both the [story behind the mod](https://www.reddit.com/r/3Dprinting/comments/1r0tiik/ff04mod_block_i_my_printable_sff_case_build_for_a/) and an [illustrated build guide](https://makerworld.bblmw.com/makerworld/model/USf15efbea059c00/design/3b484b90cfe74a45.pdf).

The RX 9070 is longer, its mounting points differ, and two or three 8-pin plugs have to fit where a single 16-pin plug used to go. Scaling an STL would move the motherboard holes, too. Here you can adjust the shell, mounting points and power cutout separately while keeping the motherboard and PSU in place.

**Print T1, T2 and T3 first.** These three small gauges catch mounting and plug clearance problems early.

[Hardware](#what-youll-need) · [Models and gauges](#choose-a-model-and-print-three-gauges) · [Sizing](#size-the-case-in-freecad) · [STL export](#export-stls-and-pick-your-parts) · [Assembly](#base-motherboard-and-front-io)

## What you’ll need

The GPU and motherboard sit back to back, with the display outputs facing down and the PSU above the board. The default shell measures **204 W × 150 D × 369 H mm**. The measured adapter adds 8 mm on the power side, bringing the width to about **212 mm**. Leave room under the base for cable bends.

| Hardware | What to check |
| --- | --- |
| Mini-ITX motherboard | 170 × 170 mm. Find the CPU power, 24-pin, USB and front-panel headers. Can you reach them once the cooler is on? |
| Low-profile, top-down CPU cooler | Audibly Tacit suggests the ID-COOLING IS-67-XT. Check the fan, RAM and board heatsinks together. The example doesn’t establish a maximum cooler height for this version. |
| SFX power supply | The model allows 125 × 100 × 63.5 mm. Check SFX-L separately. ASUS recommends 650 W for the [9070 OC](https://www.asus.com/us/motherboards-components/graphics-cards/prime/prime-rx9070-o16g/techspec/) and 750 W for the [9070 XT OC](https://www.asus.com/us/motherboards-components/graphics-cards/prime/prime-rx9070xt-o16g/techspec/). Size yours for the whole system and check available connectors. |
| ASUS PRIME graphics card | Both RX cards are listed at 312 × 130 × 50 mm. The 9070 takes two PCIe 8-pin plugs, the XT three. Check the width and latch orientation of the 180° adapters. |
| PCIe x16 riser | The original build used a 20 cm LINKUP AVA5 double-reverse riser. Match socket direction, screw spacing and height. Allow a gentle S-bend. |
| Internal AC extension | A panel-mount C14 inlet and a low-profile C13 plug. Try the upper shell with the plug seated. If it fouls, choose a different cable. Leave the plug casing intact. |
| Front I/O and optional display | A 12 mm momentary switch and panel-mount USB-A and USB-C leads. The screen version adds a 3.5-inch TURZX display, a matching angled data cable and a USB header. |

### Fasteners, tools and printer

- Have M2.5 heat-set inserts, assorted screws, washers, standoffs and a long driver handy. The original uses mostly 4 mm long inserts with a 3.5 mm outer diameter, plus some 4 mm wide inserts around the I/O. Try a sample hole and leave through-holes clear.
- The lid uses four 15 mm magnets. The vent frame takes another twelve 3 mm magnets across both halves. Measure recess depth before ordering. Check GPU threads and usable depth on the card.
- Part 16 occupies about **228.1 × 241.4 mm** as packed. A 256 × 256 mm bed is a useful starting point. Check brims, supports and excluded areas in your slicer.

## Choose a model and print three gauges

Use **Code → Download ZIP** on GitHub for everything, or pick a model below. Open `.FCStd` files in [FreeCAD](https://www.freecad.org/downloads.php). We used 26.3. You don’t need a separate Python setup to inspect the assembly.

| Card | Check the fit | Standalone model |
| --- | --- | --- |
| PRIME RX 9070 OC | [Two 8-pin sockets](RX9070/cad/FF04_RX9070_Check.FCStd) · measured on a real card | [FreeCAD](RX9070/cad/PRIME_RX9070_O16G.FCStd) · [STEP](RX9070/step/PRIME_RX9070_O16G.step) |
| PRIME RX 9070 XT OC | [Three 8-pin sockets](RX9070/cad/FF04_RX9070XT_Check.FCStd) · sockets and mounts need confirmation | [FreeCAD](RX9070/cad/PRIME_RX9070XT_O16G.FCStd) · [STEP](RX9070/step/PRIME_RX9070XT_O16G.step) |
| PRIME RTX 5070 Ti | [Separate 16-pin case](5070Ti/README.md) | [Case STEP archive](5070Ti/FF04_PRIME_5070Ti.step.zip) · simplified GPU in FreeCAD only |

Both RX cards use the same print set. The steps below cover the RX case. For the 5070 Ti, use its own model and the [original assembly drawings](https://makerworld.bblmw.com/makerworld/model/USf15efbea059c00/design/3b484b90cfe74a45.pdf#page=29).

![T1 power gauge, T2 display-end template and T3 tail template](docs/images/gauges.png)

Unzip the [print pack](RX9070/print/FF04_PRIME_2x3x_Adaptive_Print.zip). Print the three pieces in `00_Test` at **100%**. The pictures identify parts by number. Each view is scaled separately.

1. **T1 · Power.** Seat the short lip against the inside mounting face of the factory I/O bracket, marked A. Run the long edge along the power side. Use the two marks farthest from the lip for the 9070, all three for the XT. Try the plugs with their latches in place.
2. **T2 · Display end.** Align the three DisplayPorts and HDMI first, then check the four inner and two outer holes. Try your actual display cable. The moulded grip needs to clear the plate too.
3. **T3 · Tail.** All three slots should line up while the template lies flat. If it takes a screw to pull the template into place, revisit the hole positions.

> This mount requires removing the factory metal I/O bracket. Record its mounting face and screw locations first. Keeping the bracket means redesigning plate 02 and base 01.

## Why the extra socket matters

Measure from the inside face of the bracket **A** along the card to each socket centre. The 9070 measured **185.7 and 205.7 mm**. Compare ASUS’s [9070 side view](https://dlcdnwebimgs.asus.com/gain/f5ff7b01-dff3-429f-97b6-95082e282e9a/w1000) with the [XT side view](https://dlcdnwebimgs.asus.com/gain/646b2021-fa91-489a-817d-a79624999f3f/w1000). The XT adds a socket at the display end. Moving one 20 mm pitch towards that end gives **165.7 mm**. Check this estimate first on a real XT.

![Socket centres measured from face A and a section through the proposed XT cable route](docs/images/power-en.svg)

- **Will the plugs fit side by side?** At an assumed width of 18.5 mm each, there’s only 1.5 mm between them. Measure across the widest point, including the latch and any lip.
- **Can the cable turn in time?** W is the power-side edge of the shroud and B is the backplate. The XT model assumes the cable can turn behind the lower spine 18.65 mm in from W and fit a 6.5 mm channel. If the rigid housing reaches farther or the bundle is thicker, try another route or adapter.

Use the [photos](RX9070/measurements/photos/) and [completed sheet](RX9070/measurements/RX9070_Measure_实测.pdf) to locate the measuring points on the [blank worksheet](RX9070/measurements/RX9070_Measure.pdf). The sheets have Chinese captions. Use the lettered marks and enter your own readings rather than copying the estimates.

## Size the case in FreeCAD

1. Open the [shared case](RX9070/cad/FF04_PRIME_2x3x_Adaptive.FCStd) and **Save As** a working copy. The case in a file named `Check` is a snapshot.
2. Select **00 · Fit** at the top of the tree. Edit the **Data** tab in the property panel. FreeCAD may display `CardLength` as `Card Length`. Change one value at a time, press Enter and let it recompute.
3. Under **04 Derived**, read `CaseWidth`, `CaseDepth` and `CaseHeight`. Expand group 06 and press Space on a reference object to show the GPU, plugs or PSU. Inspect the opening from the side. Undo the last change if a red error marker appears.

| Adjustment | Properties and defaults in mm | What moves |
| --- | --- | --- |
| Length and tail clearance | `CardLength` 312, `TailGap` 1.5 | Top frame, spacer 15 and the upper tab on the air guide. Keep `Lift` positive. |
| Width and thickness | `CardWidth` 130, `CardThickness` 50 | The shell grows towards the power side and fan face. The display and I/O follow the front edge. |
| Socket centres | `FirstSocket` 185.7, `SecondSocket` 205.7, `XTNear` 165.7 | P1 and P2 always refer to the 9070 pair. The extra XT socket sets the near edge of the opening. |
| Adapter clearance | `PlugWidth` 18.5, `Outboard` 8, `RearOverhang` 14.5 | Width along the card, projection beyond W and projection beyond B. Check the seam and stepped cut in the spine. |
| Mounting holes | `OutsideA`, `OutsideB`, `OutsideY`, `InnerY`, `TopRowY` | These use case coordinates. For individual inner and tail X positions, see the sketches or [coordinate conversion](RX9070/source/measurements.py). |

### Try a known example

Set length, width and thickness to **315, 135 and 55**. Keep the 1.5 mm tail gap. The case should read **209 × 155 × 372**, and spacer 15 should grow from **9 to 12 mm**. All 25 parts recomputed as valid solids in FreeCAD. You still need to check the mounts and cable route for your card.

The minimum width and depth are 200 and 150 mm. With the default mounting face, `Lift = CardLength + TailGap − 304.5`. If a shorter card gives zero or less, the top joint needs a redesign.

> `Fit` edits stay in that document. In a check assembly, **00 · RX** controls the holes and plugs. The detailed shroud has fixed width and thickness. For another card, check the PCIe edge, ports and tail bosses too. For coordinated changes see the [inputs](RX9070/source/measurements.py) and [rebuild commands](RX9070/README.md#重建与检查).

## Export STLs and pick your parts

Keeping the defaults? Use the [print pack](RX9070/print/FF04_PRIME_2x3x_Adaptive_Print.zip). If you edited the case, the supplied STLs still have the old dimensions. Here’s how to export the taller spacer from the example.

1. Expand **04 · 顶框与上盖** (top frame and lids). Select just the finished **15 · 卡长补偿框** solid. Leave the group, sketches, cutting tools and group 06 references unselected.
2. Choose **File → Export**, select **STL Mesh** and save as `15_Lift.stl`. Export one part per file and keep its number in the name. [FreeCAD’s STL guide](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Export_to_STL_or_OBJ.md)
3. Import at 100% in millimetres. Manual exports may keep the assembly orientation. Put the intended face on the bed. The example spacer should be **12 mm** tall when flat. If it isn’t, check the CAD settings before slicing. Scaling the whole part would move the holes.
4. Re-export all affected parts, including the base, shells, air guide, top frame and lid. Show **07 · 校对尺** for the gauges. The build scripts use source dimensions and won’t pick up edits from a manually saved copy.

![A1 alternate lower shell, A2 plain upper shell, A3 plain air guide and A4 solid lid](docs/images/options.png)

### Screen or no screen? Vented or solid?

Start with **one each of 01–18** in `01_Main`. Pick a front and a lid independently. All the alternatives are in `02_Options`.

| Choice | Parts to use |
| --- | --- |
| With display | Keep 08, 09, 13 and 14. |
| No display | Swap 08 for A1, 09 for A2 and 14 for A3. Omit 13. |
| Vented lid | Keep 17 and 18. Get mesh 19, `Case Top Cover Mesh Ver 2 3mf.3mf`, from the [original MakerWorld project](https://makerworld.com/en/models/2377491-ff04mod-block-i). |
| Solid lid | A4 replaces 17, 18 and 19. Both lid styles need 15 and 16. |

For **no screen and a solid lid**, take 01–07, 10–12, 15, 16 and A1–A4. That’s 16 parts. T1–T3 stay on the workbench. Check heat resistance, supports and warping, particularly around the locating tabs.

## Base, motherboard and front I/O

See [pages 20–38 of the original guide](https://makerworld.bblmw.com/makerworld/model/USf15efbea059c00/design/3b484b90cfe74a45.pdf#page=20) for assembly views. Shut down, switch off the PSU and unplug mains power before working inside, including when fitting the GPU. See [ASUS’s installation notes](https://www.asus.com/global/support/faq/1047391/). Dry-fit each joint to see which side takes the screw before setting inserts.

![Base 01, end plate 02, bracket 03 and lower spine 04 above shell 08, I/O clamp halves 10 and 11 and cable guard 12](docs/images/base.png)

### Start with the frame

1. **01 · Base and 02 · End plate.** Clear supports from the deep access holes. Fit the C14 inlet in the large cutout in 02, then fasten 02 to 01. The four video ports face the bottom cable recess. Check the mains and display plugs seat fully.
2. **04 · Lower spine and 03 · L-bracket.** Stand 04 in the centre, cable clip facing the GPU. Fit four standoffs on the board side and two on the riser side. The original uses M2.5 6+6 mm standoffs. Fit 03 before the board blocks its screws.
3. **Board and riser.** Fit the CPU, SSD, memory and cooler first. Support the spine, lay the case down and mount the board. Connect CPU power while you can reach it. Ease the riser into an S-bend along the spine. Leave its GPU end slightly loose for alignment.

### Wire the front panel before closing the shell

4. **08 · Lower shell or A1.** Mount the switch in the shell. Seat the USB-A and USB-C ports in **clamp halves 10 and 11**. Check that their faces sit flush, close the clamp and attach it inside. Lay the wires in the channel and fit **guard 12**.
5. Swing the shell around the spine from the I/O side, taking up slack as you go. Before fastening from below, check the riser still has room to bend. Connect the switch, USB and 24-pin leads before the PSU tray goes in. Leave enough cable to reach the screen.

> Page 37 of the original lists two screw sets for the base. Match the actual inserts and hole depth. Start by hand and stop if a screw binds or bottoms out before the joint is snug.

## Power supply, upper shell and GPU

![Upper spine 05, PSU tray 06 and clamp 07 above screen shell 09, slot plug 13 and air guide 14](docs/images/spine.png)

### Check the PSU plug first

1. **05 · Upper spine and 06 · PSU tray.** Interlock the teeth of 05 and 04, then align the locating holes on 06. The tray opening and two stops cradle the PSU. Try the SFX unit in place to check connector direction and plug height before fastening.
2. **Cables and PSU.** Follow the spine clips with the internal AC extension, leaving slack at the plug. Bring the GPU leads to the side opening, clear of screw holes and fans. The PSU fan faces the spine in the original layout. Use modular cables matched to your exact PSU.

### Fit the air guide before the card

3. **14 · Air guide or A3.** Line up the bottom tab first, upper tab towards the top frame. The relief in 14 clears the display. Check that the guide sits flat and the screen cable isn’t trapped under the tab.
4. **09 · Upper shell or A2.** For the screen version, slide the display into the side slot, connect USB and fit **slot plug 13**. Skip these steps with A2. Align the tabs and lower both sides evenly. If the seam stays high on one side, back off and check for trapped cables.
5. **07 · PSU clamp.** Face the stops towards the PSU. Seat the tabs in the shell recesses, then fasten the top and spine-side mounts. Check that the PSU stays put without pressure on its plug.
6. **Graphics card.** Support the card and remove the factory bracket. Align the display end with 02 and the PCIe edge with the riser. Seat the card before tightening the riser screws. Line up all six end mounts and tighten gradually. Seat every 8-pin plug, check each latch and look closely at the XT lead nearest the ports.

If the card sits crooked, check riser height and the end plate. Don’t pull it straight with the top frame. [Pages 39–46 of the original guide](https://makerworld.bblmw.com/makerworld/model/USf15efbea059c00/design/3b484b90cfe74a45.pdf#page=39) show the structure. Follow the power requirements for your GPU.

## Secure the tail and fit the lid

![Spacer 15, top frame 16, vented lid 17 and magnetic mesh frame 18](docs/images/lid.png)

1. **15 · Spacer.** Set it between the upper shell and 16. Line up the perimeter holes. The default spacer adds 9 mm, so check screw reach through the whole stack. The original screws may fall short.
2. **16 · Top frame.** Align the air guide tab, shell holes and three tail slots together. The model leaves 1.5 mm between the card and frame. Check the actual bosses and washers. Start the screws by hand and tighten in stages. A 3 mm gauge confirms clearance only. Check the thread on the card before choosing screws.
3. **17 · Vented lid, 18 · Mesh frame and 19 · Mesh.** Pair the magnets and mark their polarity. Seat the large magnets in the frame and lid. The small ones sit in six matching positions on the lid and mesh frame, with the mesh between them. Test attraction before fixing them. **Solid lid A4** needs only the large magnets. [Original lid drawings](https://makerworld.bblmw.com/makerworld/model/USf15efbea059c00/design/3b484b90cfe74a45.pdf#page=47)

### One last look before power-up

- [ ] The case sits flat. The desk doesn’t push against the mains or display plugs underneath.
- [ ] The riser and all board and GPU power plugs are fully seated. Wires clear the fans and no loose screws remain inside.
- [ ] The tail sits straight, the lid seats naturally and the opening doesn’t pinch the cables.
- [ ] At first boot, check POST, video output and fan behaviour. Watch CPU and GPU temperatures under load. Repeat after switching to a solid lid.

### What’s been tested

The [CAD and mesh reports](RX9070/checks/) cover both RX cards, nine mounting holes and 25 STLs. The checks found no GPU-to-case clashes with the illustrated routing. Insertion clearance, plug overmoulds, threads, print tolerances and temperatures still need a physical build.

[Upstream files](original/README.md) · [RX technical notes](RX9070/README.md) · [Maintainer notes](AGENTS.md) · [MIT license](LICENSE)

MIT covers original contributions to this project. Upstream designs and third-party material retain their own terms. Get the original STL, 3MF and build guide on [MakerWorld](https://makerworld.com/en/models/2377491-ff04mod-block-i).
