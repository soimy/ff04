# FF04 · An ITX case you can size to your GPU

[简体中文](README.md) · **English** · [English build guide (PDF)](docs/FF04-Guide-en.pdf) · [中文手册 PDF](docs/FF04-Guide-zh-CN.pdf)

This FreeCAD case fits the **ASUS PRIME RX 9070 with two 8-pin sockets** in the digital assembly. **RX 9070 XT support is on hold.** The third adapter near the I/O bracket may foul the lower spine or the motherboard.

[Download the case](https://github.com/soimy/ff04/raw/refs/heads/main/RX9070/cad/FF04_PRIME_2x3x_Adaptive.FCStd) · [Get the print pack](https://github.com/soimy/ff04/raw/refs/heads/main/RX9070/print/FF04_PRIME_2x3x_Adaptive_Print.zip) · [Measured dimensions](RX9070/measurements/RX9070_Measure_实测.pdf) · [Case STEP](RX9070/step/FF04_PRIME_2x3x_Adaptive.step)

![Complete case, bare frame with two orange power adapters, and the PRIME RX 9070](RX9070/preview/assembly.png)

*Left to right, the case, the frame with the shell removed, and the card. Orange blocks on the GPU show the space reserved for power adapters and wiring. This is a CAD render. The RX build still needs a physical test fit.*

### How we got here

[Xikii designed the FF04](https://xikii.com/products/xikii-industry-ff04) around the RTX 4080 ProArt. [Qiyun recreated it for 3D printing](https://makerworld.com/en/models/1424388-xikii-ff04-itx). Audibly Tacit then built [FF04MOD BLOCK I](https://makerworld.com/en/models/2377491-ff04mod-block-i) for a PRIME RTX 5070 Ti and shared both the [story behind the mod](https://www.reddit.com/r/3Dprinting/comments/1r0tiik/ff04mod_block_i_my_printable_sff_case_build_for_a/) and an [illustrated build guide](https://makerworld.bblmw.com/makerworld/model/USf15efbea059c00/design/3b484b90cfe74a45.pdf).

The RX 9070 is longer, its mounting points differ, and two 8-pin plugs have to fit where a single 16-pin plug used to go. Scaling an STL would move the motherboard holes, too. Here you can adjust the shell, mounting points and power cutout separately while preserving the motherboard mounting pattern.

**Print T1, T2 and T3 first.** These three small gauges catch mounting and plug clearance problems early.

[Hardware](#what-youll-need) · [Models and gauges](#choose-a-model-and-print-three-gauges) · [Sizing](#size-the-case-in-freecad) · [STL export](#export-stls-and-pick-your-parts) · [Assembly](#base-motherboard-and-front-io)

## What you’ll need

The GPU and motherboard sit back to back, with the display outputs facing down and the PSU above the board. The default shell measures **204 W × 150 D × 369 H mm**. The measured adapter adds 8 mm on the power side, bringing the width to about **212 mm**. Leave room under the base for cable bends.

| Hardware | What to check |
| --- | --- |
| Mini-ITX motherboard | 170 × 170 mm. Find the CPU power, 24-pin, USB and front-panel headers. Can you reach them once the cooler is on? |
| Low-profile, top-down CPU cooler | Audibly Tacit suggests the ID-COOLING IS-67-XT. Check the fan, RAM and board heatsinks together. The example doesn’t establish a maximum cooler height for this version. |
| SFX power supply | The model allows 125 × 100 × 63.5 mm. ASUS recommends 650 W for the [9070 OC](https://www.asus.com/us/motherboards-components/graphics-cards/prime/prime-rx9070-o16g/techspec/). Check system power and available ports. Check SFX-L separately. |
| ASUS PRIME RX 9070 OC | 312 × 130 × 50 mm with two PCIe 8-pin sockets. Check the width and latch orientation of the 180° adapters. |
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
| PRIME RX 9070 XT OC | **Support on hold** · third adapter may interfere | [Third-adapter clearance check](RX9070/README.md#xt-暂停支持) |
| PRIME RTX 5070 Ti | [Separate 16-pin case](5070Ti/README.md) | [Case STEP archive](5070Ti/FF04_PRIME_5070Ti.step.zip) · simplified GPU in FreeCAD only |

The print set and the steps below cover the RX 9070. For the 5070 Ti, use its own model and the [original assembly drawings](https://makerworld.bblmw.com/makerworld/model/USf15efbea059c00/design/3b484b90cfe74a45.pdf#page=29).

![T1 power gauge, T2 display-end template and T3 tail template](docs/images/gauges.png)

Unzip the [print pack](RX9070/print/FF04_PRIME_2x3x_Adaptive_Print.zip). Print the three pieces in `00_Test` at **100%**. The pictures identify parts by number. Each view is scaled separately.

1. **T1 · Power.** Seat the short lip against the inside mounting face of the factory I/O bracket, marked A. Run the long edge along the power side. Use the two marks farthest from the lip and ignore the old mark nearest the lip. Try the plugs with their latches in place.
2. **T2 · Display end.** Align the three DisplayPorts and HDMI first, then check the four inner and two outer holes. Try your actual display cable. The moulded grip needs to clear the plate too.
3. **T3 · Tail.** All three slots should line up while the template lies flat. If it takes a screw to pull the template into place, revisit the hole positions.

> This mount requires removing the factory metal I/O bracket. Record its mounting face and screw locations first. Keeping the bracket means redesigning plate 02 and base 01.

## Check hardware clearance in the case

Open the [case model](RX9070/cad/FF04_PRIME_2x3x_Adaptive.FCStd). Select a group and press **Space** to toggle it. Hide shell 03, then show 06 adapters, 08 GPU, 09 PSU, 10 board, 11 cooler and 12 PSU plugs. Show 03 again to check shell clearance.

![Motherboard-side grilles, PSU intake, GPU pass-through window and plug clearance](RX9070/preview/hardware.png)

- **Power.** The two sockets measure 185.7 and 205.7 mm from the bracket face A. Two 18.5 mm adapters leave 1.5 mm between them. Check protrusion past the shroud edge W and backplate B.
- **SFX.** Viewed from the board side, the PSU sits on the left. Its fan faces out (+Y), AC inlet left (+X) and modular sockets right (−X). The model allows 22 mm for each plug. Check cable bends separately.
- **CPU.** Set `CpuX`, `CpuZ` and `CoolerHeight` in `Fit`. Moving the 67 mm cooler 1.5 mm towards the I/O bracket from X=100, Z=115 mm puts the fan frame into the lower lip of the screen shell.

Use the [photos](RX9070/measurements/photos/) and [completed sheet](RX9070/measurements/RX9070_Measure_实测.pdf) to locate the measuring points on the [blank worksheet](RX9070/measurements/RX9070_Measure.pdf). The sheets have Chinese captions. Use the lettered marks and enter your own readings rather than copying the estimates.

## Size the case in FreeCAD

1. Open the [case](RX9070/cad/FF04_PRIME_2x3x_Adaptive.FCStd) and **Save As** a working copy. The case in a file named `Check` is a snapshot.
2. Select **00 · Fit** at the top of the tree. Edit the **Data** tab in the property panel. FreeCAD may display `CardLength` as `Card Length`. Change one value at a time, press Enter and let it recompute.
3. Under **04 Derived**, read `CaseWidth`, `CaseDepth` and `CaseHeight`. Show group 06 to inspect the plugs. The card in 08 is a fixed snapshot. Undo your last change if a red error marker appears.

| Adjustment | Properties and defaults in mm | What moves |
| --- | --- | --- |
| Length and tail clearance | `CardLength` 312, `TailGap` 1.5 | Top frame, spacer 15 and the upper tab on the air guide. Keep `Lift` positive. |
| Width and thickness | `CardWidth` 130, `CardThickness` 50 | The shell grows towards the power side and fan face. The display and I/O follow the front edge. |
| Socket centres | `FirstSocket` 185.7, `SecondSocket` 205.7 | P1 and P2. `XTNear` preserves the existing opening and gauge mark. |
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

1. **05 · Upper spine and 06 · PSU tray.** Interlock the teeth of 05 and 04, then align the locating holes on 06. From the board side, seat the PSU between the two stops on the left. Face the fan toward the shell. Check the AC plug against the shell before fastening.
2. **Cables and PSU.** Route the AC extension through the three left clips. Leave slack at the plug. Feed the modular leads down through the right tray opening, clear of the GPU vent. Run GPU power to the side cutout. Use cables matched to your PSU.

### Fit the air guide before the card

3. **14 · Air guide or A3.** Line up the bottom tab first, upper tab towards the top frame. The relief in 14 clears the display. Check that the guide sits flat and the screen cable isn’t trapped under the tab.
4. **09 · Upper shell or A2.** For the screen version, slide the display into the side slot, connect USB and fit **slot plug 13**. Skip these steps with A2. Align the tabs and lower both sides evenly. If the seam stays high on one side, back off and check for trapped cables.
5. **07 · PSU clamp.** Face the stops towards the PSU. Seat the tabs in the shell recesses, then fasten the top and spine-side mounts. Check that the PSU stays put without pressure on its plug.
6. **Graphics card.** Support the card and remove the factory bracket. Align the display end with 02 and the PCIe edge with the riser. Seat the card before tightening the riser screws. Line up all six end mounts and tighten gradually. Seat both 8-pin plugs, check the latches and keep the leads clear of the bracket.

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

The [CAD and mesh reports](RX9070/checks/) cover the RX 9070, nine mounting holes and 25 STLs. The GPU, adapters and hardware references clear the case at the default positions. Check insertion paths, plug housings, threads, print tolerances and temperatures on a physical build.

[Upstream files](original/README.md) · [RX technical notes](RX9070/README.md) · [Maintainer notes](AGENTS.md) · [MIT license](LICENSE)

MIT covers original contributions to this project. Upstream designs and third-party material retain their own terms. Get the original STL, 3MF and build guide on [MakerWorld](https://makerworld.com/en/models/2377491-ff04mod-block-i).
