# Aviation Path Tools 0.1.0

An open-source Blender add-on prototype for aircraft presentation and educational animation. Creates an editable Bezier flight path, animates a selected aircraft assembly along it, and creates a following camera.

This is a visual animation helper, not an aerodynamic simulator or pilot training system. Path progress is linear in time; physical ground speed is not calibrated. Changing Duration changes the average animation speed. No Claude/Anthropic affiliation or program acceptance is implied.

## Compatibility and validation

Tested in Blender 4.3.2 with synthetic aircraft stand-ins. The submitted AIRPLANE EXTERIOR.blend has a Blender 5.2 header; the available 4.3.2 runtime cannot open it. This release has NOT been tested in Blender 5.2 or against the submitted aircraft. The user's aircraft and its textures are not included or licensed by this package.

## Install

1. Extract this download once to access the source and documentation.
2. In Blender, open Edit > Preferences > Add-ons > menu > Install from Disk, and select `aviation_path_tools/__init__.py` inside the extracted folder. Enable Aviation Path Tools. Alternatively install the original ZIP through Install from Disk if your version supports legacy add-on ZIPs.
3. In the 3D viewport press N and open the Aviation tab.

## Use

1. Save a COPY of the aircraft project first. Work on local, static objects without existing animations, constraints, linked libraries or active simulation rigs. Those assemblies need manual preparation and are rejected by this prototype.
2. Set the 3D cursor to the intended flight start; Shift+S > Cursor to World Origin is a simple choice.
3. Set Path size and Climb height, then click Create Flight Path. The path size is in Blender coordinate units, not calibrated aviation units. Select the curve and edit its points in Edit Mode if desired.
4. Return to Object Mode. Select only the aircraft components, including the top-level parent if there is one. Do not select the ground, airport, lights or existing camera. Descendants of selected roots are included automatically. All selected meshes are treated as one aircraft assembly.
5. Choose Aircraft nose axis (+Y, +X, -Y, -X), matching the model in world axes before rigging. The model must have its top facing world +Z. Set First frame and Duration in frames.
6. Click Animate Selected Aircraft. The aircraft's bounding-box center moves onto the start of the path. A controller is added above its selected root objects. The active scene camera and timeline range are set for the flight. Materials and mesh geometry are not edited.
7. Press Space to play. Use numpad 0 or View > Cameras > Active Camera to inspect the camera. Move the generated camera locally to refine framing.
8. If the nose points the wrong way, immediately Undo, change nose axis and build again. Do not build repeatedly on an already rigged aircraft. Ctrl+Z undoes the build operation. To change duration, undo and rebuild with the new duration, or manually move the controller's keys.

## Contributing

Reproduce issues with a small file you may legally share. Include Blender version, exact steps and expected/actual result. Useful contributions include Blender 5.2 compatibility checks, better install instructions, rigged-model support, calibrated path speed and camera framing improvements. Run real-user tests before calling the tool production-ready. Do not publish third-party aircraft assets without permission.

## License and attribution

The add-on source is GPL-3.0-or-later; see LICENSE. The initial implementation was generated with AI assistance and tested in Blender 4.3.2. Maintainer identity is intentionally not asserted. Publishing a repository does not imply adoption, contributions or eligibility for any external offer. Describe actual usage and development accurately in any application.
