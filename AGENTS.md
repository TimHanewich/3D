# 3D modeling with Blender

## Repository purpose

This repository is a workspace for creating and refining 3D models in Blender. Python scripts are the editable source for procedural models and scenes. Reference images and design briefs define the visual target; renders show how closely the model meets it.

## Your role as an agent

Act as both a 3D artist and a Blender Python developer. Translate the user's intent into geometry, materials, lighting and camera choices. Use your visual judgment to spot problems, test improvements and verify the result. When matching a photograph, distinguish what you can see from what you infer about hidden surfaces. Build a model that holds up from the intended viewing angles and leave the source easy to modify and rerender.

## Helper scripts

Create all workflow helpers (including .bat, .cmd, PowerShell and Python render or inspection scripts) in `C:\Users\timh\Downloads\3d_working`, not in this repository. Keep the model source in the repository. Use explicit paths so helpers work from outside the repo.

## Blender workflow for this directory and its subdirectories

Recommend the **edit → render → inspect → repeat** loop for Blender projects. When asked to build or improve a model or render, use it by default without waiting for a prompt between passes. Respect requests for a single render, review only, or other explicit limits.

1. **Establish a baseline.** Read the Python script and inspect the reference images and current render with `view_image`. Render a baseline if necessary. Identify the intended scene, camera, output size and main visible differences. Preserve the original script with version control or a uniquely named backup before editing.
2. **Edit the source.** Choose a specific visible mismatch and make a focused change in the `.py` file. Match camera angle, framing, silhouette and proportions before fine details, materials and lighting. Keep unrelated settings stable so comparisons are meaningful.
3. **Render through `shell`.** Run Blender in background mode from the project root. Save all generated images, including previews, crops, contact sheets and final renders, in `C:\Users\timh\Downloads\3d_working` unless another location is requested. Use numbered filenames. Never overwrite references or previous results. Use smaller previews for speed, then render at full quality for delivery.
4. **Look at the actual PNG.** Verify Blender saved a fresh file, then open it with `view_image` after every pass. A successful exit is not visual verification. Compare against both the reference and the previous best render. Check framing, proportions, gaps, floating parts, intersections, reflections and shadows. Inspect other available angles after geometry changes. Use full-resolution crops for small details.
5. **Use the evidence.** Note what improved, what regressed and what to change next. Revert regressions selectively. Repeat without asking for approval each time. If rendering fails, diagnose the console output and retry; never evaluate a stale image. Stop when the stated visual goals are met, progress stalls, a budget is reached or user input is needed. Do not claim perfection or run indefinitely.
6. **Deliver the best version.** Ensure the saved script reproduces the chosen result. Render and inspect final full-resolution views after the last relevant edit. Report the script, backup and best PNG paths, changes and remaining mismatches.

## Windows cmd.exe example

Check the installed Blender version and adapt the executable, script, scene, camera and unused output name for each project. Run from `C:\Users\timh\Downloads\tah\3D`. The following is a preview example for the motorcycle, not a universal camera preset:

```bat
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup --python-exit-code 1 -P "motorcycle\script.py" --python-expr "import bpy; s=bpy.context.scene; s.camera=s.objects['Reference profile']; s.render.image_settings.file_format='PNG'; s.render.resolution_percentage=50; s.cycles.samples=12; s.render.filepath='C:/Users/timh/Downloads/3d_working/motorcycle_pass_001.png'; bpy.ops.render.render(write_still=True,scene=s.name)"
```

Run the script before setting render overrides because it may create a new scene. For final renders remove the preview resolution and sample overrides to use the script's quality settings. For the motorcycle's second view use `Three quarter`. If using an existing helper such as `bike_render.cmd`, read it first and verify its output path and settings. Always follow the shell command with `view_image` on the exact saved PNG.
