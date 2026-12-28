# Drawer Box Studio 4.0

[中文使用说明](README_CN.md)

Design eight laser-cut parts, place custom artwork and text, then preview individual panels or full sheets. The desktop editor runs locally. No Inkscape, server or account is required.

## Run

Use 64-bit Python 3.10 or 3.11. From the directory containing main.py, run these commands in a fresh virtual environment.

    python -m pip install -r requirements.txt
    python main.py examples/Starter.box
    python -m unittest -v

Select a panel, drag in a static SVG, PNG, JPEG or WebP file, or add text. Drag to reposition. Fit centers the layer and scales it inside the part. Use the preview selector to review sheet placement. Save a .box file to keep embedded source images and editable text. Install the same fonts when editing on another computer. Exported text becomes paths or pixels. Static SVG artwork is rasterized for engraving. Use trusted files and check the preview for unsupported SVG effects.

## Export

- Standard creates portable preview SVGs, the project and CHECK.txt.
- Laser adds individual CUT.svg and CUT_mm.dxf alternatives plus 300 dpi grayscale ENGRAVE.png for decorated parts.
- Production adds aligned full-sheet SVG cuts and raster engraving. CHANNEL.svg contains separate side-channel strokes. Confirm their intended depth and operation before use.

Use one cut format and one layout only. Never send Preview.svg as a second cut. Keep the full page origin and disable automatic trimming. DXF coordinates use millimetres. Read CHECK.txt and verify dimensions before fabrication.

The original design uses 4.8 mm stock and a 20 mm joint pitch. Start at 120 × 100 mm and 0 kerf. Use your measured full kerf only once. Compensation offsets closed boundaries by half the kerf and reduces hole radii. Open channel strokes are excluded. Unsupported sizes may generate invalid joints. Laser and Production block detected open contours, invalid holes and layer bounding-box conflicts. These checks cannot validate assembly, hardware fit, machine settings or material compatibility. Test on scrap.

## Language and hardware

Use the top selector to switch between English and Simplified Chinese. The local preference persists across sessions. Design content stays unchanged. New CHECK.txt reports follow the UI language. Native file dialogs may follow your OS.

Choose material, available sheet area and screw type independently. Material presets set example thickness only. Edit to match measured stock. Screw presets are starting dimensions, not certified tolerances. Verify hole diameter, screw length, nut pocket width, thickness and inset. Older designs use the original hardware by default.

Try 3 mm plywood with M2 × 8 or 6 mm plywood with M3 × 12. The displayed geometric bounds depend on the other dimension, diagonal lid, square panel, screw channel, kerf and 2 mm sheet margins. The 61 mm design floor remains. The editor checks screw reach and approximately 0.5 mm total stock remaining around a hole. Not every intermediate size yields valid joints. Check all panels and test the fit. Material strength and machine settings are not calculated. Individual 300 dpi images are limited to 150 megapixels.
