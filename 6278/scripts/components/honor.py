# Written by GPT-6-astra on medium reasoning on Oct 1 2026

"""Honor / Grand Park — FH-1 exterior and both interior floors.

Run this entire file in Blender's Text Editor. No add-ons or external textures.
Creates meshes, materials and optional lights in the HONOR_FH1 collection; rerunning
replaces only this script's collection. Existing scene objects are untouched.

REFERENCE / LIMITATIONS
  Supplied brochure page 1: FH-1 rendering (NOT the C-1 or I-1 finishes).
  Supplied page 2: C-1 floor plan used as a dimensional/footprint reference.
  Plan-derived: projecting 18'4\" wide garage, recessed entry, nearly square
  upper floor, 16'4\" x 8' rear lanai, rear openings and upper side openings.
  Ceiling references: ground 9'4\", upper 8'8\". Exterior widths include walls.
  Heights of openings, roof pitches and trim estimated from rendering.
  Paint colors use the exact RGB values supplied in paint_codes.md:
  Delicate White: body, secondary body/gable and all painted white trim.
  SkyDiving: front entry door. Witchcraft: garage door, shutters and brackets.
  Shutter/bracket paint placement inferred from coloring.jpeg; doors per user.
  Roof, glazing, factory window frames and hardware remain photo approximations.
  LRV values stored as metadata; appearance still depends on lighting/display.
  Right-hand garage variant: the full exterior is mirrored across X = W / 2.
  Garage is on the right and entry on the left when viewed from the street.
  Dimensions, details and paint assignments are preserved; no negative scales.
  Set RIGHT_HAND_GARAGE = False to restore the brochure's left-hand layout.
  Side/rear finishes and lanai roof are inferred, not documented elevations.
  Optional lanai extension is NOT included. User window.png revision adds a
  ground-floor side window just beyond the foot of the stairs; opening width,
  sill height and head height are inferred, not dimensioned in the supplied plan.
  First-floor increment: den, foyer, powder bath, kitchen, cafe, great room,
  service vestibule/pantry, rear garage extension and straight stair flight.
  den.png revision encloses the former leisure room with a solid rear wall
  and foyer-side inward double doors near the cafe end. Existing floor/window
  locations are retained; DEN_DOORS_OPEN controls the static door positions.
  Interior traced from honor_page-0002.jpg and fitted to the existing shell;
  small partition offsets and the entry-door alignment are adjusted to fit.
  The brochure's rear 11'4\" x 13'1\" GARAGE bay remains part of the garage.
  Interior finishes, service-room labels, cabinets and stair details inferred.
  Kitchen: open 30-inch appliance bay with a matching upper cabinet.
  Both floors have clear glazing and statically open room doors by default.
  User glazing revision: windows, sliders and shower glass use separate thin,
  double-sided alpha-blended panes for GLB / Three.js. Frames remain opaque.
  GLASS_OPACITY controls visibility; this is not physically refractive glass.
  Export full materials (not placeholders) and keep glass separate from frames.
  Transparent sorting can still show artifacts with overlapping panes; inspect
  the exported GLB from both inside and outside in the target Three.js viewer.
  Upper floor: master bedroom, upgraded master bath and separate WC, walk-in
  and reach-in closets, bedrooms 2/3 with closets, bath 2, utility, HVAC and loft.
  Upper ceiling is 8'8\" above its finished floor. All partitions, doors, floors,
  trim and fixtures mirror together with the retained FH-1 exterior openings.
  Stair extents and the upper opening follow the main plan independently: low
  rear treads pass below the floor plate, preserving the straight master/loft
  wall and full-width reach-in closet. The powder room occupies the space below
  the high front treads, with clipped partitions and a sloping ceiling. Room
  targets use wall faces before trim; see CLEAR_SPANS. Not surveyed dimensions.
  Shared floor plate and finishes have one aligned, genuinely open stairwell.
  User stair revision: carpeted treads, risers, nosings and upper landing; solid
  drywall half-walls replace the flight and loft-edge balusters/wood rails.
  Carpet color and half-wall height are placeholders adjustable below. The
  lower side closure and powder clearance are retained; both arrivals stay open.
  User flooring revision: the former upstairs oak planks are used throughout
  downstairs indoor rooms; all upstairs room floors and stairs use matching
  carpet, including upstairs bath/utility/closet floors. Shower/tub surfaces,
  garage, porch and lanai remain unchanged. No new roof or footprint.
  User masterbath.png upgrade: vanity moved to the HVAC wall, wider rear
  shower with hinged glass and no bench, rear WC with an added window, and an
  L-shaped walk-in closet. Partitions, doors and floor masks revised together.
  Existing shower window recentered; prior guest double vanity and added side
  windows retained. Upgrade dimensions and opening heights are inferred.
  User shower-floor revision: modeled 2 x 2 inch tiles with recessed grout
  replace the insert pan. Gentle slopes meet a central drain grate; colors,
  grout width, slope and grate dimensions are inferred. Shower door stays closed.
  User master bedroom ceiling revision: centered upward-recessed tray above
  the main sleeping area; 12-inch rise is inferred; 3-foot border user specified.
  Closet/entry ceilings and roof remain unchanged; cutaway hides the tray too.
  Refrigerator and laundry appliances are optional and disabled;
  utility connections/HVAC are inferred.
  SECOND_FLOOR_CUTAWAY omits main roof/soffits and upper ceiling for inspection;
  restore False and rerun before a complete-house export. No loose furniture
  is added. Interior finishes and equipment details are inferred.
  Source reviewed only; execute and inspect in Blender before final export.

Coordinates: meters; X left/right, +Y toward rear, +Z up. Front faces -Y.
Designed for Blender 3.6+ using direct mesh creation, not context-sensitive ops.
No cameras, ground plane, landscaping or world changes. Set ENABLE_REAL_LIGHTING
False and rerun for mesh-only exports without fixture emission.
Lit Principled materials are the default; lighting reveals siding and shingles.
Retains the selected base colors, including the #C6C6C6 house paint override.
Sets scene-wide Standard/sRGB color management; no companion script required.
Appearance varies with lighting. All generated materials use lit Principled shaders.
"""

import math
import random
import bpy
import bmesh
from mathutils import Vector


# --------------------------- adjustable dimensions ---------------------------
COLLECTION_NAME = 'HONOR_FH1'
TAG = 'honor_fh1_generated'
RIGHT_HAND_GARAGE = True         # viewed from the street; False restores brochure layout
W = 10.06
GARAGE_W = 5.97
FRONT = 6.24                     # front of two-story main block
BACK = 17.04
PORCH_FRONT = 4.92
LANAI_W = 4.98
LANAI_D = 2.4384
FF = 0.18
UPPER_FLOOR = 3.35
UPPER_EAVE = 6.18
GARAGE_EAVE = 3.04
ROOF_EAVE = 6.30
OVERHANG = 0.38
MAIN_PITCH = 0.42
LOW_EAVE = 3.18
GARAGE_PITCH = 0.49
PORCH_PITCH = 0.42
SIDING_EXPOSURE = 0.165
MODEL_SHINGLES = True            # actual clipped, overlapping shingle geometry
SHINGLE_WIDTH = 0.305
SHINGLE_EXPOSURE = 0.33  # estimated Saxony slate course
SEED = 1701

# GLB / Three.js glazing: lightweight alpha blending, not refractive glass.
# 0 = invisible, 1 = opaque. Keep a faint tint so the panes remain visible.
GLASS_OPACITY = 0.12  # Legacy metadata only; glazing materials are now opaque.
GLASS_RGB = (0.88, 0.95, 0.98)
GLASS_ROUGHNESS = 0.08
assert 0.0 <= GLASS_OPACITY < 1.0
assert all(0.0 <= channel <= 1.0 for channel in GLASS_RGB)
assert 0.0 <= GLASS_ROUGHNESS <= 1.0

# First-floor increment. Coordinates below use the brochure's LEFT-garage frame;
# Geometry.finish() mirrors the entire house/interior together exactly once.
BUILD_FIRST_FLOOR = True
BUILD_FIRST_FLOOR_CEILINGS = True  # Upper-floor support remains when floor 2 is on
BUILD_FIRST_FLOOR_FIXTURES = True  # Kitchen, pantry shelves and powder fixtures
TRASH_OPEN = 0.0                 # 0 closed, 1 fully extended into the working aisle
ENABLE_REAL_LIGHTING = True      # False for mesh-only walkthrough exports
UNDER_CABINET_STRENGTH = 32.0   # 0 turns off the strips
RECESSED_WATTS = 9.0             # Blender light power per downlight
GARAGE_LED_WATTS = 32.0          # per 48-inch fixture
COACH_WATTS = 12.0               # Per garage lantern
BUILD_LIGHT_TRIM = True          # Ceiling fixtures and under-cabinet strips
BUILD_COACH_LIGHTS = True        # Pair marked at the garage on the electrical plan
assert 0 <= TRASH_OPEN <= 1
FIRST_FLOOR_REFRIGERATOR = False  # Brochure marks the refrigerator optional
FIRST_FLOOR_OPEN_DOORS = True     # Static open leaves for walkthrough access
FIRST_FLOOR_CLEAR_GLASS = True    # Ground-floor glazing; upper switch is separate
INTERIOR_WALL_T = 0.115
INTERIOR_FLOOR_Z = FF + 0.018
INTERIOR_CEILING_Z = INTERIOR_FLOOR_Z + (9 + 4 / 12) * 0.3048
# Traced from honor_page-0002.jpg and fitted to the existing exterior footprint.
# These partitions/finishes are visual approximations, not construction drawings.
# Brochure targets are clear wall-face spans (not casing or baseboard).
INCH = 0.0254
LINING = 0.205
GARAGE_SIDE = (GARAGE_W - 220 * INCH) / 2  # inferred side assemblies, including finish
HALF_WALL = INTERIOR_WALL_T / 2
DEN_SIDE_T = 0.095  # inferred den/foyer divider
GARAGE_EXTENSION_X = LINING + 136 * INCH + HALF_WALL
GARAGE_BAY_END = 0.135 + 241 * INCH  # rear of door recess to rear of main bay
MUD_WALL_Y = GARAGE_BAY_END + 157 * INCH + 0.095
DEN_REAR_Y = FRONT + LINING + 148 * INCH + HALF_WALL  # den/cafe boundary
SERVICE_REAR_Y = BACK - LINING - 186 * INCH - HALF_WALL
FOYER_X = GARAGE_EXTENSION_X + HALF_WALL + 140 * INCH + DEN_SIDE_T / 2
# den.png: enclose the former leisure room; double doors open into the den
# near the cafe end of the foyer. Width/height inferred to fit the existing shell.
DEN_DOOR_WIDTH = 1.50
DOOR_HEIGHT = 96 * INCH
DOOR_OPENING = DOOR_HEIGHT + 0.04  # jamb, floor and operating clearance
DEN_DOOR_HEIGHT = DOOR_OPENING
DEN_DOOR_REAR_MARGIN = 0.20
DEN_DOORS_OPEN = True            # Static 90-degree inward leaves; False closes both
DEN_DOOR_Y1 = DEN_REAR_Y - DEN_DOOR_REAR_MARGIN
DEN_DOOR_Y0 = DEN_DOOR_Y1 - DEN_DOOR_WIDTH
assert FRONT + 0.205 < DEN_DOOR_Y0 < DEN_DOOR_Y1 < DEN_REAR_Y
assert 0.10 < DEN_DOOR_WIDTH / 2 - 0.027
assert DEN_DOOR_HEIGHT < INTERIOR_CEILING_Z - INTERIOR_FLOOR_Z
STAIR_X0 = FOYER_X + DEN_SIDE_T / 2 + 55 * INCH + HALF_WALL
STAIR_X1 = W - LINING
STAIR_Y0, STAIR_Y1 = 7.55, 12.07  # upper/front arrival to lower/rear foot, traced from plan
# window.png: first-floor side window just beyond the lower/rear stair foot.
# X = W in the brochure frame; the house-wide mirror puts it on the left.
# Opening dimensions and sill height are inferred from the supplied plan.
STAIR_WINDOW_WIDTH = 1.00
STAIR_WINDOW_FRONT_GAP = 0.30
STAIR_WINDOW_Y = STAIR_Y1 + STAIR_WINDOW_FRONT_GAP + STAIR_WINDOW_WIDTH / 2
STAIR_WINDOW_SILL_Z = INTERIOR_FLOOR_Z + 0.60
STAIR_WINDOW_HEIGHT = 1.52
assert STAIR_WINDOW_WIDTH > 0 and STAIR_WINDOW_HEIGHT > 0
assert STAIR_WINDOW_FRONT_GAP > 0.115
assert STAIR_WINDOW_Y + STAIR_WINDOW_WIDTH / 2 + 0.115 < BACK - 0.205
assert INTERIOR_FLOOR_Z + 0.10 < STAIR_WINDOW_SILL_Z - 0.065
assert STAIR_WINDOW_SILL_Z + STAIR_WINDOW_HEIGHT + 0.095 < INTERIOR_CEILING_Z
STAIR_RISERS = 18               # Inferred vertical fit; not a construction specification
STAIR_SOFFIT_THICKNESS = 0.12
# User revision: carpeted stairs and solid drywall instead of open balusters.
# Color and half-wall height are visual placeholders, not confirmed selections.
STAIR_CARPET_RGB = (0.69, 0.67, 0.63)
STAIR_DRYWALL_HEIGHT = 1.02
assert STAIR_DRYWALL_HEIGHT > 0
assert isinstance(STAIR_RISERS, int) and STAIR_RISERS > 1
assert STAIR_SOFFIT_THICKNESS > 0.025
POWDER_REAR_Y = 8.68             # Powder room extends beneath the high end of the flight
assert 0 < GARAGE_EXTENSION_X < GARAGE_W < FOYER_X < STAIR_X0 < STAIR_X1 < W
assert FRONT < DEN_REAR_Y < SERVICE_REAR_Y < BACK
assert INTERIOR_FLOOR_Z < INTERIOR_CEILING_Z < UPPER_FLOOR


# Second floor uses the same unmirrored brochure frame as the first floor.
BUILD_SECOND_FLOOR = True
BUILD_SECOND_FLOOR_CEILINGS = True
BUILD_SECOND_FLOOR_FIXTURES = True
SECOND_FLOOR_OPEN_DOORS = True
SECOND_FLOOR_CLEAR_GLASS = True
SECOND_FLOOR_LAUNDRY_APPLIANCES = False  # Brochure labels washer/dryer optional
SECOND_FLOOR_CUTAWAY = False     # True omits main roof/soffits and upper ceiling
SECOND_FLOOR_Z = UPPER_FLOOR + 0.018
SECOND_CEILING_Z = SECOND_FLOOR_Z + (8 + 8 / 12) * 0.3048
# The low rear steps are beneath the upper floor, not inside its opening.
# This keeps the master/loft boundary straight, as drawn in the main plan.
UP_MASTER_FRONT = FRONT + LINING + 192 * INCH + HALF_WALL
STAIR_HOLE = (STAIR_X0 - 0.01, STAIR_Y0, STAIR_X1 + 0.02,
              UP_MASTER_FRONT - HALF_WALL - 0.01)
STAIR_LANDING = (STAIR_X0, STAIR_Y0 - 0.90, STAIR_X1, STAIR_Y0)
# Size bedrooms to closet fronts. Loft width ends at the guard's near face.
UP_BED_X = LINING + 134 * INCH + HALF_WALL
UP_SUITE_X = W - LINING - 165 * INCH - HALF_WALL
UP_BATH2_X = STAIR_HOLE[0] - INTERIOR_WALL_T - 132 * INCH - HALF_WALL
UP_BED2_REAR = FRONT + LINING + 130 * INCH + HALF_WALL
UP_BED3_REAR = 14.60
UP_BED3_CLOSET_REAR = UP_BED3_REAR - 129 * INCH - INTERIOR_WALL_T
UP_CLOSET_SPLIT = (UP_BED2_REAR + UP_BED3_CLOSET_REAR) / 2
UP_HALL_REAR = UP_BED2_REAR + 1.10
UP_UTILITY_REAR = 12.85
UP_HVAC_REAR = 13.95
# masterbath.png upgrade: rear WC beside the widened rear shower.
# Coordinates remain in the unmirrored brochure frame; dimensions inferred.
UP_MASTER_WC_FRONT = 15.95
UP_MASTER_WC_X = 1.65
UP_MASTER_SHOWER_FRONT = UP_MASTER_WC_FRONT
UP_MASTER_SHOWER_WINDOW_X = (UP_BED_X + UP_SUITE_X) / 2
UP_MASTER_WC_WINDOW_X = (UP_MASTER_WC_X + UP_BED_X) / 2
UP_MASTER_BATH_WINDOW_Z = 5.07
UP_MASTER_BATH_WINDOW_H = 0.69
UP_WIC_X = 2.55                 # Upgrade: closet entry jogs around the rear WC
UP_REACHIN_X = 2.42
UP_MASTER_CLOSET_X = 6.85
UP_MASTER_CLOSET_END_X = W - 0.205
UP_MASTER_CLOSET_REAR = BACK - LINING - 181 * INCH - HALF_WALL
# User revision: central upward-recessed tray over the main sleeping area.
# Border is user specified; rise is inferred; closet and entry remain flat.
MASTER_CEILING_RECESS_RISE = 0.3048   # 12 inches above the existing ceiling
MASTER_CEILING_BORDER = 0.9144        # 3-foot perimeter at the existing height
assert MASTER_CEILING_RECESS_RISE > 0.10
assert MASTER_CEILING_BORDER > 0.025
# window_upstairs.png: master bedroom side window just rearward of the closet.
# Built on X = W; mirrors to the left exterior wall with RIGHT_HAND_GARAGE.
# Position inferred from the plan; size/sill match the existing master windows.
MASTER_SIDE_WINDOW_Y = UP_MASTER_CLOSET_REAR + 0.90
MASTER_SIDE_WINDOW_WIDTH = 0.94
MASTER_SIDE_WINDOW_SILL_Z = 4.23
MASTER_SIDE_WINDOW_HEIGHT = 1.68
assert MASTER_SIDE_WINDOW_WIDTH > 0 and MASTER_SIDE_WINDOW_HEIGHT > 0
assert (MASTER_SIDE_WINDOW_Y - MASTER_SIDE_WINDOW_WIDTH / 2 - 0.115
        > UP_MASTER_CLOSET_REAR + INTERIOR_WALL_T / 2)
assert MASTER_SIDE_WINDOW_Y + MASTER_SIDE_WINDOW_WIDTH / 2 + 0.115 < BACK - 0.205
assert SECOND_FLOOR_Z + 0.10 < MASTER_SIDE_WINDOW_SILL_Z - 0.065
assert MASTER_SIDE_WINDOW_SILL_Z + MASTER_SIDE_WINDOW_HEIGHT + 0.095 < SECOND_CEILING_Z
PLAN_REFERENCE_IMAGE = r'C:\Users\timh\Downloads\ilovepdf_pages-to-jpg\honor_page-0002.jpg'
assert SECOND_FLOOR_Z < SECOND_CEILING_Z < UPPER_EAVE
assert UP_BED_X < UP_BATH2_X < UP_SUITE_X < UP_MASTER_CLOSET_X < UP_MASTER_CLOSET_END_X
assert FRONT + 0.205 < STAIR_LANDING[1] < STAIR_HOLE[1] < STAIR_HOLE[3] < BACK - 0.205
assert STAIR_HOLE[3] + INTERIOR_WALL_T / 2 < UP_MASTER_FRONT
assert STAIR_Y0 < POWDER_REAR_Y < STAIR_HOLE[3] < STAIR_Y1
assert UP_MASTER_CLOSET_REAR < UP_BED3_REAR < UP_MASTER_WC_FRONT < BACK - 0.205
assert 0.205 < UP_MASTER_WC_X < UP_WIC_X < UP_BED_X < UP_SUITE_X
assert UP_HVAC_REAR + 0.09 + 0.59 < 14.90  # Vanity ends before bedroom doorway
assert 14.90 + 0.80 + 0.06 < UP_MASTER_SHOWER_FRONT
assert UP_MASTER_WC_X + 0.96 + 0.82 < UP_BED_X - 0.06
assert UP_BED3_REAR + 0.46 + 0.78 < UP_MASTER_WC_FRONT - 0.06
assert UP_MASTER_WC_FRONT + INTERIOR_WALL_T / 2 + 0.025 + 0.766 < BACK - 0.205
assert UP_MASTER_BATH_WINDOW_Z > SECOND_FLOOR_Z + 0.10
assert UP_MASTER_BATH_WINDOW_Z + UP_MASTER_BATH_WINDOW_H + 0.095 < SECOND_CEILING_Z


def stair_underside_z(y):
    """Continuous sloping underside, independent of the stepped walking surface."""
    rise = (SECOND_FLOOR_Z - INTERIOR_FLOOR_Z) / STAIR_RISERS
    going = (STAIR_Y1 - STAIR_Y0) / (STAIR_RISERS - 1)
    return max(INTERIOR_FLOOR_Z,
               INTERIOR_FLOOR_Z + (STAIR_Y1 - y) * rise / going - STAIR_SOFFIT_THICKNESS)


def under_stair_ceiling(y):
    return min(INTERIOR_CEILING_Z, stair_underside_z(y))


# Wall faces, excluding trim. Foyer depth ends at the open cafe transition.
CLEAR_SPANS = {
    'Den': (FOYER_X - DEN_SIDE_T / 2 - GARAGE_EXTENSION_X - HALF_WALL,
            DEN_REAR_Y - HALF_WALL - FRONT - LINING),
    'Foyer width': (STAIR_X0 - HALF_WALL - FOYER_X - DEN_SIDE_T / 2,),
    'Garage': (GARAGE_W - 2 * GARAGE_SIDE, GARAGE_BAY_END - 0.135),
    'Rear bay': (GARAGE_EXTENSION_X - HALF_WALL - LINING, MUD_WALL_Y - 0.095 - GARAGE_BAY_END),
    'Kitchen depth': (BACK - LINING - SERVICE_REAR_Y - HALF_WALL,),
    'Bedroom 2': (UP_BED_X - HALF_WALL - LINING, UP_BED2_REAR - HALF_WALL - FRONT - LINING),
    'Bedroom 3': (UP_BED_X - HALF_WALL - LINING, UP_BED3_REAR - UP_BED3_CLOSET_REAR - INTERIOR_WALL_T),
    'Master': (W - LINING - UP_SUITE_X - HALF_WALL, BACK - LINING - UP_MASTER_CLOSET_REAR - HALF_WALL),
    'Loft': (STAIR_HOLE[0] - INTERIOR_WALL_T - UP_BATH2_X - HALF_WALL,
             UP_MASTER_FRONT - HALF_WALL - FRONT - LINING),
}
for room, inches in {'Den': (140, 148), 'Foyer width': (55,), 'Garage': (220, 241),
                     'Rear bay': (136, 157),
                     'Kitchen depth': (186,), 'Bedroom 2': (134, 130), 'Bedroom 3': (134, 129),
                     'Master': (165, 181), 'Loft': (132, 192)}.items():
    assert all(abs(m / INCH - target) < 0.01 for m, target in zip(CLEAR_SPANS[room], inches)), room
assert STAIR_X1 - STAIR_X0 - HALF_WALL >= 36 * INCH
assert UP_BATH2_X - UP_BED_X - INTERIOR_WALL_T > 1.55

# Geometric sanity checks, not building-code or structural certification.
# Evaluate before clearing the previously generated collection.
_stair_rise = (SECOND_FLOOR_Z - INTERIOR_FLOOR_Z) / STAIR_RISERS
_stair_going = (STAIR_Y1 - STAIR_Y0) / (STAIR_RISERS - 1)
_stair_edge_step = math.floor((STAIR_Y1 - STAIR_HOLE[3]) / _stair_going) + 1
STAIR_REAR_CLEARANCE = (INTERIOR_CEILING_Z - INTERIOR_FLOOR_Z
                        - _stair_edge_step * _stair_rise)
assert STAIR_REAR_CLEARANCE > 2.0, 'Upper floor intrudes into stair headroom'
assert under_stair_ceiling(POWDER_REAR_Y + INTERIOR_WALL_T / 2) - INTERIOR_FLOOR_Z > 2.0


# ------------------------------ safe ownership -------------------------------
def clear_owned_collection():
    old = bpy.data.collections.get(COLLECTION_NAME)
    if old is not None:
        if not old.get(TAG):
            raise RuntimeError('An unowned HONOR_FH1 collection exists; rename it first.')
        for obj in list(old.all_objects):
            data = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            if isinstance(data, bpy.types.Mesh) and data.users == 0:
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Light) and data.get(TAG) and data.users == 0:
                bpy.data.lights.remove(data)
        bpy.data.collections.remove(old)
    for mat in list(bpy.data.materials):
        if mat.get(TAG) and mat.users == 0:
            bpy.data.materials.remove(mat)


clear_owned_collection()
COL = bpy.data.collections.new(COLLECTION_NAME)
COL[TAG] = True
bpy.context.scene.collection.children.link(COL)
COL['reference'] = 'Honor brochure FH-1 rendering; C-1 plan for approximate footprint'
COL['units'] = 'Geometry is in meters; scene unit settings are not modified'
COL['accuracy_note'] = 'Roof pitches and unseen elevations are inferred, not surveyed'
COL['garage_side_from_street'] = 'right' if RIGHT_HAND_GARAGE else 'left'
COL['floor_plan_reference_image'] = PLAN_REFERENCE_IMAGE
COL['floor_plan_variant'] = 'C-1 with masterbath.png upgrade; FH-1 exterior, mirror and prior customizations retained'
COL['master_bath_reference_image'] = r'C:\Users\timh\Downloads\masterbath.png'
COL['master_bath_upgrade'] = 'HVAC-wall double vanity; wider rear shower; rear WC and extra window; L-shaped closet'
COL['master_bath_dimension_note'] = 'Fitted to the existing shell from supplied plan; dimensions and fixture details inferred'
# Published areas are source annotations, not measurements of this fitted mesh.
for area_name, sqft in (('first_floor', 1017), ('second_floor', 1126),
                         ('living', 2143), ('garage', 566), ('lanai', 131),
                         ('entry', 53), ('total', 2893)):
    COL['brochure_' + area_name + '_area_sqft'] = sqft
COL['brochure_area_note'] = 'Source labels only; not calculated mesh areas'
COL['stair_rear_clearance_m'] = STAIR_REAR_CLEARANCE
COL['stair_finish'] = 'User requested carpet on treads, risers and upper landing; color inferred'
COL['stair_separator'] = 'User requested solid drywall instead of open balusters'
COL['stair_drywall_height_m'] = STAIR_DRYWALL_HEIGHT
COL['glazing_finish'] = 'Separate double-sided alpha-blended panes; opaque frames; GLB / Three.js target'
COL['glazing_opacity'] = GLASS_OPACITY


# Always use lit Principled materials to reveal siding and shingle geometry.
CONFIGURE_COLOR_MANAGEMENT = True

if CONFIGURE_COLOR_MANAGEMENT:
    scene = bpy.context.scene
    scene.display_settings.display_device = 'sRGB'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    scene.view_settings.use_curve_mapping = False
    if hasattr(scene.view_settings, 'use_white_balance'):
        scene.view_settings.use_white_balance = False


def linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(name, rgb, roughness=0.65, noise=0.0, metallic=0.0):
    mat = bpy.data.materials.new('Honor | ' + name)
    mat[TAG] = True
    mat.use_nodes = True
    rgba = tuple(linear(c) for c in rgb) + (1.0,)
    mat.diffuse_color = rgba
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = rgba
    # Preserve existing flat finishes except for selected upgrade materials.
    if metallic == 1 or name.startswith(('near black factory', 'White glazed')):
        bsdf.inputs['Metallic'].default_value = metallic
        bsdf.inputs['Roughness'].default_value = roughness
    return mat


def transparent_glass_material():
    """Legacy helper name; glazing now uses an opaque flat-color material."""
    mat = material('Glass | transparent GLB glazing', GLASS_RGB)
    mat['honor_glazing'] = True
    mat['finish_note'] = 'Opaque solid Base Color; no alpha or transmission customization'
    return mat


# Paint RGB values transcribed from paint_codes.md; no external file needed.
# Treat the supplied 8-bit RGB values as sRGB. material() converts them to linear
# exactly once. LRV is retained as reference metadata, NOT a brightness multiplier.
# SkyDiving on entry / Witchcraft on garage follow the user's recollection.
# Witchcraft on shutters and gable brackets is inferred from coloring.jpeg.
# Roofing, glazing, factory window frames and hardware retain photo-based colors.
# Preserve dimensions and roof profiles; RIGHT_HAND_GARAGE controls mirroring.
PAINT_CODES = {
    'Delicate White': {'rgb': (198, 198, 198), 'lrv': 88},  # User override: #C6C6C6; LRV is original reference only
    'SkyDiving': {'rgb': (198, 214, 215), 'lrv': 65},
    'Witchcraft': {'rgb': (71, 76, 80), 'lrv': 7},
}


def paint(name, color, roughness=0.65, noise=0.0):
    spec = PAINT_CODES[color]
    rgb = tuple(channel / 255.0 for channel in spec['rgb'])
    mat = material(color + ' | ' + name, rgb, roughness, noise)
    mat['paint_name'] = color
    mat['paint_srgb_8bit'] = list(spec['rgb'])
    mat['paint_lrv_reference'] = spec['lrv']
    mat['paint_source'] = 'User-supplied paint_codes.md'
    return mat


M = {
    'siding': paint('lap siding', 'Delicate White', noise=0.001),
    'stucco': paint('stucco body', 'Delicate White', noise=0.007),
    'gable': paint('secondary body and gable boards', 'Delicate White', noise=0.001),
    'trim': paint('trim, fascia, columns and casing', 'Delicate White', 0.52),
    'blue': paint('shutters', 'Witchcraft', 0.53),
    'blue_edge': paint('shutter battens and braces', 'Witchcraft', 0.53),
    'door': paint('front entry door', 'SkyDiving', 0.53),
    'brackets': paint('gable brackets', 'Witchcraft', 0.54),
    'wood': material('near black factory window frames', (0.14, 0.155, 0.17), 0.34, metallic=0.48),
    'garage': paint('garage door', 'Witchcraft', 0.57),
    'panel': paint('garage raised panels', 'Witchcraft', 0.54),
    'recess': material('neutral dark panel and sash recesses', (0.12, 0.135, 0.15), 0.76),
    'glass': material('opaque dark reflective exterior glazing', (0.115, 0.17, 0.18), 0.16, metallic=0.35),
    'clear_glass': transparent_glass_material(),
    'concrete': material('foundation and porch slab', (0.61, 0.60, 0.55), noise=0.003),
    'roofbase': material('dark charcoal roof underlay', (0.18, 0.185, 0.195), 0.88),
    'chrome': material('Polished chrome', (.94, .96, .99), .15, metallic=1),
    'tile_white': material('White glazed wall tile', (.97, .97, .97), .28),
    'tile_joint': material('Light gray grout', (.76, .77, .78)),
    'metal': material('black door hardware', (0.105, 0.115, 0.125), 0.3, metallic=0.75),
}
SHINGLES = [material('Saxony Slate dark charcoal blend %02d' % i,
                    (0.39 * f, 0.398 * f, 0.408 * f), 0.9, noise=0.0015)
            for i, f in enumerate((.89, .93, .97, 1.0, 1.03, 1.065, 1.10))]


# Subtle stone variation in object space keeps adjacent roof planes consistent.
for slate in SHINGLES:
    tree = slate.node_tree
    tex = tree.nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 9
    tex.inputs['Detail'].default_value = 5
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    for stop, factor in zip(ramp.color_ramp.elements, (.66, 1.34)):
        stop.color = tuple(c * factor for c in slate.diffuse_color[:3]) + (1,)
    tree.links.new(tree.nodes.new('ShaderNodeTexCoord').outputs['Object'], tex.inputs['Vector'])
    tree.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    tree.links.new(ramp.outputs['Color'], tree.nodes.get('Principled BSDF').inputs['Base Color'])

# Interior finishes are shared by both floors, not additional exterior paints.
if BUILD_FIRST_FLOOR or BUILD_SECOND_FLOOR:
    M.update({
        'int_wall': material('Interior | warm off-white drywall - inferred', (0.88, 0.87, 0.83), 0.83),
        'int_trim': material('Interior | white doors and millwork - inferred', (0.94, 0.935, 0.91), 0.56),
        'int_ceiling': material('Interior | matte white ceiling', (0.93, 0.93, 0.90), 0.92),
        'int_tile': material('Interior | warm light tile - inferred', (0.76, 0.74, 0.68), 0.55),
        'int_grout': material('Interior | fine warm grout', (0.57, 0.55, 0.50), 0.88),
        'int_wood': material('Interior | pale oak floors and cabinetry - inferred', (0.64, 0.51, 0.36), 0.65),
        'int_carpet': material('Interior | upstairs and stair carpet - neutral color placeholder',
                               STAIR_CARPET_RGB, 0.98, noise=0.002),
        'int_counter': material('Interior | pale stone worktop - inferred', (0.88, 0.875, 0.84), 0.34),
        'int_ceramic': material('Interior | white sanitary ceramic', (0.94, 0.95, 0.93), 0.22),
        'int_steel': material('Interior | brushed appliance steel', (0.60, 0.62, 0.64), 0.30, metallic=0.8),
        'int_dark': material('Interior | appliance glass and recesses', (0.06, 0.075, 0.08), 0.24),
        'int_glass': M['clear_glass'],  # Same export-friendly glazing indoors and out.
    })


# ------------------------------- mesh utilities ------------------------------
class Geometry:
    """Batch disconnected solids into one named mesh; avoids thousands of objects."""
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.indices = []

    def face(self, points, material_index=0):
        if len(points) < 3:
            return
        k = len(self.vertices)
        self.vertices.extend(tuple(p) for p in points)
        self.faces.append(tuple(range(k, k + len(points))))
        self.indices.append(material_index)

    def prism(self, ring, offset, material_index=0):
        ring = [Vector(p) for p in ring]
        if len(ring) < 3:
            return
        off = Vector(offset)
        upper = [p + off for p in ring]
        k, n = len(self.vertices), len(ring)
        self.vertices.extend(tuple(p) for p in ring + upper)
        self.faces.append(tuple(k + i for i in reversed(range(n))))
        self.faces.append(tuple(k + n + i for i in range(n)))
        self.indices.extend([material_index, material_index])
        for i in range(n):
            j = (i + 1) % n
            self.faces.append((k + i, k + j, k + n + j, k + n + i))
            self.indices.append(material_index)

    def box(self, lo, hi, material_index=0):
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        if min(x1 - x0, y1 - y0, z1 - z0) <= 0.000001:
            return
        self.prism([(x0, y0, z0), (x1, y0, z0),
                    (x1, y1, z0), (x0, y1, z0)], (0, 0, z1 - z0), material_index)

    def finish(self, name, materials, bevel=0.0):
        if not self.faces:
            return None
        if not isinstance(materials, (list, tuple)):
            materials = [materials]
        # All builders emit world-aligned coordinates. Mirror at this one output
        # point so roofs, openings, trim, hardware and lanai stay in registration.
        # Bake X -> W - X into mesh data, not a negative object scale. Reverse
        # winding for the reflection, then run the normal correction below.
        vertices, faces = self.vertices, self.faces
        if RIGHT_HAND_GARAGE:
            vertices = [(W - x, y, z) for x, y, z in self.vertices]
            faces = [tuple(reversed(face)) for face in self.faces]
            side_names = {'left': 'right', 'right': 'left',
                          'Left': 'Right', 'Right': 'Left'}
            name = ' '.join(side_names.get(word, word) for word in name.split(' '))
        mesh = bpy.data.meshes.new(name + ' mesh')
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        for mat in materials:
            mesh.materials.append(mat)
        for poly, index in zip(mesh.polygons, self.indices):
            poly.material_index = index
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        obj[TAG] = True
        COL.objects.link(obj)
        if bevel:
            modifier = obj.modifiers.new('small real-world edge radii', 'BEVEL')
            modifier.width = bevel
            modifier.segments = 2
        return obj


def box(name, lo, hi, mat, bevel=0.0):
    g = Geometry()
    g.box(lo, hi)
    return g.finish(name, mat, bevel)


def glass_panel(name, points):
    """One double-sided sheet per object, mirrored by Geometry.finish()."""
    assert len(points) == 4
    g = Geometry()
    g.face(points)
    obj = g.finish(name, M['clear_glass'])
    # Center each pane's origin without changing its world-space placement.
    # Keep panes separate from opaque frames for transparent-object sorting.
    center = sum((v.co for v in obj.data.vertices), Vector((0, 0, 0))) / len(obj.data.vertices)
    for vertex in obj.data.vertices:
        vertex.co -= center
    obj.location = center
    obj.data.update()
    obj['honor_glazing'] = True
    obj['finish'] = 'Transparent glazing; glTF alpha blend'
    obj['glass_opacity'] = GLASS_OPACITY
    if hasattr(obj, 'visible_shadow'):
        obj.visible_shadow = False
    return obj


def beam(name, a, b, width, depth, mat):
    # Explicit basis keeps fascia height vertical and brace depth out of plane.
    a, b = Vector(a), Vector(b)
    direction = b - a
    if direction.length < 1e-7:
        return None
    axis = direction.normalized()
    up = Vector((0, 0, 1))
    wide = up - axis * up.dot(axis)
    if wide.length < 1e-7:
        wide = Vector((1, 0, 0))
    wide.normalize()
    thick = axis.cross(wide).normalized()
    w, d = wide * width / 2, thick * depth / 2
    g = Geometry()
    g.prism([a - w - d, a + w - d, a + w + d, a - w + d], direction)
    return g.finish(name, mat)


class Facade:
    def __init__(self, name, origin, tangent, normal, length):
        self.name = name
        self.origin = Vector((origin[0], origin[1], 0))
        self.u = Vector((tangent[0], tangent[1], 0))
        self.n = Vector((normal[0], normal[1], 0))
        self.length = length

    def p(self, u, depth, z):
        return self.origin + self.u * u + self.n * depth + Vector((0, 0, z))

    def solid(self, geo, u0, u1, d0, d1, z0, z1, index=0):
        if min(u1 - u0, d1 - d0, z1 - z0) <= 0.000001:
            return
        geo.prism([self.p(u0, d0, z0), self.p(u1, d0, z0),
                   self.p(u1, d1, z0), self.p(u0, d1, z0)],
                  (0, 0, z1 - z0), index)

    def part(self, name, u0, u1, d0, d1, z0, z1, mat, bevel=0.0):
        g = Geometry()
        self.solid(g, u0, u1, d0, d1, z0, z1)
        return g.finish(self.name + ' | ' + name, mat, bevel)


def opening(name, center, width, bottom, height, kind='window', shutters=False):
    return dict(name=name, u=center, w=width, z=bottom, h=height,
                kind=kind, shutters=shutters)


def intervals_without_openings(length, openings, z0, z1):
    spans = [(0.0, length)]
    for op in openings:
        if z1 <= op['z'] + 1e-7 or z0 >= op['z'] + op['h'] - 1e-7:
            continue
        a, b = op['u'] - op['w'] / 2, op['u'] + op['w'] / 2
        result = []
        for l, r in spans:
            if b <= l or a >= r:
                result.append((l, r))
            else:
                if a > l:
                    result.append((l, a))
                if b < r:
                    result.append((b, r))
        spans = result
    return spans


def wall(facade, bottom, top, openings=(), lap=False, inside=LINING,
         butt=(False, False), lining_ends=(False, False)):
    # A through wall owns the corner. Stop perpendicular cores against it,
    # without shifting facade coordinates, windows, doors or exterior cladding.
    def span(l, r, depth, ends):
        return (max(l, depth) if ends[0] else l,
                min(r, facade.length-depth) if ends[1] else r)

    # Only the two blank garage returns have a nonstandard inside face.
    core = inside - 0.015
    assert core > 0 and (inside == LINING or not openings)
    # Shell subdivided at opening boundaries: genuine recesses, no wall over glass.
    levels = sorted(set([bottom, top] + [max(bottom, min(top, v))
                    for op in openings for v in (op['z'], op['z'] + op['h'])]))
    geo = Geometry()
    for low, high in zip(levels[:-1], levels[1:]):
        for l, r in intervals_without_openings(facade.length, openings, low, high):
            facade.solid(geo, *span(l, r, core, butt), -core, 0, low, high)
    geo.finish(facade.name + ' | closed exterior shell', M['siding'] if lap else M['stucco'])
    ground_level = bottom < UPPER_FLOOR - 0.1
    lined = BUILD_FIRST_FLOOR if ground_level else BUILD_SECOND_FLOOR
    floor_z = INTERIOR_FLOOR_Z if ground_level else SECOND_FLOOR_Z
    ceiling_z = INTERIOR_CEILING_Z if ground_level else SECOND_CEILING_Z
    if lined:
        # Both stories get lining and trim with genuine window/door openings.
        lining, skirting = Geometry(), Geometry()
        for low, high in zip(levels[:-1], levels[1:]):
            low, high = max(low, floor_z), min(high, ceiling_z)
            if high <= low:
                continue
            for l, r in intervals_without_openings(facade.length, openings, low, high):
                l, r = span(l, r, core, butt)
                facade.solid(lining, *span(l, r, LINING, lining_ends), -inside, -core, low, high)
        for l, r in intervals_without_openings(facade.length, openings,
                                               floor_z, floor_z + 0.10):
            l, r = span(l, r, LINING + .013, butt)
            facade.solid(skirting, *span(l, r, LINING, lining_ends), -inside - 0.013, -inside,
                         floor_z, floor_z + 0.10)
        lining.finish('Interior | ' + facade.name + ' drywall lining', M['int_wall'])
        skirting.finish('Interior | ' + facade.name + ' baseboard', M['int_trim'])
        for op in openings:
            a, b = op['u'] - op['w'] / 2, op['u'] + op['w'] / 2
            z, t = op['z'], op['z'] + op['h']
            trim = Geometry()
            facade.solid(trim, a - 0.065, a, -0.22, -0.19, z, t + 0.065)
            facade.solid(trim, b, b + 0.065, -0.22, -0.19, z, t + 0.065)
            facade.solid(trim, a, b, -0.22, -0.19, t, t + 0.065)
            if op['kind'] == 'window':
                facade.solid(trim, a - 0.065, b + 0.065, -0.245, -0.06, z - 0.035, z)
            trim.finish('Interior | ' + facade.name + ' | ' + op['name'] + ' casing', M['int_trim'])
    if lap:
        boards = Geometry()
        z = bottom
        while z < top - 1e-6:
            end = min(z + SIDING_EXPOSURE, top)
            cuts = sorted(set([z, end] + [v for v in levels if z < v < end]))
            for low, high in zip(cuts[:-1], cuts[1:]):
                dlow = 0.035 - 0.026 * (low - z) / SIDING_EXPOSURE
                dhigh = 0.035 - 0.026 * (high - z) / SIDING_EXPOSURE
                for l, r in intervals_without_openings(facade.length, openings, low, high):
                    profile = [facade.p(l, 0.003, low), facade.p(l, dlow, low),
                               facade.p(l, dhigh, high - 0.001), facade.p(l, 0.003, high - 0.001)]
                    boards.prism(profile, facade.u * (r - l))
            z = end
        boards.finish(facade.name + ' | individual beveled lap courses', M['siding'])
    for op in openings:
        if op['kind'] == 'garage':
            garage_door(facade, op)
        elif op['kind'] == 'entry':
            entry_door(facade, op)
        elif op['kind'] == 'slider':
            window(facade, op, slider=True)
        else:
            window(facade, op)


def surround(f, op, width=0.095, sill=True, head=True):
    a, b = op['u'] - op['w'] / 2, op['u'] + op['w'] / 2
    z, t = op['z'], op['z'] + op['h']
    g = Geometry()
    f.solid(g, a - width, a, -0.025, 0.084, z, t)
    f.solid(g, b, b + width, -0.025, 0.084, z, t)
    if head:
        f.solid(g, a - width, b + width, -0.025, 0.084, t, t + width)
    if sill:
        f.solid(g, a - width - 0.02, b + width + 0.02, -0.035, 0.12, z - 0.065, z)
    g.finish(f.name + ' | ' + op['name'] + ' ivory casing', M['trim'], 0.003)


def window(f, op, slider=False):
    a, b = op['u'] - op['w'] / 2, op['u'] + op['w'] / 2
    z, t, c = op['z'], op['z'] + op['h'], op['u']
    surround(f, op, width=0.07 if op['shutters'] else 0.095)
    if slider:
        # Low plan X is the kitchen end, before the house-wide mirror.
        frame = Geometry()
        for l, r in ((a,a+.046),(b-.046,b)):
            f.solid(frame,l,r,-.205,-.012,z,t)
        for lo, hi in ((z,z+.035),(t-.048,t)):
            f.solid(frame,a+.046,b-.046,-.205,-.012,lo,hi)
        label = f.name + ' | ' + op['name']
        frame.finish(label+' perimeter', M['wood'], .001)
        pitch = (b-a-.092)/3
        for i in range(3):
            shift = .67*pitch if i == 0 else 0
            depth = -.127 if i == 0 else -.053
            l = a+.046+i*pitch+shift
            r = l+pitch
            lo, hi = z+.035, t-.048
            sash = Geometry()
            for x in (l,r-.032):
                f.solid(sash,x,x+.032,depth-.024,depth+.024,lo,hi)
            for h in (lo,hi-.04):
                f.solid(sash,l+.032,r-.032,depth-.024,depth+.024,h,h+.04)
            pane = label+' panel %d' % (i+1)
            sash.finish(pane+' sash', M['wood'], .001)
            if i == 0:
                # Dedicated thin-sheet shader survives the frame-only window cleanup.
                clear_slider = material('Lanai | clear safety glass', (.94,.98,1), .055)
                tree = clear_slider.node_tree
                bs = tree.nodes.get('Principled BSDF')
                bs.inputs['Metallic'].default_value = 1
                through = tree.nodes.new('ShaderNodeBsdfTransparent')
                through.inputs[0].default_value = (.985,.997,1,1)
                fresnel = tree.nodes.new('ShaderNodeFresnel')
                fresnel.inputs['IOR'].default_value = 1.5
                mix = tree.nodes.new('ShaderNodeMixShader')
                tree.links.new(fresnel.outputs[0],mix.inputs[0])
                tree.links.new(through.outputs[0],mix.inputs[1])
                tree.links.new(bs.outputs[0],mix.inputs[2])
                tree.links.new(mix.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
            sheet = glass_panel(pane+' glazing', [f.p(x,depth,h) for x,h in
                        ((l+.032,lo+.04),(r-.032,lo+.04),(r-.032,hi-.04),(l+.032,hi-.04))])
            sheet.data.materials[0] = clear_slider
            sheet['finish'] = 'Clear thin glass with Fresnel reflections'
            sheet['glass_opacity'] = .04
        return
    # Glass stays transparent even when an interior build is disabled.
    clear = FIRST_FLOOR_CLEAR_GLASS if z < UPPER_FLOOR - 0.1 else SECOND_FLOOR_CLEAR_GLASS
    if not clear:
        f.part(op['name'] + ' shadow reveal', a, b, -0.11, -0.078, z, t, M['recess'])
    else:
        # A perimeter reveal, not the old opaque slab across the whole opening.
        reveal = Geometry()
        for l, r in ((a, a + 0.035), (b - 0.035, b)):
            f.solid(reveal, l, r, -0.205, -0.06, z, t)
        for low, high in ((z, z + 0.035), (t - 0.035, t)):
            f.solid(reveal, a + 0.035, b - 0.035, -0.205, -0.06, low, high)
        reveal.finish(f.name + ' | ' + op['name'] + ' open perimeter reveal', M['wood'] if slider else M['trim'])
    if clear:
        # Thin double-sided sheets avoid duplicate front/back alpha layers.
        # Slider and triple-window panes remain individually sortable objects.
        count = 3 if slider or op['w'] > 2.0 else 1
        for index in range(count):
            left = a + (b - a) * index / count
            right = a + (b - a) * (index + 1) / count
            left += 0.04 if index == 0 else 0.0
            right -= 0.04 if index == count - 1 else 0.0
            glass_panel(f.name + ' | ' + op['name'] + ' transparent pane %d' % (index + 1),
                        [f.p(left, -0.072, z + 0.035), f.p(right, -0.072, z + 0.035),
                         f.p(right, -0.072, t - 0.035), f.p(left, -0.072, t - 0.035)])
    else:
        f.part(op['name'] + ' backed glazing', a + 0.04, b - 0.04,
               -0.075, -0.059, z + 0.035, t - 0.035, M['glass'])
    g = Geometry()
    for l, r in ((a, a + 0.046), (b - 0.046, b)):
        f.solid(g, l, r, -0.085, -0.012, z, t)
    for low, high in ((z, z + 0.048), (t - 0.048, t)):
        f.solid(g, a + 0.046, b - 0.046, -0.085, -0.012, low, high)
    if op['w'] > 2.0:
        # Great-room triple grouping.
        for i in (1, 2):
            u = a + (b - a) * i / 3
            f.solid(g, u - 0.04, u + 0.04, -0.07, 0.006, z, t)
        f.solid(g, a, b, -0.07, -0.005, z + op['h'] * 0.48, z + op['h'] * 0.48 + 0.04)
    elif op['h'] > 1.1 and op['name'] != 'stairwell side':
        meeting = z + op['h'] * 0.48
        f.solid(g, a, b, -0.078, 0.0, meeting - 0.027, meeting + 0.027)
        # Only front-facing windows have divided upper sashes.
        if f.n.y < -0.999:
            f.solid(g, c - 0.012, c + 0.012, -0.062, -0.014, meeting + 0.027, t - 0.035)
            mid = (meeting + t) / 2
            f.solid(g, a + 0.035, b - 0.035, -0.062, -0.014, mid - 0.012, mid + 0.012)
    g.finish(f.name + ' | ' + op['name'] + ' sash and muntins', M['wood'], 0.001)
    if op['shutters']:
        for side in (-1, 1):
            shutter(f, op, side)


def shutter(f, op, side):
    width = 0.42
    c = op['u'] + side * (op['w'] / 2 + 0.09 + width / 2)
    a, b, z, t = c - width / 2, c + width / 2, op['z'] - 0.015, op['z'] + op['h'] + 0.03
    g = Geometry()
    for i in range(3):
        l = a + i * width / 3
        f.solid(g, l + 0.003, l + width / 3 - 0.003, 0.035, 0.082, z, t)
    g.finish(f.name + ' | ' + op['name'] + ' shutter boards ' + str(side), M['blue'])
    g = Geometry()
    for h in (z + 0.14, t - 0.22):
        f.solid(g, a - 0.008, b + 0.008, 0.083, 0.113, h, h + 0.085)
    g.finish(f.name + ' | ' + op['name'] + ' shutter straps ' + str(side), M['blue_edge'])
    beam(f.name + ' | diagonal shutter brace ' + op['name'] + str(side),
         f.p(c - side * width * 0.36, 0.112, z + 0.235),
         f.p(c + side * width * 0.36, 0.112, t - 0.225), 0.07, 0.033, M['blue_edge'])


def raised_panel(f, name, a, b, low, high, mat, depth=0.0):
    # Painted panel and groove share the specified paint; geometry supplies shade.
    f.part(name + ' inset', a, b, depth, depth + 0.008, low, high, mat)
    inset = 0.028
    ring0 = [f.p(a + 0.011, depth + 0.01, low + 0.011), f.p(b - 0.011, depth + 0.01, low + 0.011),
             f.p(b - 0.011, depth + 0.01, high - 0.011), f.p(a + 0.011, depth + 0.01, high - 0.011)]
    ring1 = [f.p(a + inset, depth + 0.027, low + inset), f.p(b - inset, depth + 0.027, low + inset),
             f.p(b - inset, depth + 0.027, high - inset), f.p(a + inset, depth + 0.027, high - inset)]
    g = Geometry()
    g.face(list(reversed(ring0)))
    g.face(ring1)
    for i in range(4):
        j = (i + 1) % 4
        g.face([ring0[i], ring0[j], ring1[j], ring1[i]])
    g.finish(f.name + ' | ' + name, mat)


def garage_door(f, op):
    a, b = op['u'] - op['w'] / 2, op['u'] + op['w'] / 2
    z, t = op['z'], op['z'] + op['h']
    surround(f, op, width=0.13, sill=False)
    f.part('garage opening shadow', a, b, -0.135, -0.10, z, t, M['recess'])
    h = op['h'] / 4
    for row in range(4):
        low = z + row * h
        f.part('garage section %d' % (row + 1), a + 0.025, b - 0.025, -0.098, -0.042,
               low + 0.006, low + h - 0.006, M['garage'])
        for col in range(4):
            l = a + 0.11 + col * (op['w'] - 0.17) / 4
            r = a + 0.11 + (col + 1) * (op['w'] - 0.17) / 4 - 0.065
            raised_panel(f, 'garage panel %d-%d' % (row + 1, col + 1),
                         l, r, low + 0.075, low + h - 0.072, M['panel'], -0.041)


def interior_door_leaf(name, hinge, direction, width, height, mat):
    """Static leaf built before the house-wide mirror; no negative object scales."""
    hinge, along = Vector(hinge), Vector(direction).normalized()
    side = Vector((-along.y, along.x, 0))
    end = hinge + along * width
    g = Geometry()
    g.prism([hinge - side * 0.021, end - side * 0.021,
             end + side * 0.021, hinge + side * 0.021], (0, 0, height))
    # Simple recessed-looking field panels on both sides, with actual thickness.
    for sign in (-1, 1):
        for low, high in ((0.15, 0.72), (0.86, height - 0.16)):
            a = hinge + along * 0.10 + side * (sign * 0.022) + Vector((0, 0, low))
            b = hinge + along * (width - 0.10) + side * (sign * 0.022) + Vector((0, 0, low))
            g.prism([a, b, b + Vector((0, 0, high - low)),
                     a + Vector((0, 0, high - low))], side * (sign * 0.009))
        chrome_set(name, hinge + along*(width-.061) + Vector((0,0,1)), -along, side*sign)
    return g.finish(name + ' static door leaf', mat, 0.002)


def interior_tube(name, a, b, radius, mat, sides=16):
    a, b = Vector(a), Vector(b)
    direction = b - a
    axis = direction.normalized()
    reference = Vector((1, 0, 0)) if abs(axis.z) > 0.9 else Vector((0, 0, 1))
    u = axis.cross(reference).normalized()
    v = axis.cross(u).normalized()
    ring = [a + radius * (u * math.cos(i * math.tau / sides) +
                          v * math.sin(i * math.tau / sides)) for i in range(sides)]
    g = Geometry()
    g.prism(ring, direction)
    return g.finish('Interior | ' + name, mat)


def chrome_set(name, origin, toward_hinge, normal, entry=None):
    """Reference hardware profiles in mm relative to latch spindle."""
    chrome = M['chrome']
    up = Vector((0,0,1))
    face = 22 if entry else 21
    def p(x,d,z):
        return origin + .001*(toward_hinge*x + normal*d + up*z)
    def block(label,x,d,z,w,t,h,r=1,mat=chrome):
        g = Geometry()
        ring = [p(x+i*w/2,d-t/2,z+j*h/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        if toward_hinge.cross(up).dot(normal)<0:
            ring.reverse()
        g.prism(ring,normal*(t*.001))
        g.finish(name+' | '+label,mat,r*.001)
    def disc(label,z,a,b,r,mat=chrome):
        interior_tube(name+' '+label,p(0,a,z),p(0,b,z),r*.001,mat,40)
    if entry!='outside':
        block('square rose',0,face+4,0,68,8,76 if entry else 68,2)
        for z in (-24,24):
            disc('fastener',z,face+8,face+9.7,3.2)
            block('slot',0,face+9.8,z,4,.25,.6,.08,M['int_dark'])
        disc('stepped collar',0,face+8,35,18)
        disc('bearing',0,35,37,15,M['int_dark'])
        disc('spindle',0,37,78,13)
        block('blade lever',52,75,0,128,19,13,2)
        if entry:
            block('deadbolt case',0,35,151,72,26,143,6)
            disc('thumbturn base',125,48,54,21)
            block('thumbturn',0,62,125,13,18,41,4)
        return

    block('thumb latch plate',0,28,15,68,12,111,3)
    block('lower plate',0,28,-226,58,12,61,3)
    for z in (0,-226):
        block('pull return',0,61,z,23,56,19,3)
    block('entry grip',0,90,-113,22,23,246,3)
    block('thumb pad',0,52,44,32,40,7,2)
    block('keypad housing',0,34,164,79,24,159,7)
    block('glass touchscreen',0,47,192,69,4,89,1.9,M['int_dark'])
    disc('lock rim',116,46,52,25)
    disc('lock reveal',116,52,53,21,M['int_dark'])
    disc('cylinder',116,53,57,20)
    disc('plug',116,57,59,10)
    block('keyway',0,59.3,116,2,.7,12,.25,M['int_dark'])
    blue = material('Entry | blue keypad',(.035,.14,.96))
    shader = blue.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Emission Color'].default_value = (.035,.14,.96,1)
    shader.inputs['Emission Strength'].default_value = 1.4
    for row,text in enumerate(('SCHLAGE','1   2   3','4   5   6','7   8   9','✓   0   ×')):
        font = bpy.data.curves.new('Touch legend','FONT')
        font.body = text
        font.align_x = font.align_y = 'CENTER'
        font.size = .006 if not row else .014
        font.materials.append(blue if row else chrome)
        obj = bpy.data.objects.new('Entry | '+text,font)
        COL.objects.link(obj)
        pos = p(0,49.4,228-row*17)
        if RIGHT_HAND_GARAGE:
            pos.x = W-pos.x
        obj.location = pos
        obj.rotation_euler.x = math.pi/2


def entry_door(f, op):
    a, b = op['u'] - op['w'] / 2, op['u'] + op['w'] / 2
    z, t = op['z'], op['z'] + op['h']
    surround(f, op, width=0.105, sill=False)
    trim = M['int_trim'] if BUILD_FIRST_FLOOR else M['trim']
    jamb = Geometry()
    for l, r in ((a, a+.025), (b-.025, b)):
        f.solid(jamb, l, r, -.205, -.015, z, t-.025)
    f.solid(jamb, a, b, -.205, -.015, t-.025, t)
    jamb.finish('Front entrance jamb', trim)
    # Oak starts at the inside edge of the sill. A low bevel clears the
    # swinging leaf and keeps the sill distinct from the finished floor.
    f.part('door threshold', a, b, -LINING, .17, z, INTERIOR_FLOOR_Z+.003,
           M['concrete'], .002)

    # Hinge at the stair-side jamb; the latch follows the free edge.
    hinge = f.p(b-.028, -.179, z+.025)
    along, outward = -f.u, f.n
    w, h = op['w']-.056, DOOR_HEIGHT
    leaf = Facade('SkyDiving entry', hinge, along, outward, w)
    base = hinge.z
    left, right = .185, w-.185
    high = base+h-.15
    low = high-.75*h
    frame = Geometry()
    for l, r in ((0,left),(right,w)):
        leaf.solid(frame,l,r,-.022,.022,base,base+h)
    for bottom, top in ((base,low),(high,base+h)):
        leaf.solid(frame,left,right,-.022,.022,bottom,top)
    frame.finish('SkyDiving entry | 8 ft three-quarter lite', M['door'])

    # Mitered profiles on both faces of the slab.
    def molding(label, rect, profile):
        l, bottom, r, top = rect
        g = Geometry()
        for sign in (-1,1):
            for i, (inset, depth) in enumerate(profile):
                k = len(g.vertices)
                for u, height in ((l+inset,bottom+inset),(r-inset,bottom+inset),
                                  (r-inset,top-inset),(l+inset,top-inset)):
                    g.vertices.append(tuple(leaf.p(u,sign*depth,height)))
                if i:
                    for n in range(4):
                        x, y = k+n, k+(n+1)%4
                        g.faces.append((x-4,y-4,y,x))
                        g.indices.append(0)
        g.finish('SkyDiving entry | '+label, M['door'], .0006)
    molding('glazing bead', (left,low,right,high),
            [(-.031,.021),(-.031,.026),(-.023,.033),(-.013,.033),
             (-.004,.026),(.003,.026),(.003,.005),(-.001,.005)])
    molding('lower panel', (left-.03,base+.16,right+.03,low-.105),
            [(0,.021),(0,.024),(.009,.029),(.017,.029),(.034,.021)])

    # Privacy glazing is deliberately distinct from the frame-only window materials.
    # One scattering interface inside the glazing bead. Translucent BSDF
    # passes diffuse daylight in Cycles without a clear line of sight.
    frost = material('Front entry | satin etched glass', (.75,.79,.8), .36)
    tree = frost.node_tree
    surface = tree.nodes.get('Principled BSDF')
    surface.inputs['Transmission Weight'].default_value = .9
    surface.inputs['IOR'].default_value = 1.46
    scatter = tree.nodes.new('ShaderNodeBsdfTranslucent')
    scatter.inputs['Color'].default_value = (.91,.95,.96,1)
    mix = tree.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = .82
    tree.links.new(surface.outputs[0],mix.inputs[1])
    tree.links.new(scatter.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
    pane = Geometry()
    pane.vertices.extend(tuple(leaf.p(x,0,z)) for x,z in
                         ((left,low),(right,low),(right,high),(left,high)))
    pane.faces.append((0,1,2,3))
    pane.indices.append(0)
    pane.finish('SkyDiving entry | frosted privacy glass', frost)
    latch = leaf.p(w-.071,0,base+1)
    chrome_set('Entry inside', latch, -along, -outward, 'inside')
    chrome_set('Entry outside', latch, -along, outward, 'outside')


# ---------------------- roofs / clipped shingle geometry ---------------------
def clip_polygon(subject, boundary):
    """Sutherland-Hodgman clipping in roof-local 2D; boundary must be CCW."""
    result = subject
    for i, a in enumerate(boundary):
        b = boundary[(i + 1) % len(boundary)]
        def distance(p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        source, result = result, []
        if not source:
            break
        previous = source[-1]
        dp = distance(previous)
        for current in source:
            dc = distance(current)
            if (dc >= -1e-8) != (dp >= -1e-8):
                factor = dp / (dp - dc)
                result.append((previous[0] + factor * (current[0] - previous[0]),
                               previous[1] + factor * (current[1] - previous[1])))
            if dc >= -1e-8:
                result.append(current)
            previous, dp = current, dc
    return result


def roof_surface(name, points, across):
    points = [Vector(p) for p in points]
    u = Vector(across).normalized()
    normal = (points[1] - points[0]).cross(points[2] - points[0]).normalized()
    if normal.z < 0:
        normal.negate()
    v = normal.cross(u).normalized()
    if v.z < 0:
        u.negate()
        v.negate()
    origin = points[0]
    boundary = [((p - origin).dot(u), (p - origin).dot(v)) for p in points]
    signed = sum(boundary[i][0] * boundary[(i + 1) % len(boundary)][1] -
                 boundary[(i + 1) % len(boundary)][0] * boundary[i][1] for i in range(len(boundary)))
    if signed < 0:
        boundary.reverse()
    geo = Geometry()
    geo.prism(points, -normal * 0.075)
    geo.finish(name + ' | solid roof deck', M['roofbase'])
    if not MODEL_SHINGLES:
        return
    rng = random.Random(SEED + sum(ord(c) for c in name))
    geo = Geometry()
    min_u, max_u = min(p[0] for p in boundary), max(p[0] for p in boundary)
    min_v, max_v = min(p[1] for p in boundary), max(p[1] for p in boundary)
    row = 0
    while min_v + row * SHINGLE_EXPOSURE < max_v:
        y = min_v + row * SHINGLE_EXPOSURE
        x = min_u - SHINGLE_WIDTH + (row % 2) * SHINGLE_WIDTH / 2
        while x < max_u:
            polygon = clip_polygon([(x + 0.0018, y), (x + SHINGLE_WIDTH - 0.0018, y),
                                    (x + SHINGLE_WIDTH - 0.0018, y + SHINGLE_EXPOSURE + 0.042),
                                    (x + 0.0018, y + SHINGLE_EXPOSURE + 0.042)], boundary)
            if len(polygon) >= 3:
                area = abs(sum(polygon[i][0] * polygon[(i + 1) % len(polygon)][1] -
                               polygon[(i + 1) % len(polygon)][0] * polygon[i][1]
                               for i in range(len(polygon))))
                if area > 1e-7:
                    # Butt lifted above prior course; uphill end lies near deck.
                    ring = [origin + u * a + v * b + normal *
                            (0.022 + 0.023 * (1 - (b - y) / (SHINGLE_EXPOSURE + 0.042)))
                            for a, b in polygon]
                    geo.prism(ring, -normal * 0.020, rng.randrange(len(SHINGLES)))
            x += SHINGLE_WIDTH
        row += 1
    geo.finish(name + ' | half-bond slate tiles', SHINGLES)


def horizontal_fascia(name, a, b, height=0.18, width=0.105):
    # Horizontal beam's local width maps vertically; depth maps horizontally.
    a, b = Vector(a), Vector(b)
    beam(name, a - Vector((0, 0, height / 2)), b - Vector((0, 0, height / 2)),
         height, width, M['trim'])
    beam(name + ' drip edge', a + Vector((0, 0, 0.009)), b + Vector((0, 0, 0.009)),
         0.036, width + 0.028, M['trim'])


def ridge_caps(name, a, b, width=0.20):
    a, b = Vector(a), Vector(b)
    delta = b - a
    count = max(1, math.ceil(delta.length / 0.23))
    along = delta.normalized()
    across = along.cross(Vector((0, 0, 1)))
    if across.length < 1e-6:
        return
    across.normalize()
    g = Geometry()
    for i in range(count):
        p = a + delta * i / count + Vector((0, 0, 0.062))
        q = a + delta * min((i + 1.0) / count, 1.0) + Vector((0, 0, 0.062))
        # Folded cap, deliberately not a terracotta/barrel tile.
        for side in (-1, 1):
            edge = across * width * side / 2 - Vector((0, 0, 0.043))
            g.prism([p, q, q + edge, p + edge], (0, 0, -0.009), i % len(SHINGLES))
    g.finish(name, SHINGLES)


# -------------------------- foundations and envelopes -------------------------
box('Main foundation', (0, FRONT, 0), (W, BACK, FF), M['concrete'])
box('Projecting garage foundation', (0, 0, 0), (GARAGE_W, FRONT, FF), M['concrete'])
box('Recessed entry porch slab', (GARAGE_W, PORCH_FRONT, -0.045), (W, FRONT, FF), M['concrete'])
entry_center_x = (FOYER_X + STAIR_X0) / 2 if BUILD_FIRST_FLOOR else GARAGE_W + 2.53
step_center_x = entry_center_x if BUILD_FIRST_FLOOR else 8.585
box('Entry threshold step', (step_center_x - 0.575, PORCH_FRONT - 0.30, -0.045),
    (step_center_x + 0.575, PORCH_FRONT, 0.105), M['concrete'], .003)
# A shared structural plate and finish layers use exactly the same stair hole.
# When the second floor is enabled it retains its structural support even if
# the first-floor inspection switch removes the deeper ceiling layer.
if BUILD_FIRST_FLOOR or BUILD_SECOND_FLOOR:
    if BUILD_SECOND_FLOOR or (BUILD_FIRST_FLOOR and BUILD_FIRST_FLOOR_CEILINGS):
        hole_x0, hole_y0, hole_x1, hole_y1 = STAIR_HOLE
        plate_bottom = (INTERIOR_CEILING_Z if BUILD_FIRST_FLOOR and
                        BUILD_FIRST_FLOOR_CEILINGS else UPPER_FLOOR - 0.12)
        ceiling = Geometry()
        for x0, y0, x1, y1 in ((0, FRONT, hole_x0, BACK),
                               (hole_x1, FRONT, W, BACK),
                               (hole_x0, FRONT, hole_x1, hole_y0),
                               (hole_x0, hole_y1, hole_x1, BACK)):
            # Bury the slab rim inside the shell, keeping the stair cutout
            # and the continuous ceiling at the open garage bay unchanged.
            edge = .10
            front_edge = FRONT + edge
            if y0 == FRONT and x0 < GARAGE_W:
                ceiling.box((max(edge,x0), FRONT, plate_bottom),
                            (min(GARAGE_W,x1), front_edge, UPPER_FLOOR))
            ceiling.box((max(edge,x0), max(front_edge,y0), plate_bottom),
                        (min(W-edge,x1), min(BACK-edge,y1), UPPER_FLOOR))
        ceiling.finish('Interior | shared upper floor plate - stair opening', M['int_ceiling'])
    if BUILD_FIRST_FLOOR and BUILD_FIRST_FLOOR_CEILINGS:
        box('Interior | forward garage ceiling', (0.19, 0.19, GARAGE_EAVE - 0.015),
            (GARAGE_W - 0.19, FRONT, GARAGE_EAVE), M['int_ceiling'])
else:
    box('Upper story sealed underside', (.10, FRONT+.10, UPPER_FLOOR - 0.16),
        (W-.10, BACK-.10, UPPER_FLOOR), M['stucco'])

front_garage = Facade('Garage front', (0, 0), (1, 0), (0, -1), GARAGE_W)
wall(front_garage, FF, GARAGE_EAVE,
     [opening('two-car sectional door', GARAGE_W / 2, 4.8768, FF, DOOR_HEIGHT, 'garage')], lap=True)
wall(Facade('Garage left', (0, 0), (0, 1), (-1, 0), FRONT), FF, GARAGE_EAVE, inside=GARAGE_SIDE)
wall(Facade('Garage right return', (GARAGE_W, 0), (0, 1), (1, 0), FRONT), FF, GARAGE_EAVE, inside=GARAGE_SIDE)
entry = Facade('Recessed entry', (GARAGE_W, FRONT), (1, 0), (0, -1), W - GARAGE_W)
wall(entry, FF, UPPER_FLOOR,
     [opening('den window', (FOYER_X - DEN_SIDE_T / 2 - GARAGE_W) / 2, 0.92, FF + 0.58, 1.52),
      opening('front entrance', entry_center_x - GARAGE_W, 0.965, FF, DOOR_HEIGHT + 0.05, 'entry')], lap=True, butt=(False, True))
wall(Facade('Left main lower', (0, FRONT), (0, 1), (-1, 0), BACK - FRONT), FF, UPPER_FLOOR,
     lining_ends=(False, True))
# Facade coordinates start at FRONT; wall() cuts both shell and interior lining
# and builds matching casing, sash and separate transparent glazing panes.
wall(Facade('Right main lower', (W, FRONT), (0, 1), (1, 0), BACK - FRONT), FF, UPPER_FLOOR,
     [opening('stair foot window', STAIR_WINDOW_Y - FRONT, STAIR_WINDOW_WIDTH,
              STAIR_WINDOW_SILL_Z, STAIR_WINDOW_HEIGHT)], lining_ends=(True, True))
rear_lower = Facade('Rear ground floor', (0, BACK), (1, 0), (0, 1), W)
wall(rear_lower, FF, UPPER_FLOOR,
     [opening('lanai sliding doors', 2.36, 2.74, FF + 0.025, DOOR_HEIGHT, 'slider'),
      opening('great room triple window', 7.35, 2.91, FF + 0.68, 1.68)], butt=(True, True))

front_upper = Facade('Upper front FH-1', (0, FRONT), (1, 0), (0, -1), W)
wall(front_upper, UPPER_FLOOR, UPPER_EAVE,
     [opening('bedroom 2', 1.08, 0.94, 4.23, 1.68, shutters=True),
      opening('loft left', 6.65, 0.94, 4.23, 1.68, shutters=True),
      opening('loft right', 8.95, 0.94, 4.23, 1.68, shutters=True)], lap=True)
wall(Facade('Upper left', (0, FRONT), (0, 1), (-1, 0), BACK - FRONT), UPPER_FLOOR, UPPER_EAVE,
     [opening('bedroom 3 side', 5.74, 0.94, 4.23, 1.68)], lap=True)
wall(Facade('Upper right', (W, FRONT), (0, 1), (1, 0), BACK - FRONT), UPPER_FLOOR, UPPER_EAVE,
     [opening('stairwell side', 3.29, 0.87, 3.4676, 1.68),
      opening('master bedroom side window', MASTER_SIDE_WINDOW_Y - FRONT,
              MASTER_SIDE_WINDOW_WIDTH, MASTER_SIDE_WINDOW_SILL_Z,
              MASTER_SIDE_WINDOW_HEIGHT)], lap=True)
wall(Facade('Upper rear', (0, BACK), (1, 0), (0, 1), W), UPPER_FLOOR, UPPER_EAVE,
     [opening('master shower rear', UP_MASTER_SHOWER_WINDOW_X, 0.91,
              UP_MASTER_BATH_WINDOW_Z, UP_MASTER_BATH_WINDOW_H),
      opening('master WC rear', UP_MASTER_WC_WINDOW_X, 0.69,
              UP_MASTER_BATH_WINDOW_Z, UP_MASTER_BATH_WINDOW_H),
      opening('master rear left', 6.48, 0.94, 4.23, 1.68),
      opening('master rear right', 9.08, 0.94, 4.23, 1.68)], lap=True)

# Ivory vertical corner boards, as opposed to C-1's different front treatment.
for x in (0, W):
    for y in (FRONT, BACK):
        box('Upper ivory corner trim', (x - 0.045, y - 0.045, UPPER_FLOOR),
            (x + 0.085, y + 0.085, UPPER_EAVE), M['trim'])
for x in (0, GARAGE_W):
    box('Garage front corner board', (x - 0.04, -0.062, FF),
        (x + 0.105, 0.075, GARAGE_EAVE), M['trim'])
entry.part('right entry corner casing', entry.length - 0.11, entry.length + 0.035,
           0.008, 0.075, FF, GARAGE_EAVE, M['trim'])

# Paired narrow square porch columns at right corner, with block capitals.
for i, x in enumerate((W - 0.48, W - 0.10)):
    box('Porch square column %d' % (i + 1), (x - 0.09, PORCH_FRONT - 0.055, FF),
        (x + 0.09, PORCH_FRONT + 0.125, 2.97), M['trim'], 0.004)
    box('Porch column capital %d' % (i + 1), (x - 0.13, PORCH_FRONT - 0.095, 2.84),
        (x + 0.13, PORCH_FRONT + 0.165, 3.025), M['trim'])
    box('Porch column plinth %d' % (i + 1), (x - 0.105, PORCH_FRONT - 0.07, FF),
        (x + 0.105, PORCH_FRONT + 0.14, FF + 0.12), M['trim'])
box('Porch front lintel', (GARAGE_W, PORCH_FRONT - 0.075, 2.91),
    (W + 0.04, PORCH_FRONT + 0.15, 3.08), M['trim'])
box('Porch right lintel', (W - 0.18, PORCH_FRONT, 2.91), (W + 0.035, FRONT, 3.08), M['trim'])
box('Porch flat soffit', (GARAGE_W, PORCH_FRONT - 0.07, 3.025),
    (W + 0.035, FRONT, 3.055), M['trim'])


# ----------------------- garage gable and merged porch roof -------------------
gxl, gxr = -OVERHANG, GARAGE_W + OVERHANG
gcx = GARAGE_W / 2
gfront = -OVERHANG
gback = FRONT + 0.025
peak = LOW_EAVE + (gxr - gcx) * GARAGE_PITCH
porch_eave_y = PORCH_FRONT - 0.22
porch_back_z = LOW_EAVE + (gback - porch_eave_y) * PORCH_PITCH
join_x = gxr - (porch_back_z - LOW_EAVE) / GARAGE_PITCH

# Gable face follows roof underside and has real vertical battens.
gable_edge_z = LOW_EAVE + OVERHANG * GARAGE_PITCH - 0.09
gable_peak_z = peak - 0.09
g = Geometry()
g.prism([(0, 0, GARAGE_EAVE), (GARAGE_W, 0, GARAGE_EAVE),
         (GARAGE_W, 0, gable_edge_z), (gcx, 0, gable_peak_z), (0, 0, gable_edge_z)], (0, 0.16, 0))
g.finish('FH-1 tan board-and-batten front gable', M['gable'])
g = Geometry()
x = 0.16
while x < GARAGE_W:
    top = gable_peak_z - abs(x - gcx) * GARAGE_PITCH - 0.025
    g.box((x - 0.024, -0.045, GARAGE_EAVE + 0.035), (x + 0.024, -0.006, top))
    x += 0.43
g.finish('Gable vertical battens', M['gable'])
box('Broad horizontal ivory gable frieze', (-0.11, -0.10, GARAGE_EAVE - 0.07),
    (GARAGE_W + 0.11, 0.075, GARAGE_EAVE + 0.145), M['trim'])

roof_surface('Garage left gable roof', [(gxl, gfront, LOW_EAVE), (gcx, gfront, peak),
             (gcx, gback, peak), (gxl, gback, LOW_EAVE)], (0, 1, 0))
# Clipped right slope and porch plane share a valley: no crossing roof sheets.
roof_surface('Garage right gable roof', [(gcx, gfront, peak), (gxr, gfront, LOW_EAVE),
             (gxr, porch_eave_y, LOW_EAVE), (join_x, gback, porch_back_z),
             (gcx, gback, peak)], (0, 1, 0))
roof_surface('Recessed entry shed roof', [(gxr, porch_eave_y, LOW_EAVE),
             (W + OVERHANG, porch_eave_y, LOW_EAVE),
             (W + OVERHANG, gback, porch_back_z), (join_x, gback, porch_back_z)], (1, 0, 0))
ridge_caps('Garage shingle ridge caps', (gcx, gfront, peak), (gcx, gback, peak))
for suffix, a, b in (
        ('left', (gxl, gfront - 0.022, LOW_EAVE), (gcx, gfront - 0.022, peak)),
        ('right', (gcx, gfront - 0.022, peak), (gxr, gfront - 0.022, LOW_EAVE))):
    beam('Garage ivory rake ' + suffix, a, b, 0.16, 0.115, M['trim'])
    beam('Garage rake fine drip ' + suffix,
         Vector(a) + Vector((0, -0.02, 0.07)), Vector(b) + Vector((0, -0.02, 0.07)),
         0.045, 0.14, M['trim'])
horizontal_fascia('Garage left eave', (gxl, gfront, LOW_EAVE), (gxl, gback, LOW_EAVE))
horizontal_fascia('Garage right eave', (gxr, gfront, LOW_EAVE), (gxr, porch_eave_y, LOW_EAVE))
horizontal_fascia('Entry front eave', (gxr, porch_eave_y, LOW_EAVE), (W + OVERHANG, porch_eave_y, LOW_EAVE))
beam('Entry right rake', (W + OVERHANG, porch_eave_y, LOW_EAVE - 0.045),
     (W + OVERHANG, gback, porch_back_z - 0.045), 0.13, 0.11, M['trim'])
# Garage soffit returns below the overhang.
box('Garage left soffit', (gxl, 0, GARAGE_EAVE), (0.02, FRONT, GARAGE_EAVE + 0.07), M['trim'])
box('Garage right soffit', (GARAGE_W - 0.01, 0, GARAGE_EAVE),
    (gxr, porch_eave_y, GARAGE_EAVE + 0.07), M['trim'])
# Three Witchcraft decorative brackets; placement inferred from the color photo.
for i, x in enumerate((1.12, gcx, GARAGE_W - 1.12)):
    ztop = gable_peak_z - abs(x - gcx) * GARAGE_PITCH - 0.035
    box('Gable Witchcraft bracket %d' % (i + 1), (x - 0.055, -0.22, ztop - 0.36),
        (x + 0.055, -0.10, ztop), M['brackets'], 0.006)
    beam('Gable bracket knee %d' % (i + 1), (x, -0.075, ztop - 0.34),
         (x, -0.285, ztop - 0.07), 0.075, 0.075, M['brackets'])


# ------------------------------ upper hipped roof ----------------------------
xl, xr = -OVERHANG, W + OVERHANG
yf, yb = FRONT - OVERHANG, BACK + OVERHANG
cx = W / 2
run = (xr - xl) / 2
rfront = (cx, yf + run, ROOF_EAVE + run * MAIN_PITCH)
rback = (cx, yb - run, ROOF_EAVE + run * MAIN_PITCH)
a, b = (xl, yf, ROOF_EAVE), (xr, yf, ROOF_EAVE)
c, d = (xr, yb, ROOF_EAVE), (xl, yb, ROOF_EAVE)
if not (BUILD_SECOND_FLOOR and SECOND_FLOOR_CUTAWAY):
    roof_surface('Main front hip', [a, b, rfront], (1, 0, 0))
    roof_surface('Main right hip', [b, c, rback, rfront], (0, 1, 0))
    roof_surface('Main rear hip', [c, d, rback], (1, 0, 0))
    roof_surface('Main left hip', [d, a, rfront, rback], (0, 1, 0))
    for name, p, q in (('front left', a, rfront), ('front right', b, rfront),
                       ('rear right', c, rback), ('rear left', d, rback), ('ridge', rfront, rback)):
        ridge_caps('Main roof cap ' + name, p, q)
    for name, p, q in (('front', a, b), ('right', b, c), ('back', c, d), ('left', d, a)):
        horizontal_fascia('Main ivory fascia ' + name, p, q, 0.20, 0.12)
    box('Upper front soffit', (xl, yf, UPPER_EAVE), (xr, FRONT + 0.02, ROOF_EAVE - 0.10), M['trim'])
    box('Upper rear soffit', (xl, BACK - 0.02, UPPER_EAVE), (xr, yb, ROOF_EAVE - 0.10), M['trim'])
    box('Upper left soffit', (xl, FRONT, UPPER_EAVE), (0.02, BACK, ROOF_EAVE - 0.10), M['trim'])
    box('Upper right soffit', (W - 0.02, FRONT, UPPER_EAVE), (xr, BACK, ROOF_EAVE - 0.10), M['trim'])


# -------------------------- inferred covered rear lanai -----------------------
# The base-plan lanai is open, without the optional screened extension.
lanai_end = BACK + LANAI_D
lanai_header_bottom = 2.86
# Stop columns at the header underside to avoid coplanar overlapping faces.
for i, x in enumerate((0.16, LANAI_W - 0.16)):
    box('Lanai stucco column %d' % (i + 1), (x - 0.15, lanai_end - 0.30, FF),
        (x + 0.15, lanai_end, lanai_header_bottom), M['stucco'])
box('Lanai rear header', (0, lanai_end - 0.32, lanai_header_bottom), (LANAI_W, lanai_end, 3.08), M['stucco'])
# The ceiling closes the full overhang, not just the space between columns.
# Cut out the header footprint so the two solids do not share exterior faces.
ly = lanai_end + 0.25
lz = 3.19
attach = lz + (ly - BACK) * 0.28
roof_left, roof_right = -0.26, LANAI_W + 0.26
fascia_inner_y = ly - 0.0525
soffit_top = 3.065
soffit = Geometry()
for x0, y0, x1, y1 in (
        (roof_left, BACK, roof_right, lanai_end - 0.32),
        (roof_left, lanai_end - 0.32, 0, lanai_end),
        (LANAI_W, lanai_end - 0.32, roof_right, lanai_end),
        (roof_left, lanai_end, roof_right, fascia_inner_y)):
    soffit.box((x0, y0, 3.025), (x1, y1, soffit_top))
soffit.finish('Lanai flat soffit', M['trim'])
roof_surface('Lanai inferred shed roof', [(roof_left, ly, lz), (roof_right, ly, lz),
             (roof_right, BACK - 0.025, attach + 0.007),
             (roof_left, BACK - 0.025, attach + 0.007)], (1, 0, 0))
horizontal_fascia('Lanai rear ivory fascia', (roof_left, ly, lz), (roof_right, ly, lz))
# Join each side panel to the actual underside of the sloping roof deck and
# the top of the extended soffit. The end meets the inner face of the fascia.
slope = (attach + 0.007 - lz) / (ly - (BACK - 0.025))
def lanai_deck_underside(y):
    return lz + (ly - y) * slope - 0.075 * math.sqrt(1 + slope * slope)
for x, direction in ((roof_left, 1), (roof_right, -1)):
    beam('Lanai side rake', (x, ly, lz - 0.04), (x, BACK, attach - 0.04), 0.13, 0.10, M['trim'])
    g = Geometry()
    g.prism([(x, BACK, soffit_top), (x, fascia_inner_y, soffit_top),
             (x, fascia_inner_y, lanai_deck_underside(fascia_inner_y)),
             (x, BACK, lanai_deck_underside(BACK))], (direction * 0.04, 0, 0))
    g.finish('Lanai inferred roof side closure', M['stucco'])

# Closure above porch-side header beneath the shed rake.
g = Geometry()
g.prism([(W, PORCH_FRONT, 3.045), (W, FRONT, 3.045),
         (W, FRONT, LOW_EAVE + (FRONT - porch_eave_y) * PORCH_PITCH - 0.08),
         (W, PORCH_FRONT, LOW_EAVE + (PORCH_FRONT - porch_eave_y) * PORCH_PITCH - 0.08)], (-0.10, 0, 0))
g.finish('Entry right roof-side closure', M['stucco'])

# ----------------------- first-floor interior increment ----------------------
# All builders below work in the brochure frame. Geometry.finish() handles the
# right-hand-garage mirror for walls, fixtures, stairs and hardware alike.
# Room names are object metadata, not floating text or extra scene collections.

_partition_ends = {}


def interior_partition(name, a, b, doors=(), thickness=INTERIOR_WALL_T,
                       floor_z=INTERIOR_FLOOR_Z, ceiling_z=INTERIOR_CEILING_Z,
                       under_stairs=False):
    """doors = (distance from a, opening width, opening height), in meters."""
    delta = Vector((b[0] - a[0], b[1] - a[1], 0))
    length = delta.length
    assert length > 0 and floor_z < ceiling_z
    tangent = delta.normalized()
    facade = Facade('Interior | ' + name, a, tangent,
                    (-tangent.y, tangent.x), length)

    def solid(geo, l, r, d0, d1, low, high):
        if not under_stairs:
            facade.solid(geo, l, r, d0, d1, low, high)
            return
        # Axis-aligned wall cells, clipped in Y/Z before extrusion across X.
        # This clips headers and casing too, without collapsed/inverted boxes.
        assert abs(tangent.x) < 1e-6 or abs(tangent.y) < 1e-6
        corners = [facade.p(u, d, low) for u in (l, r) for d in (d0, d1)]
        x0, x1 = min(p.x for p in corners), max(p.x for p in corners)
        y0, y1 = min(p.y for p in corners), max(p.y for p in corners)
        source = [(y0, low), (y1, low), (y1, high), (y0, high)]
        ring = []
        previous = source[-1]
        dp = previous[1] - stair_underside_z(previous[0])
        for current in source:
            dc = current[1] - stair_underside_z(current[0])
            if (dc <= 0) != (dp <= 0):
                factor = dp / (dp - dc)
                ring.append((previous[0] + factor * (current[0] - previous[0]),
                             previous[1] + factor * (current[1] - previous[1])))
            if dc <= 0:
                ring.append(current)
            previous, dp = current, dc
        if len(ring) >= 3:
            geo.prism([(x0, y, z) for y, z in ring], (x1 - x0, 0, 0))

    openings = [opening('passage %d' % i, start + width / 2, width,
                        floor_z, height)
                for i, (start, width, height) in enumerate(doors)]
    previous_end = -1.0
    for start, width, height in sorted(doors):
        assert 0 <= start < start + width <= length + 1e-6
        assert start >= previous_end and 0 < height < ceiling_z - floor_z
        previous_end = start + width
    levels = sorted(set([floor_z, ceiling_z] +
                        [op['z'] + op['h'] for op in openings]))
    g, base = Geometry(), Geometry()
    for low, high in zip(levels[:-1], levels[1:]):
        for l, r in intervals_without_openings(length, openings, low, high):
            solid(g, l, r, -thickness / 2, thickness / 2, low, high)
    # Fill the missing outer quadrant at shared centerline L joints.
    if not under_stairs:
        normal = Vector((-tangent.y, tangent.x, 0))
        for point, u, sign in ((a, 0, -1), (b, length, 1)):
            key = tuple(round(v, 6) for v in (*point, floor_z))
            ends = _partition_ends.setdefault(key, [])
            for outward, reach, cap in ends:
                side = normal.dot(outward)
                if abs(side) < 0.999999:
                    continue
                depth = thickness / 2
                def patch(geo, x0, x1, y0, y1, top):
                    left, right = sorted((u + sign * x0, u + sign * x1))
                    near, far = sorted((side * y0, side * y1))
                    solid(geo, left, right, near, far, floor_z, top)
                patch(g, 0, reach, 0, depth, min(cap, ceiling_z))
                patch(base, 0, reach + 0.012, depth, depth + 0.012, floor_z + 0.10)
                patch(base, reach, reach + 0.012, 0, depth, floor_z + 0.10)
            ends.append((tangent * sign, thickness / 2, ceiling_z))
    suffix = ' partition with open doorways' if doors else ' solid partition'
    obj = g.finish('Interior | ' + name + suffix, M['int_wall'])
    for l, r in intervals_without_openings(length, openings, floor_z, floor_z + 0.10):
        for sign in (-1, 1):
            depths = sorted((sign * thickness / 2, sign * (thickness / 2 + 0.012)))
            # Terminate skirting at the casing rather than inside its side face.
            solid(base, l + (0.06 if l > 0 else 0),
                  r - (0.06 if r < length else 0), *depths, floor_z, floor_z + 0.10)
    base.finish('Interior | ' + name + ' baseboards', M['int_trim'])
    trim = Geometry()
    for op in openings:
        l, r = op['u'] - op['w'] / 2, op['u'] + op['w'] / 2
        top = op['z'] + op['h']
        # Narrow jambs and casing only; no panel spans the doorway.
        solid(trim, l, l + 0.018, -thickness / 2, thickness / 2, floor_z, top)
        solid(trim, r - 0.018, r, -thickness / 2, thickness / 2, floor_z, top)
        solid(trim, l + 0.018, r - 0.018, -thickness / 2, thickness / 2, top - 0.018, top)
        for sign in (-1, 1):
            d0, d1 = sorted((sign * thickness / 2, sign * (thickness / 2 + 0.015)))
            solid(trim, l - 0.06, l, d0, d1, floor_z, top + 0.06)
            solid(trim, r, r + 0.06, d0, d1, floor_z, top + 0.06)
            solid(trim, l, r, d0, d1, top, top + 0.06)
    trim.finish('Interior | ' + name + ' door jambs and casing', M['int_trim'])
    return obj


def subtract_rect(rect, hole):
    """Disjoint rectangular remainder; shared by slabs, floors and counters."""
    a, b, c, d = rect
    l, f = max(a, hole[0]), max(b, hole[1])
    r, back = min(c, hole[2]), min(d, hole[3])
    if l >= r or f >= back:
        return [rect]
    return [p for p in ((a, b, l, d), (r, b, c, d), (l, b, r, f), (l, back, r, d))
            if p[2] - p[0] > 1e-6 and p[3] - p[1] > 1e-6]


def interior_floor(name, rect, wood=False, holes=(),
                   slab_z=FF, floor_z=INTERIOR_FLOOR_Z, carpet=False):
    x0, y0, x1, y1 = rect
    assert x0 < x1 and y0 < y1 and slab_z < floor_z - 0.006
    assert not (wood and carpet), 'Choose one floor finish'
    g = Geometry()
    regions = [rect]
    for hole in holes:
        regions = [piece for r in regions for piece in subtract_rect(r, hole)]
    if carpet:
        # Continuous broadloom, not carpet-colored planks or tiles. Retain all
        # room exclusions and the stair opening through the full finish depth.
        for a, b, c, d in regions:
            g.box((a, b, slab_z), (c, d, floor_z))
        obj = g.finish('Interior | ' + name + ' continuous carpet floor', M['int_carpet'])
        if obj:
            obj['room'] = name
            obj['walkable'] = True
            obj['finish'] = 'Carpet'
            obj['finish_note'] = 'User requested; matches stair carpet; neutral color placeholder'
        return obj
    for a, b, c, d in regions:
        g.box((a, b, slab_z), (c, d, floor_z - 0.006))
    g.finish('Interior | ' + name + ' floor joint bed', M['int_grout'])
    g = Geometry()
    dx, dy = (0.18, 1.20) if wood else (0.60, 0.60)
    column = 0
    x = x0
    while x < x1 - 1e-6:
        y = y0 - (0.4 * (column % 3) if wood else 0.0)
        while y < y1 - 1e-6:
            tile = (x, max(y, y0), min(x + dx, x1), min(y + dy, y1))
            parts = [tile]
            for hole in holes:
                parts = [piece for r in parts for piece in subtract_rect(r, hole)]
            for a, b, c, d in parts:
                if c - a > 0.004 and d - b > 0.004:
                    g.box((a + 0.001, b + 0.001, floor_z - 0.006),
                          (c - 0.001, d - 0.001, floor_z))
            y += dy
        x += dx
        column += 1
    obj = g.finish('Interior | ' + name + (' floor planks' if wood else ' floor tiles'),
                   M['int_wood'] if wood else M['int_tile'])
    if obj:
        obj['room'] = name
        obj['walkable'] = True
        obj['finish'] = 'Oak planks' if wood else 'Tile'
        obj['finish_note'] = ('User requested downstairs oak planks matching the former upstairs finish'
                              if wood else 'Inferred finish; brochure gives layout, not material selections')
    return obj


def interior_oval(name, center, profile, mat, sides=32):
    """Closed oval solid, profile = (x radius, y radius, relative height)."""
    x, y, z = center
    rings = [[(x + rx * math.cos(i * math.tau / sides),
               y + ry * math.sin(i * math.tau / sides), z + h)
              for i in range(sides)] for rx, ry, h in profile]
    g = Geometry()
    g.face(list(reversed(rings[0])))
    for lower, upper in zip(rings[:-1], rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            g.face([lower[i], lower[j], upper[j], upper[i]])
    g.face(rings[-1])
    return g.finish('Interior | ' + name, mat)


def interior_basin(name, rect, top, depth, mat):
    """Open rectangular basin with a recessed bottom, not a solid countertop."""
    a, b, c, d = rect
    inset = min(0.06, (c - a) / 5, (d - b) / 5)
    g = Geometry()
    g.box((a + inset, b + inset, top - depth - 0.012),
          (c - inset, d - inset, top - depth))
    # Four sloping solid sides join the open top to the bottom.
    outer = [(a, b, top), (c, b, top), (c, d, top), (a, d, top)]
    inner = [(a + inset, b + inset, top - depth),
             (c - inset, b + inset, top - depth),
             (c - inset, d - inset, top - depth),
             (a + inset, d - inset, top - depth)]
    for i in range(4):
        j = (i + 1) % 4
        g.prism([outer[i], inner[i], inner[j], outer[j]], (0, 0, -0.012))
    g.finish('Interior | ' + name + ' recessed basin', mat)
    interior_tube(name + ' drain', ((a + c) / 2, (b + d) / 2, top - depth),
                  ((a + c) / 2, (b + d) / 2, top - depth + 0.003), 0.025, M['int_steel'])


def build_stair_landing():
    """Carpeted arrival, flush with the existing upper finished-floor level."""
    x0, y0, x1, y1 = STAIR_LANDING
    landing = box('Interior | carpeted stair upper landing',
                  (x0, y0, UPPER_FLOOR), (x1, y1, SECOND_FLOOR_Z), M['int_carpet'])
    landing['walkable'] = True
    landing['finish'] = 'Carpet; user requested; neutral color placeholder'
    return landing


def french_leaf(name, hinge, direction, width, height, mat):
    # Two columns by five lights. Open panes match the house's frame-only glazing.
    along = Vector(direction)
    normal = Vector((-along.y, along.x, 0))
    f = Facade(name, hinge, along, normal, width)
    g = Geometry()
    z = hinge[2]
    stile, bottom, top = 0.104, 0.184, height - 0.108
    def rail(a, b, low, high, thickness=0.042):
        f.solid(g, a, b, -thickness/2, thickness/2, z+low, z+high)
    rail(0, stile, 0, height)
    rail(width-stile, width, 0, height)
    rail(stile, width-stile, 0, bottom)
    rail(stile, width-stile, top, height)
    mid = width/2
    rail(mid-.011, mid+.011, bottom, top, .025)
    for i in range(1, 5):
        h = bottom + (top-bottom)*i/5
        for a, b in ((stile, mid-.011), (mid+.011, width-stile)):
            rail(a, b, h-.011, h+.011, .025)
    leaf = g.finish(name + ' ten-light French leaf', mat, .0015)
    for side in (-1, 1):
        chrome_set(name, f.p(width-.056,0,z+1.015), -f.u, f.n*side)
    return leaf


def spring_faucet(x, y, z):
    # Approximate 20-inch commercial-style mixer. Local +u points over the basin.
    chrome = material('Kitchen | polished nickel faucet', (.79,.81,.83))
    inputs = chrome.node_tree.nodes.get('Principled BSDF').inputs
    inputs['Metallic'].default_value = .72
    inputs['Roughness'].default_value = .23
    g = Geometry()
    def p(u, v, h):
        return Vector((x-u, y+v, z+h))
    def cylinder(a, b, r, index=0, end=None):
        axis = (b-a).normalized()
        ref = Vector((1,0,0)) if abs(axis.x)<.9 else Vector((0,1,0))
        e = axis.cross(ref).normalized()
        cross = axis.cross(e)
        directions = [e*math.cos(i*math.tau/20)+cross*math.sin(i*math.tau/20) for i in range(20)]
        k = len(g.vertices)
        g.prism([a+r*d for d in directions], b-a, index)
        if end is not None:
            for i, d in enumerate(directions):
                g.vertices[k+20+i] = tuple(b+end*d)
    def shaft(u, low, high, radius, index=0, end=None):
        cylinder(p(u,0,low), p(u,0,high), radius, index, end)
    reach = .202
    shaft(0, 0, .004, .026)
    shaft(0, .004, .104, .024)
    shaft(0, .104, .299, .013)
    cylinder(p(0,.012,.084), p(0,.053,.084), .017)
    cylinder(p(0,.053,.084), p(0,.056,.084), .014, 1)
    cylinder(p(0,.056,.084), p(0,.071,.084), .017)
    g.box(p(.003,.060,.099), p(-.003,.067,.162))
    g.box(p(reach-.015,-.004,.278), p(-.008,.004,.294))
    shaft(reach, .275, .296, .020)
    shaft(reach, .296, .327, .010, 0, .007)
    shaft(reach, .268, .275, .013)
    shaft(reach, .262, .268, .019, 0, .013)
    shaft(reach, .185, .262, .019)
    shaft(reach, .183, .185, .015, 1)
    for h, size in ((.223,.020),(.248,.011)):
        cylinder(p(reach-.017,0,h-size/2),p(reach-.017,0,h+size/2),.004,1)
    # Tangent-continuous hose: straight ends and a semicircular crown.
    radius, shoulder = reach/2, .393
    arc = math.pi*radius
    def hose(t):
        angle = min(math.pi, max(0, t/radius))
        c, s = math.cos(angle), math.sin(angle)
        return (p(radius*(1-c),0,shoulder+radius*s+min(0,t)-max(0,t-arc)),
                Vector((c,0,s)),Vector((-s,0,c)))
    def sweep(points, r, count, index):
        start = len(g.vertices)
        for i, point in enumerate(points):
            tangent = (points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
            a = tangent.cross(hose_frames[i]).normalized()
            b = tangent.cross(a)
            for j in range(count):
                angle = math.tau*j/count
                g.vertices.append(tuple(point+r*(a*math.cos(angle)+b*math.sin(angle))))
            if i:
                for j in range(count):
                    u = start+(i-1)*count+j
                    v = start+(i-1)*count+(j+1)%count
                    g.faces.append((u,v,v+count,u+count))
                    g.indices.append(index)
        for k in (start,len(g.vertices)-count):
            g.faces.append(tuple(range(k,k+count)))
            g.indices.append(index)
    points = [hose(t)[0] for t in [-.094]+[arc*i/32 for i in range(33)]+[arc+.066]]
    hose_frames = [Vector((0,1,0))]*len(points)
    sweep(points,.0075,12,2)
    # Tightly wound collars transition to wider spacing across the arch.
    points, hose_frames = [], []
    for lo, hi, turns in ((-.092,-.018,13),(-.018,arc+.016,22),(arc+.016,arc+.034,3)):
        for i in range(12*turns):
            center, radial, tangent = hose(lo+(hi-lo)*i/(12*turns))
            phase = math.tau*i/12
            points.append(center+.013*(math.cos(phase)*radial+Vector((0,math.sin(phase),0))))
            hose_frames.append(tangent)
    sweep(points,.00265,6,0)
    obj = g.finish('Interior | kitchen sink spring faucet', [chrome,M['int_dark'],M['int_steel']])
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices)==4 and face.area<.0008


def build_first_floor():
    z, ceiling = INTERIOR_FLOOR_Z, INTERIOR_CEILING_Z
    inset, half = 0.205, INTERIOR_WALL_T / 2
    # The brochure explicitly labels the deep rear-left bay as GARAGE, not a den.
    # Preserve its connection to the projecting two-car garage; do not insert
    # a wall across the complete FRONT line.
    interior_partition('garage to den', (GARAGE_EXTENSION_X, GARAGE_BAY_END),
                       (GARAGE_EXTENSION_X, SERVICE_REAR_Y))
    # Align the inside of the recessed wall with the den window wall.
    inside = FRONT + inset
    front_mid = (GARAGE_BAY_END + inside) / 2
    interior_partition('garage to recessed den front', (GARAGE_EXTENSION_X + half, front_mid),
                       (GARAGE_W, front_mid), thickness=inside - GARAGE_BAY_END)
    # Return across the short offset between the garage side and the den.
    return_y = (FRONT + GARAGE_BAY_END) / 2
    interior_partition('garage corner return', (GARAGE_W - GARAGE_SIDE, return_y),
                       (GARAGE_W, return_y), thickness=GARAGE_BAY_END - FRONT)
    interior_partition('garage rear mud entry', (inset, MUD_WALL_Y),
                       (GARAGE_EXTENSION_X, MUD_WALL_Y), [(0.60, 0.86, DOOR_OPENING)], thickness=0.19)
    interior_partition('service rooms to kitchen', (inset, SERVICE_REAR_Y),
                       (GARAGE_EXTENSION_X, SERVICE_REAR_Y), [(0.64, 0.92, DOOR_OPENING)])
    interior_partition('pantry side', (1.95, MUD_WALL_Y),
                       (1.95, SERVICE_REAR_Y), [(0.27, 0.83, DOOR_OPENING)])
    # den.png replaces the old wide leisure-to-cafe opening with a solid wall.
    # End the rear wall at the den/foyer junction: the foyer stays open to cafe.
    interior_partition('den rear enclosure', (GARAGE_EXTENSION_X, DEN_REAR_Y),
                       (FOYER_X, DEN_REAR_Y))
    interior_partition('den to foyer double doorway', (FOYER_X, FRONT + inset),
                       (FOYER_X, DEN_REAR_Y),
                       [(DEN_DOOR_Y0 - FRONT - inset, DEN_DOOR_WIDTH, DEN_DOOR_HEIGHT)],
                       thickness=DEN_SIDE_T)
    # Both leaves swing into the room (-X before the house-wide mirror), never
    # into the foyer. A single clear opening has no central post or backing slab.
    hinge_x = FOYER_X - DEN_SIDE_T / 2 - 0.025
    leaf_width = DEN_DOOR_WIDTH / 2 - 0.027
    for label, hinge_y, closed_direction in (
            ('front', DEN_DOOR_Y0 + 0.025, (0, 1, 0)),
            ('rear', DEN_DOOR_Y1 - 0.025, (0, -1, 0))):
        leaf = french_leaf('Interior | den double door ' + label,
                                  (hinge_x, hinge_y, z + 0.01),
                                  (-1, 0, 0) if DEN_DOORS_OPEN else closed_direction,
                                  leaf_width, DEN_DOOR_HEIGHT - 0.04, M['int_trim'])
        leaf['room'] = 'Den'
        leaf['reference'] = 'den.png; inward-opening paired doors on foyer wall'
        leaf['open_angle_degrees'] = 90 if DEN_DOORS_OPEN else 0
    interior_partition('powder to foyer', (STAIR_X0, FRONT + inset),
                       (STAIR_X0, POWDER_REAR_Y), [(0.66, 0.76, DOOR_OPENING)], under_stairs=True)
    interior_partition('powder rear beneath flight', (STAIR_X0, POWDER_REAR_Y),
                       (W - inset, POWDER_REAR_Y), under_stairs=True)
    interior_partition('enclosed front stair side', (STAIR_X0, POWDER_REAR_Y),
                       (STAIR_X0, DEN_REAR_Y), under_stairs=True)
    if BUILD_FIRST_FLOOR_CEILINGS:
        # Close the powder ceiling beneath the high treads, not across the hole.
        # The structural floor covers the rest of the room toward the entry.
        rise = (SECOND_FLOOR_Z - z) / STAIR_RISERS
        going = (STAIR_Y1 - STAIR_Y0) / (STAIR_RISERS - 1)
        transition_y = STAIR_Y1 - (ceiling + STAIR_SOFFIT_THICKNESS - z) * going / rise
        end_y = POWDER_REAR_Y + half
        cuts = sorted(set([STAIR_Y0, end_y] +
                          [y for y in (transition_y,) if STAIR_Y0 < y < end_y]))
        soffit = Geometry()
        for y0, y1 in zip(cuts[:-1], cuts[1:]):
            z0, z1 = under_stair_ceiling(y0), under_stair_ceiling(y1)
            soffit.prism([(STAIR_X0 + half - 0.002, y0, z0 - 0.012),
                          (W - inset, y0, z0 - 0.012),
                          (W - inset, y1, z1 - 0.012),
                          (STAIR_X0 + half - 0.002, y1, z1 - 0.012)], (0, 0, 0.012))
        soffit.finish('Interior | powder sloping ceiling beneath stairs', M['int_ceiling'])

    # User flooring revision: reuse the former upstairs oak plank material,
    # board size and stagger downstairs, including kitchen, foyer and powder.
    # Preserve room masks, finished elevations and the concrete garage bay.
    den = (GARAGE_EXTENSION_X + half, inside, FOYER_X, DEN_REAR_Y)
    garage = (inset, FRONT, GARAGE_EXTENSION_X + half, MUD_WALL_Y + 0.095)
    den_front = (GARAGE_EXTENSION_X + half, FRONT, GARAGE_W, inside)
    sill = (entry_center_x-.965/2, FRONT, entry_center_x+.965/2, inside)
    interior_floor('kitchen cafe great room foyer powder and service rooms',
                   (inset, FRONT, W - inset, BACK - inset), wood=True, holes=(den, garage, den_front, sill))
    interior_floor('den', den, wood=True)
    box('Interior | garage rear extension floor finish',
        (inset, FRONT, FF), (GARAGE_EXTENSION_X - half, MUD_WALL_Y - 0.095, FF + 0.004),
        M['concrete'])
    box('Interior | garage access threshold', (0.805, MUD_WALL_Y - 0.10, FF),
        (1.665, MUD_WALL_Y + 0.11, z), M['int_counter'])

    # Door leaves are separate solids; toggling the switch closes these leaves
    # without ever filling their wall openings with hidden shadow/backing panels.
    open_doors = FIRST_FLOOR_OPEN_DOORS
    interior_door_leaf('Interior | garage service door',
                       (0.83, MUD_WALL_Y + 0.10, z + 0.01),
                       (0, 1, 0) if open_doors else (1, 0, 0), 0.81, DOOR_HEIGHT, M['int_trim'])
    interior_door_leaf('Interior | pantry door',
                       (1.95 + half + 0.025, MUD_WALL_Y + 1.075, z + 0.01),
                       (1, 0, 0) if open_doors else (0, -1, 0), 0.78, DOOR_HEIGHT, M['int_trim'])
    interior_door_leaf('Interior | powder bath door',
                       (STAIR_X0 + half + 0.025, FRONT + inset + 0.685, z + 0.01),
                       (1, 0, 0) if open_doors else (0, 1, 0), 0.71, DOOR_HEIGHT, M['int_trim'])

    # The upper plan shows the arrival toward the front, above the powder room.
    # The low rear steps continue beneath the upper plate; the opening need not
    # extend all the way to the foot. Rise/run and construction remain inferred.
    risers = STAIR_RISERS
    landing_z = SECOND_FLOOR_Z
    rise = (landing_z - z) / risers
    going = (STAIR_Y1 - STAIR_Y0) / (risers - 1)
    stairs, treads = Geometry(), Geometry()
    for i in range(risers - 1):
        rear = STAIR_Y1 - i * going
        front = rear - going
        top = z + (i + 1) * rise
        # A sloping closed underside leaves the powder usable below the high
        # end. The former floor-to-tread blocks would fill that room entirely.
        x0 = STAIR_X0
        stairs.prism([(x0, front, stair_underside_z(front)),
                      (x0, rear, stair_underside_z(rear)),
                      (x0, rear, top - 0.025),
                      (x0, front, top - 0.025)], (STAIR_X1 - x0, 0, 0))
        # Carpet replaces the old tread finish at the same walking elevation;
        # the vertical strip wraps each riser up to the carpeted nosing.
        treads.box((STAIR_X0, front, top - 0.025),
                   (STAIR_X1, rear + 0.015, top))
        treads.box((STAIR_X0, rear, top - rise),
                   (STAIR_X1, rear + 0.012, top - 0.025))
    # The last riser is the edge of the upper floor plate, not another tread.
    treads.box((STAIR_X0, STAIR_Y0, landing_z - rise),
               (STAIR_X1, STAIR_Y0 + 0.012, landing_z))
    stairs.finish('Interior | stair flight structure and sloping underside', M['int_trim'])
    # Continue the cafe-facing enclosure from its old endpoint to the foot.
    # Follow the actual first-step underside (which meets the finished floor),
    # rather than a full-width block that would obstruct the stair entrance.
    side_start = DEN_REAR_Y
    first_step_front = STAIR_Y1 - going
    assert POWDER_REAR_Y < side_start < first_step_front
    side_x = STAIR_X0 - half
    lower_side = Geometry()
    lower_side.prism([(side_x, side_start, z),
                      (side_x, STAIR_Y1, z),
                      (side_x, first_step_front, stair_underside_z(first_step_front)),
                      (side_x, side_start, stair_underside_z(side_start))],
                     (INTERIOR_WALL_T, 0, 0))
    lower_side.finish('Interior | lower stair side enclosure to first riser', M['int_wall'])
    # Carry the room-side baseboard around the tapered bottom of the panel.
    trim_transition = STAIR_Y1 - (STAIR_SOFFIT_THICKNESS + 0.10) * going / rise
    trim_ys = sorted(set([side_start, first_step_front, STAIR_Y1] +
                         [y for y in (trim_transition,) if side_start < y < first_step_front]))
    base_profile = [(side_x - 0.012, side_start, z), (side_x - 0.012, STAIR_Y1, z)]
    for y in reversed(trim_ys[:-1]):
        base_profile.append((side_x - 0.012, y, min(z + 0.10, stair_underside_z(y))))
    lower_base = Geometry()
    lower_base.prism(base_profile, (0.012, 0, 0))
    lower_base.finish('Interior | lower stair side baseboard', M['int_trim'])
    stair_obj = treads.finish('Interior | carpeted stair treads nosings and risers',
                              M['int_carpet'], 0.002)
    stair_obj['walkable'] = True
    stair_obj['riser_count'] = risers
    stair_obj['riser_m'] = rise
    stair_obj['going_m'] = going
    stair_obj['finish'] = 'Carpet; user requested; neutral color placeholder'
    stair_obj['inferred_direction'] = 'Ascends toward -Y before house mirroring'
    build_stair_landing()

    # Solid drywall replaces the entire sloping rail/baluster assembly. The
    # lower edge meets the retained enclosure and powder wall, never filling
    # the room below the flight. End faces close the panel at both stair ends.
    ceiling_transition = STAIR_Y1 - (ceiling + STAIR_SOFFIT_THICKNESS - z) * going / rise
    side_ys = sorted(set([STAIR_Y0, first_step_front, STAIR_Y1] +
                         [y for y in (ceiling_transition,)
                          if STAIR_Y0 < y < first_step_front]))
    profile = [(side_x, y, under_stair_ceiling(y)) for y in side_ys]
    profile.extend([(side_x, STAIR_Y1, z + rise + STAIR_DRYWALL_HEIGHT),
                    (side_x, STAIR_Y0, landing_z + STAIR_DRYWALL_HEIGHT)])
    separator = Geometry()
    # One continuous shell, without internal caps or a projecting skin.
    separator.prism(profile, (INTERIOR_WALL_T, 0, 0))
    separator_obj = separator.finish('Interior | solid drywall stair half-wall', M['int_wall'])
    separator_obj['finish'] = 'Drywall separator; user requested; height inferred'
    if not BUILD_SECOND_FLOOR:
        # Still close the loft edge in first-floor-only inspection mode.
        hx0, hy0, hx1, hy1 = STAIR_HOLE
        upper_guard('loft stair edge', (hx0 - half, hy0), (hx0 - half, hy1))

    if BUILD_FIRST_FLOOR_FIXTURES:
        build_first_floor_fixtures()
    COL['first_floor_interior'] = True
    COL['first_floor_finish'] = 'User requested former upstairs oak planks throughout downstairs indoor rooms; garage unchanged'
    COL['first_floor_reference'] = 'honor_page-0002.jpg with den.png enclosure revision; mirrored with exterior'
    COL['first_floor_rooms'] = 'Den; foyer; powder bath; cafe; great room; kitchen; pantry/service vestibule; garage and rear garage extension'
    COL['den_reference'] = 'den.png: solid rear wall and foyer-side inward double doors'
    COL['den_door_opening_width_m'] = DEN_DOOR_WIDTH
    COL['den_doors_open'] = DEN_DOORS_OPEN
    COL['first_floor_ceiling_height_m'] = ceiling - z
    COL['first_floor_optional_refrigerator'] = FIRST_FLOOR_REFRIGERATOR
    COL['first_floor_limitations'] = ('Partitions fitted to existing shell; prior den enclosure retained. '
                                      'Finishes, service-room labels and stair construction inferred. '
                                      'Powder walls/ceiling follow the stair underside; '
                                      'upper stair opening ends before the low rear steps.')


# Cabinet elevation 33-2143. Coordinates stay in the unmirrored plan frame.
def shaker(g, x, a, b, low, high, sign=1):
    """Corban: eased edge, broad frame and stepped bevel into the field."""
    w = min(.059, (high-low)*.25, (b-a)*.24)
    start = len(g.vertices)
    for inset, depth in ((0,-.018), (0,.009), (.002,.011), (w,.011),
                         (w+.005,.006), (w+.009,.006), (w+.011,0)):
        k = len(g.vertices)
        for y, z in ((a+inset,low+inset),(b-inset,low+inset),
                     (b-inset,high-inset),(a+inset,high-inset)):
            g.vertices.append((x+sign*depth,y,z))
        if k == start:
            g.faces.append(tuple(range(k,k+4)))
            g.indices.append(0)
        else:
            for i in range(4):
                u, v = k+i, k+(i+1)%4
                g.faces.append((u-4,v-4,v,u))
                g.indices.append(0)
    g.faces.append(tuple(range(k,k+4)))
    g.indices.append(0)


def vanity_front(f, a, b, depth, low, high):
    g, pull = Geometry(), Geometry()
    shaker(g, depth-.011, a+.003, b-.003, low, high)
    horizontal_pull(pull, depth, (a+b)/2, high-.09)
    for mesh, label, finish in ((g,' Corban door','int_trim'), (pull,' pull','chrome')):
        mesh.vertices = [tuple(f.p(y,x,z)) for x,y,z in mesh.vertices]
        mesh.finish(f.name+label, M[finish], .0007)


def bath_faucet(f, center, depth, top):
    """Widespread mixer. Sweep softened square sections around the arch."""
    g = Geometry()
    def p(u,d,h):
        return f.p(center+u, depth+d, top+h)
    def sweep(path, lateral=False):
        start = len(g.vertices)
        n = 24
        for i, (u,d,h,w,r) in enumerate(path):
            prev, nxt = path[max(0,i-1)], path[min(len(path)-1,i+1)]
            angle = math.atan2(nxt[int(not lateral)]-prev[int(not lateral)], nxt[2]-prev[2])
            k = len(g.vertices)
            for j in range(n):
                t = math.tau*j/n
                def soft(x):
                    return math.copysign(abs(x)**.52,x)
                a, b = w*soft(math.cos(t)), r*soft(math.sin(t))
                offset = b*math.cos(angle)
                g.vertices.append(tuple(p(u+(offset if lateral else a), d+(a if lateral else offset), h-b*math.sin(angle))))
                if i:
                    q, v = k+j, k+(j+1)%n
                    g.faces.append((q-n,v-n,v,q))
                    g.indices.append(0)
        for k in (start,k):
            g.faces.append(tuple(range(k,k+n)))
            g.indices.append(0)
    for side in (-1,1):
        x = side*.102
        sweep([(x,0,h,r,r) for h,r in ((0,.032),(.004,.032),(.026,.022),(.055,.014),(.073,.012))])
        sweep([(x+side*u,0,h,w,r) for u,h,w,r in ((0,.074,.012,.011),(0,.081,.012,.011),
               (.007,.087,.012,.009),(.033,.089,.011,.007),(.081,.091,.013,.006))], True)
    arch = [(0,0,h,r,r) for h,r in ((0,.034),(.004,.034),(.032,.023),(.067,.015),(.087,.014))]
    for i in range(1,27):
        t = i*2.48/26
        arch.append((0,.076*(1-math.cos(t)),.087+.069*math.sin(t),.014+.005*(i/26)**4,.012))
    sweep(arch)
    sweep([(0,-.013,.065,.004,.004),(0,-.025,.103,.004,.004),(0,-.026,.108,.006,.006)])
    obj = g.finish(f.name+' widespread faucet', M['chrome'])
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices)==4


def horizontal_pull(g, x, y, z, sign=1):
    p, q = sorted((x, x + sign * 0.037))
    for dy in (-0.073, 0.073):
        g.box((p, y + dy - 0.006, z - 0.006), (q, y + dy + 0.006, z + 0.006))
    end = x + sign * 0.037
    g.box((end - 0.008, y - 0.098, z - 0.008), (end + 0.008, y + 0.098, z + 0.008))


def upper_pair(name, x, a, b, bottom, top, depth):
    g, pulls = Geometry(), Geometry()
    front = x + depth
    g.box((x, a, bottom), (front - 0.018, b, top))
    mid = (a + b) / 2
    for side, l, r in ((-1, a, mid), (1, mid, b)):
        shaker(g, front, l + 0.003, r - 0.003, bottom + 0.003, top - 0.003)
        y = mid + side * 0.032
        pulls.box((front + 0.011, y - 0.007, bottom + 0.06),
                  (front + 0.039, y + 0.007, bottom + 0.205))
    g.finish('Interior | ' + name, M['int_trim'], 0.001)
    pulls.finish('Interior | ' + name + ' pulls', M['chrome'])


def crown(name, x, a, b, z):
    g = Geometry()
    g.prism([(x - 0.04, a, z), (x + 0.013, a, z), (x + 0.056, a, z + 0.068),
             (x + 0.056, a, z + 0.08), (x - 0.04, a, z + 0.08)], (0, b - a, 0))
    g.finish('Interior | ' + name + ' angled crown', M['int_trim'])


def build_first_floor_fixtures():
    z, half = INTERIOR_FLOOR_Z, INTERIOR_WALL_T / 2
    counter_z = z + 36 * INCH
    upper_base, upper_top = z + 54 * INCH, z + 96 * INCH
    # 27 / 30 / range / 30 / 27. Preserve the original range center.
    y_left, y_right = 14.99 - 15 * INCH, 14.99 + 15 * INCH
    start, end = y_left - 57 * INCH, y_right + 57 * INCH
    assert end < BACK - LINING and start - 38 * INCH > SERVICE_REAR_Y + half
    for index, (y0, y1) in enumerate(((start, y_left - 30 * INCH), (y_left - 30 * INCH, y_left),
                                      (y_right, y_right + 30 * INCH), (y_right + 30 * INCH, end))):
        box('Interior | kitchen wall cabinet %d carcass' % index,
            (0.23, y0, z + 0.10), (0.81, y1, counter_z - 0.04), M['int_trim'])
        box('Interior | kitchen wall cabinet %d toe kick' % index,
            (0.24, y0, z), (0.73, y1, z + 0.10), M['int_dark'])
        box('Interior | kitchen wall counter %d' % index,
            (0.22, y0, counter_z - 0.04), (0.86, y1, counter_z), M['int_counter'], 0.003)
        fronts, pulls = Geometry(), Geometry()
        mid = (y0 + y1) / 2
        pans = index in (1, 2)
        name = 'pot and pan drawers' if pans else 'B27 doors and drawer'
        levels = (z + 0.105, z + 0.405, z + 0.708, counter_z - 0.046)
        for k, (low, high) in enumerate(zip(levels, levels[1:])):
            if pans or k == 2:
                shaker(fronts, 0.828, y0 + 0.003, y1 - 0.003, low + 0.004, high - 0.004)
                horizontal_pull(pulls, 0.839, mid, (low + high) / 2)
        if not pans:
            for side, a, b in ((-1, y0, mid), (1, mid, y1)):
                shaker(fronts, 0.828, a + 0.003, b - 0.003, levels[0], levels[2] - 0.004)
                y = mid + side * 0.034
                pulls.box((0.839, y - 0.007, z + 0.49), (0.872, y + 0.007, z + 0.65))
        fronts.finish('Interior | kitchen %s %d' % (name, index), M['int_trim'], 0.001)
        pulls.finish('Interior | kitchen base pulls %d' % index, M['chrome'])
        upper_pair('kitchen 42 inch upper %d' % index, 0.21, y0, y1, upper_base, upper_top, 0.36)
    # One continuous running bond through the range bay. The last courses
    # tuck behind the uppers and stop at the underside of the GE microwave.
    tile_wall('Interior | kitchen backsplash', (LINING + .009, start), (0,1), (1,0),
              end-start, counter_z, 3, top=z + 1.955 - 16.38*INCH)
    if BUILD_LIGHT_TRIM:
        # Two slim channels just behind the door fronts. Only the underside
        # emits, with a matching downward area light along each run.
        lens = material('Kitchen | warm LED diffuser', (1.0, 0.94, 0.84))
        inputs = lens.node_tree.nodes.get('Principled BSDF').inputs
        color = 'Emission Color' if 'Emission Color' in inputs else 'Emission'
        inputs[color].default_value = (1.0, 0.73, 0.47, 1.0)
        # Area lights supply the spill in both Eevee and Cycles; avoid double lighting.
        inputs['Emission Strength'].default_value = UNDER_CABINET_STRENGTH / 8 if ENABLE_REAL_LIGHTING else 0.0
        strips = Geometry()
        for a, b in ((start, y_left), (y_right, end)):
            a, b = a + INCH, b - INCH
            bottom = upper_base - 0.012
            strips.box((0.478, a, bottom), (0.502, b, upper_base))
            strips.indices[-6] = 1  # First face of each box faces down.
            fixture_light('Kitchen LED', (0.49, (a + b) / 2, bottom - 0.002),
                          UNDER_CABINET_STRENGTH / 8, 'RECTANGLE', b - a)
        led = strips.finish('Lighting | Kitchen | under-cabinet LEDs', [M['int_trim'], lens])
        led['level'], led['fixture_count'] = 1, 2
    # 36-inch clear refrigerator bay with 74-inch head height.
    fridge0 = start - 38 * INCH
    for y in (fridge0, start - INCH):
        box('Interior | refrigerator enclosure panel', (0.21, y, z),
            (0.883, y + INCH, upper_top), M['int_trim'])
    upper_pair('fridge bridge', 0.21, fridge0 + INCH, start - INCH,
               z + 74 * INCH, upper_top, 0.65)
    crown('refrigerator', 0.87, fridge0, start, upper_top)
    crown('kitchen', 0.57, start, end, upper_top)
    # Keep the labelled optional refrigerator bay empty unless requested.
    if FIRST_FLOOR_REFRIGERATOR:
        center = (fridge0 + start) / 2
        box('Interior | kitchen optional refrigerator body', (0.23, center - 0.44, z),
            (0.96, center + 0.44, z + 1.85), M['int_steel'], 0.008)
        for a, b in ((center - 0.43, center - 0.006), (center + 0.006, center + 0.43)):
            box('Interior | refrigerator front door', (0.963, a, z + 0.05),
                (0.992, b, z + 1.84), M['int_steel'], 0.004)
            beam('Interior | refrigerator handle', (1.025, (a + b) / 2, z + 0.90),
                 (1.025, (a + b) / 2, z + 1.40), 0.024, 0.024, M['chrome'])
    # Leave the 30-inch appliance bay open beneath the bridge cabinet.
    cab_bottom, cab_top = z + 1.955, upper_top
    assert counter_z < cab_bottom < cab_top < INTERIOR_CEILING_Z
    # Match the adjacent upper cabinets' depth, top elevation and white finish.
    cabinet = Geometry()
    cabinet.box((0.23, y_left, cab_bottom), (0.25, y_right, cab_top))
    cabinet.box((0.25, y_left, cab_bottom), (0.57, y_left + 0.02, cab_top))
    cabinet.box((0.25, y_right - 0.02, cab_bottom), (0.57, y_right, cab_top))
    cabinet.box((0.25, y_left + 0.02, cab_bottom), (0.57, y_right - 0.02, cab_bottom + 0.02))
    cabinet.box((0.25, y_left + 0.02, cab_top - 0.02), (0.57, y_right - 0.02, cab_top))
    cabinet.finish('Interior | appliance bridge cabinet carcass', M['int_trim'], 0.002)
    for k in range(2):
        a = y_left + (y_right - y_left) * k / 2 + 0.006
        b = y_left + (y_right - y_left) * (k + 1) / 2 - 0.006
        low, high = cab_bottom + 0.006, cab_top - 0.006
        door = Geometry()
        shaker(door, .588, a, b, low, high)
        door.finish('Interior | appliance bridge cabinet shaker door %d' % (k + 1),
                    M['int_trim'], 0.001)
        pull_y = b - 0.055 if k == 0 else a + 0.055
        for h in (.09, .19):
            interior_tube('bridge pull mount', (.599, pull_y, cab_bottom+h),
                          (.625, pull_y, cab_bottom+h), .005, M['chrome'])
        beam('Interior | appliance bridge cabinet pull',
             (0.625, pull_y, cab_bottom + 0.07),
             (0.625, pull_y, cab_bottom + 0.21), 0.014, 0.014, M['chrome'])
    COL['kitchen_over_range'] = 'Open appliance bay with matching upper cabinet'

    # FARMHOUSE SINK REVISION: one white apron-front basin, no divider.
    # Dimensions and ceramic finish inferred; island and faucet retained.
    # Shorter front-to-back footprint; apron stays at the working-side edge.
    # From pantry toward the pool: 24 DW, 36 apron sink, B18, B18 trash.
    dw0 = 14.51 - 48 * INCH
    sink0, sink1 = dw0 + 24 * INCH, dw0 + 60 * INCH
    trash0, trash1 = dw0 + 78 * INCH, dw0 + 96 * INCH
    sink_y = (sink0 + sink1) / 2
    sink_rect = (1.92, sink_y - 0.44, 2.48, sink_y + 0.44)
    sink_bottom = counter_z - 0.25
    box('Interior | island plinth', (2.08, sink0, z), (3.30, 15.72, z + 0.10), M['int_dark'])
    island = Geometry()
    # Leave the dishwasher bay open down to the floor for appliances.py.
    # Full-height finished back and end returns; keep the working-side
    # toe recess, bin travel and open dishwasher bay behind the end panel.
    island.box((3.30, 13.25, z), (3.35, 15.77, counter_z - 0.04))
    for a, b in ((13.25, 13.30), (15.72, 15.77)):
        island.box((2.00, a, z), (3.30, b, counter_z - 0.04))
    island.box((2.00, sink0, z + 0.10), (3.30, 15.72, z + 0.15))
    island.box((2.64, 13.30, z + 0.10), (3.30, sink0, z + 0.15))
    island.finish('Interior | island hollow cabinet carcass', M['int_trim'])
    fronts, pulls = Geometry(), Geometry()
    for a, b in ((sink0, sink_y), (sink_y, sink1), (sink1, trash0)):
        top = sink_bottom - 0.012 if a < sink1 else counter_z - 0.05
        shaker(fronts, 1.98, a + 0.004, b - 0.004, z + 0.11, top, -1)
        horizontal_pull(pulls, 1.969, (a + b) / 2, top - 0.085, -1)
    fronts.finish('Interior | island sink and B18 doors', M['int_trim'])
    pulls.finish('Interior | island cabinet pulls', M['chrome'])
    # Single moving assembly. The house-wide X mirror also reverses travel.
    box('Interior | island bin divider', (2.0, trash0 - 0.01, z + 0.15),
        (2.64, trash0 + 0.01, counter_z - 0.04), M['int_trim'])
    x = 1.98 - 0.54 * TRASH_OPEN
    a, b = trash0 + 0.046, trash1 - 0.046
    panel, handle, bin_mesh = Geometry(), Geometry(), Geometry()
    shaker(panel, x, trash0 + 0.004, trash1 - 0.004, z + 0.11, counter_z - 0.05, -1)
    horizontal_pull(handle, x - 0.011, (a + b) / 2, counter_z - 0.145, -1)
    panel.box((x + 0.018, a - 0.015, z + 0.164), (x + 0.56, b + 0.015, z + 0.19))
    for y in (a - 0.025, b + 0.015):
        handle.box((x + 0.02, y, z + 0.17), (x + 0.57, y + 0.01, z + 0.21))
    bin_mesh.box((x + 0.05, a, z + 0.19), (x + 0.54, b, z + 0.205))
    for l, r in ((x + 0.05, x + 0.063), (x + 0.527, x + 0.54)):
        bin_mesh.box((l, a, z + 0.205), (r, b, z + 0.75))
    for y in (a, b - 0.013):
        bin_mesh.box((x + 0.063, y, z + 0.205), (x + 0.527, y + 0.013, z + 0.75))
    panel.finish('Interior | island pool-end B18 trash pullout', M['int_trim'])
    handle.finish('Interior | island trash rails and pull', M['chrome'])
    bin_mesh.finish('Interior | island trash bin', M['int_dark'])
    # Counter notch exposes the apron on the working side of the island.
    for i, (a, b, c, d) in enumerate(subtract_rect((1.95, 13.20, 3.58, 15.82), sink_rect)):
        box('Interior | island stone countertop segment %d' % i,
            (a, b, counter_z - 0.04), (c, d, counter_z), M['int_counter'], 0.002)

    # One connected shell, open above its continuous recessed floor.
    a, b, c, d = sink_rect
    wall_t = 0.035
    basin_floor = sink_bottom + 0.025
    rings = [
        [(a, b, sink_bottom), (c, b, sink_bottom),
         (c, d, sink_bottom), (a, d, sink_bottom)],
        [(a, b, counter_z), (c, b, counter_z),
         (c, d, counter_z), (a, d, counter_z)],
        [(a + wall_t, b + wall_t, counter_z), (c - wall_t, b + wall_t, counter_z),
         (c - wall_t, d - wall_t, counter_z), (a + wall_t, d - wall_t, counter_z)],
        [(a + 0.06, b + 0.06, basin_floor), (c - 0.06, b + 0.06, basin_floor),
         (c - 0.06, d - 0.06, basin_floor), (a + 0.06, d - 0.06, basin_floor)],
    ]
    sink = Geometry()
    sink.vertices.extend(point for ring in rings for point in ring)
    sink.faces.append((3, 2, 1, 0))
    for lower in (0, 4, 8):
        for i in range(4):
            j = (i + 1) % 4
            sink.faces.append((lower + i, lower + j, lower + 4 + j, lower + 4 + i))
    sink.faces.append((12, 13, 14, 15))
    sink.indices.extend([0] * len(sink.faces))
    sink_obj = sink.finish('Interior | kitchen farmhouse single-basin apron sink',
                           M['int_ceramic'], 0.006)
    sink_obj['basin_count'] = 1
    interior_tube('kitchen farmhouse sink drain',
                  ((a + c) / 2, (b + d) / 2, basin_floor),
                  ((a + c) / 2, (b + d) / 2, basin_floor + 0.003),
                  0.035, M['int_steel'])
    COL['kitchen_sink'] = 'White farmhouse apron-front sink; one basin, no divider'
    # Keep the faucet just behind the resized basin, with its spout over it.
    faucet_x = sink_rect[2] + 0.05
    spring_faucet(faucet_x, sink_y, counter_z)

    # Shelves in the unlabelled service enclosure are an inferred pantry fit-out.
    for height in (0.35, 0.75, 1.15, 1.55, 1.95):
        box('Interior | pantry shelving', (3.27, MUD_WALL_Y + 0.09, z + height),
            (GARAGE_EXTENSION_X - 0.10, SERVICE_REAR_Y - 0.09, z + height + 0.024), M['int_trim'])


    # Narrow powder room: vanity toward the entry, WC toward the stair landing.
    cx = (STAIR_X0 + 0.075 + W - 0.205) / 2
    va, vc = STAIR_X0 + half + 0.04, W - 0.23
    vb, vd = FRONT + 0.24, FRONT + 0.76
    vt = z + 0.85
    box('Interior | powder vanity plinth', (va + 0.045, vb, z), (vc - 0.045, vd - 0.04, z + 0.10), M['int_dark'])
    # Cabinet front and side walls leave the basin volume empty.
    for a, b, c, d in ((va, vb, va + 0.03, vd - 0.03), (vc - 0.03, vb, vc, vd - 0.03),
                        (va, vd - 0.03, vc, vd)):
        box('Interior | powder vanity cabinet', (a, b, z + 0.10), (c, d, vt - 0.04), M['int_trim'])
    sink = (cx - 0.22, vb + 0.10, cx + 0.22, vd - 0.075)
    for a, b, c, d in ((va, vb, sink[0], vd), (sink[2], vb, vc, vd),
                        (sink[0], vb, sink[2], sink[1]), (sink[0], sink[3], sink[2], vd)):
        box('Interior | powder vanity stone rim', (a, b, vt - 0.035), (c, d, vt), M['int_counter'])
    interior_basin('powder washbasin', sink, vt, 0.15, M['int_ceramic'])
    powder = Facade('Interior | powder vanity', (va,vb), (1,0), (0,1), vc-va)
    bath_faucet(powder, cx-va, .05, vt)
    for k in range(2):
        vanity_front(powder, k*(vc-va)/2, (k+1)*(vc-va)/2, vd-vb+.029, z+.106, vt-.043)
    # Metallic mirror approximation remains a lit surface, not an emissive panel.
    box('Interior | powder mirror frame', (va, FRONT + 0.212, z + 1.03),
        (vc, FRONT + 0.235, z + 1.95), M['int_trim'])
    box('Interior | powder mirror - metallic approximation', (va + 0.025, FRONT + 0.236, z + 1.055),
        (vc - 0.025, FRONT + 0.242, z + 1.925), M['int_steel'])
    toilet_y = POWDER_REAR_Y - 0.48
    interior_oval('powder toilet pedestal', (cx, toilet_y, z),
                  [(0.13, 0.21, 0), (0.14, 0.22, 0.16), (0.20, 0.28, 0.34)], M['int_ceramic'])
    # A stepped oval depression creates a visibly open bowl and raised seat rim.
    interior_oval('powder toilet bowl and seat', (cx, toilet_y - 0.025, z),
                  [(0.16, 0.24, 0.27), (0.205, 0.295, 0.39), (0.21, 0.30, 0.43),
                   (0.145, 0.225, 0.43), (0.10, 0.16, 0.31)], M['int_ceramic'])
    box('Interior | powder toilet tank', (cx - 0.20, POWDER_REAR_Y - 0.25, z + 0.32),
        (cx + 0.20, POWDER_REAR_Y - 0.085, z + 0.77), M['int_ceramic'], 0.025)
    box('Interior | powder toilet tank lid', (cx - 0.21, POWDER_REAR_Y - 0.26, z + 0.77),
        (cx + 0.21, POWDER_REAR_Y - 0.075, z + 0.80), M['int_ceramic'], 0.015)


# ----------------------------- second-floor interior -------------------------
def upper_partition(name, a, b, doors=()):
    """Door specs: (start, width, style, hinge_at_end, inward_normal_sign).

    All coordinates remain in the brochure frame until Geometry.finish().
    The same opening spec produces both the wall hole and its door leaves.
    """
    delta = Vector((b[0] - a[0], b[1] - a[1], 0))
    tangent = delta.normalized()
    normal = Vector((-tangent.y, tangent.x, 0))
    half, height = INTERIOR_WALL_T / 2, DOOR_OPENING
    # No upstairs partition may bridge the stair opening, even above a door.
    bounds = (min(a[0], b[0]) - abs(normal.x) * half,
              min(a[1], b[1]) - abs(normal.y) * half,
              max(a[0], b[0]) + abs(normal.x) * half,
              max(a[1], b[1]) + abs(normal.y) * half)
    assert not rectangles_overlap(bounds, STAIR_HOLE), name + ' crosses the stairwell'
    obj = interior_partition('Upper | ' + name, a, b,
                             [(d[0], d[1], height) for d in doors],
                             floor_z=SECOND_FLOOR_Z, ceiling_z=SECOND_CEILING_Z)
    obj['floor_level'] = 2
    f = Facade('Interior | Upper | ' + name, a, tangent, normal, delta.length)
    for index, (start, width, style, hinge_end, swing) in enumerate(doors):
        label = 'Interior | Upper | ' + name + ' door %d' % (index + 1)
        if style == 'swing':
            assert swing in (-1, 1)
            along = start + width - 0.027 if hinge_end else start + 0.027
            hinge = f.p(along, swing * (half + 0.025), SECOND_FLOOR_Z + 0.01)
            direction = (normal * swing if SECOND_FLOOR_OPEN_DOORS else
                         tangent * (-1 if hinge_end else 1))
            leaf = interior_door_leaf(label, hinge, direction, width - 0.054,
                                      height - 0.04, M['int_trim'])
            leaf['open_angle_degrees'] = 90 if SECOND_FLOOR_OPEN_DOORS else 0
        elif style == 'bypass':
            # Two overlapping sliding leaves; no swing into a bedroom or closet.
            leaf_width = (width - 0.036) / 2 + 0.025
            for k in range(2):
                left = start + 0.018
                if k and not SECOND_FLOOR_OPEN_DOORS:
                    left = start + width - 0.018 - leaf_width
                depth = -0.038 + k * 0.045
                leaf = f.part('bypass leaf %d-%d' % (index, k), left, left + leaf_width,
                              depth, depth + 0.03, SECOND_FLOOR_Z + 0.015,
                              SECOND_FLOOR_Z + height - 0.025, M['int_trim'], 0.002)
                leaf['slid_open'] = SECOND_FLOOR_OPEN_DOORS
                f.part('bypass pull %d-%d' % (index, k), left + leaf_width - 0.075,
                       left + leaf_width - 0.055, depth - 0.012, depth,
                       SECOND_FLOOR_Z + 0.95, SECOND_FLOOR_Z + 1.10, M['metal'])
            f.part('overhead bypass track %d' % index, start, start + width,
                   -0.047, 0.047, SECOND_FLOOR_Z + height - 0.025,
                   SECOND_FLOOR_Z + height - 0.018, M['int_steel'])
        else:
            raise ValueError('Unknown upper door style: ' + style)


def rectangles_overlap(a, b):
    return (min(a[2], b[2]) - max(a[0], b[0]) > 1e-6 and
            min(a[3], b[3]) - max(a[1], b[1]) > 1e-6)


def upper_guard(name, a, b):
    """Solid drywall half-wall on the loft edge; no posts, spindles or wood rail."""
    # Start at the structural plate so there is no gap beneath the wall finish.
    a, b = Vector((a[0], a[1], UPPER_FLOOR)), Vector((b[0], b[1], UPPER_FLOOR))
    delta = b - a
    assert delta.length > 1e-6
    normal = Vector((-delta.y, delta.x, 0)).normalized() * INTERIOR_WALL_T / 2
    g = Geometry()
    g.prism([a - normal, b - normal, b + normal, a + normal],
            (0, 0, SECOND_FLOOR_Z + STAIR_DRYWALL_HEIGHT - UPPER_FLOOR))
    obj = g.finish('Interior | Upper | ' + name + ' solid drywall half-wall', M['int_wall'])
    obj['finish'] = 'Drywall separator; user requested; height inferred'
    return obj


def upper_basin(name, f, rect, top, depth, mat):
    """Recessed bowl in a fixture-local frame, with an open top."""
    a, b, c, d = rect
    inset = min(0.07, (c - a) / 5, (d - b) / 5)
    g = Geometry()
    f.solid(g, a + inset, c - inset, b + inset, d - inset,
            top - depth - 0.014, top - depth)
    rim = [f.p(a, b, top), f.p(c, b, top), f.p(c, d, top), f.p(a, d, top)]
    bottom = [f.p(a + inset, b + inset, top - depth),
              f.p(c - inset, b + inset, top - depth),
              f.p(c - inset, d - inset, top - depth),
              f.p(a + inset, d - inset, top - depth)]
    for i in range(4):
        j = (i + 1) % 4
        g.prism([rim[i], bottom[i], bottom[j], rim[j]], (0, 0, -0.014))
    g.finish('Interior | Upper | ' + name + ' open bowl', mat)
    interior_tube('Upper | ' + name + ' drain',
                  f.p((a + c) / 2, (b + d) / 2, top - depth),
                  f.p((a + c) / 2, (b + d) / 2, top - depth + 0.004),
                  0.024, M['int_steel'])


def upper_vanity(name, origin, tangent, length, sinks=1):
    z = SECOND_FLOOR_Z
    f = Facade('Interior | Upper | ' + name, origin, tangent,
               (-tangent[1], tangent[0]), length)
    g = Geometry()
    f.solid(g, 0.04, length - 0.04, 0.04, 0.49, z, z + 0.10)
    g.finish(f.name + ' recessed toe kick', M['int_dark'])
    g = Geometry()
    f.solid(g, 0, length, 0, 0.55, z + 0.10, z + 0.15)
    f.solid(g, 0, 0.025, 0, 0.55, z + 0.15, z + 0.82)
    f.solid(g, length - 0.025, length, 0, 0.55, z + 0.15, z + 0.82)
    # Cabinet doors enclose the front without filling the sink volume.
    for k in range(sinks * 2):
        a, b = k * length / (sinks * 2), (k + 1) * length / (sinks * 2)
        vanity_front(f, a, b, .579, z+.105, z+.815)
    g.finish(f.name + ' hollow cabinet and doors', M['int_trim'])
    holes = [(length * (k + 0.5) / sinks - 0.22, 0.14,
              length * (k + 0.5) / sinks + 0.22, 0.47) for k in range(sinks)]
    parts = [(0, 0, length, 0.59)]
    for hole in holes:
        parts = [piece for r in parts for piece in subtract_rect(r, hole)]
    g = Geometry()
    for a, b, c, d in parts:
        f.solid(g, a, c, b, d, z + 0.82, z + 0.86)
    g.finish(f.name + ' counter with real sink cutouts', M['int_counter'], 0.002)
    for k, hole in enumerate(holes):
        upper_basin(name + ' sink %d' % (k + 1), f, hole, z + 0.86, 0.17, M['int_ceramic'])
        center = (hole[0] + hole[2]) / 2
        bath_faucet(f, center, .085, z+.86)
    f.part('mirror frame', 0.03, length - 0.03, -0.01, 0.015,
           z + 1.08, z + 2.10, M['int_trim'])
    f.part('mirror - metallic approximation', 0.055, length - 0.055, 0.016, 0.021,
           z + 1.105, z + 2.075, M['int_steel'])


def upper_toilet(name, origin, tangent):
    z = SECOND_FLOOR_Z
    f = Facade('Interior | Upper | ' + name, origin, tangent,
               (-tangent[1], tangent[0]), 1.0)
    for label, profile in (
            ('pedestal', [(0.13, 0.21, 0), (0.14, 0.22, 0.16), (0.20, 0.28, 0.34)]),
            ('bowl and seat', [(0.16, 0.24, 0.27), (0.205, 0.295, 0.39),
                               (0.21, 0.30, 0.43), (0.145, 0.225, 0.43),
                               (0.10, 0.16, 0.31)])):
        rings = [[f.p(rx * math.cos(k * math.tau / 32),
                      0.47 + ry * math.sin(k * math.tau / 32), z + h)
                  for k in range(32)] for rx, ry, h in profile]
        g = Geometry()
        g.face(list(reversed(rings[0])))
        for lower, upper in zip(rings[:-1], rings[1:]):
            for k in range(32):
                j = (k + 1) % 32
                g.face([lower[k], lower[j], upper[j], upper[k]])
        g.face(rings[-1])
        g.finish(f.name + ' ' + label, M['int_ceramic'])
    f.part('tank', -0.20, 0.20, 0, 0.18, z + 0.32, z + 0.77, M['int_ceramic'], 0.02)
    f.part('tank lid', -0.21, 0.21, -0.01, 0.19, z + 0.77, z + 0.80, M['int_ceramic'], 0.012)
    f.part('flush lever', 0.12, 0.17, 0.18, 0.195, z + 0.65, z + 0.69, M['int_steel'])


def upper_shelf(name, rect, rod_a, rod_b):
    a, b, c, d = rect
    z = SECOND_FLOOR_Z
    box('Interior | Upper | ' + name + ' shelf', (a, b, z + 1.78),
        (c, d, z + 1.81), M['int_trim'])
    interior_tube('Upper | ' + name + ' hanging rail',
                  (rod_a[0], rod_a[1], z + 1.64),
                  (rod_b[0], rod_b[1], z + 1.64), 0.017, M['int_steel'])


def build_master_shower_tile_floor(name, rect, floor_z):
    """Modeled 2-inch mosaics over recessed grout, not a molded insert.

    Four gently sloping planes meet a central square drain. Joint width,
    slope and drain details are visual placeholders, not construction specs.
    Tiles are batched into one mesh and mirror with the rest of the house.
    """
    x0, y0, x1, y1 = rect
    tile_size = 2 * 0.0254       # Actual full tile side: 2 inches / 50.8 mm
    joint = 0.003175            # Inferred 1/8-inch grout joints
    pitch = tile_size + joint
    thickness, grout_recess = 0.008, 0.0015
    edge_z, drain_z = floor_z + 0.075, floor_z + 0.060
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    drain_half = 0.0508         # Inferred 4-inch square grate; center retained
    dx0, dy0, dx1, dy1 = cx - drain_half, cy - drain_half, cx + drain_half, cy + drain_half
    assert x0 < dx0 < dx1 < x1 and y0 < dy0 < dy1 < y1
    assert 0 < grout_recess < thickness and 0 < joint < tile_size
    drop = edge_z - drain_z
    # CCW trapezoids exclude the drain. Height = drain_z + slope *
    # distance from its edge; each outside edge stays at edge_z.
    slopes = [
        ([(x0, y0), (x1, y0), (dx1, dy0), (dx0, dy0)],
         0.0, -drop / (dy0 - y0), dx0, dy0),
        ([(x1, y0), (x1, y1), (dx1, dy1), (dx1, dy0)],
         drop / (x1 - dx1), 0.0, dx1, dy0),
        ([(x1, y1), (x0, y1), (dx0, dy1), (dx1, dy1)],
         0.0, drop / (y1 - dy1), dx0, dy1),
        ([(x0, y1), (x0, y0), (dx0, dy0), (dx0, dy1)],
         -drop / (dx0 - x0), 0.0, dx0, dy0),
    ]
    grout, tiles = Geometry(), Geometry()
    nx, ny = math.ceil((x1 - x0) / pitch), math.ceil((y1 - y0) / pitch)
    start_x, start_y = cx - nx * pitch / 2, cy - ny * pitch / 2
    for boundary, ax, ay, ox, oy in slopes:
        def height(x, y):
            return drain_z + ax * (x - ox) + ay * (y - oy)
        grout.prism([(x, y, height(x, y) - grout_recess) for x, y in boundary],
                    (0, 0, -0.025))
        for ix in range(nx):
            left = start_x + ix * pitch + joint / 2
            for iy in range(ny):
                front = start_y + iy * pitch + joint / 2
                polygon = clip_polygon([(left, front), (left + tile_size, front),
                                        (left + tile_size, front + tile_size),
                                        (left, front + tile_size)], boundary)
                if len(polygon) < 3:
                    continue
                area = abs(sum(polygon[i][0] * polygon[(i + 1) % len(polygon)][1]
                               - polygon[(i + 1) % len(polygon)][0] * polygon[i][1]
                               for i in range(len(polygon)))) / 2
                if area > 1e-9:
                    tiles.prism([(x, y, height(x, y)) for x, y in polygon],
                                (0, 0, -thickness))
    grout.finish(name + ' | recessed grout and setting bed', M['int_grout'])
    obj = tiles.finish(name + ' | individual 2 x 2 inch floor tiles', M['tile_white'])
    obj['tile_side_m'] = tile_size
    obj['grout_joint_m'] = joint
    obj['walkable'] = True
    obj['finish'] = '2 x 2 inch mosaic tiles with recessed grout; no insert pan'
    obj['finish_note'] = 'Tile size user specified; colors, joints, slope and grate inferred'
    # Real gaps between grate bars expose a dark recess, not tile underneath.
    box(name + ' | drain recess', (dx0, dy0, drain_z - 0.013),
        (dx1, dy1, drain_z - 0.008), M['int_dark'])
    grate = Geometry()
    rim = 0.008
    for a, b, c, d in ((dx0, dy0, dx0 + rim, dy1), (dx1 - rim, dy0, dx1, dy1),
                        (dx0 + rim, dy0, dx1 - rim, dy0 + rim),
                        (dx0 + rim, dy1 - rim, dx1 - rim, dy1)):
        grate.box((a, b, drain_z - 0.006), (c, d, drain_z))
    for i in range(1, 8):
        x = dx0 + rim + (dx1 - dx0 - 2 * rim) * i / 8
        grate.box((x - 0.0015, dy0 + rim, drain_z - 0.006),
                  (x + 0.0015, dy1 - rim, drain_z))
    grate.finish(name + ' | central drain grate', M['int_steel'])
    COL['master_shower_floor'] = '2 x 2 inch modeled tiles with recessed grout; no insert pan'


def tile_wall(name, origin, along, inward, length, base, inches, mask=None, top=SECOND_CEILING_Z):
    # Local depth zero is the glazed face. Backing spans to the existing wall.
    f = Facade(name, origin, along, inward, length)
    joint, width, height = .0025, 6*INCH, inches*INCH
    def pieces(rect):
        return subtract_rect(rect, mask) if mask else [rect]
    bed, tiles = Geometry(), Geometry()
    for a, low, b, high in pieces((0,base,length,top)):
        # Butt the setting bed against tile backs. Keep the exposed end
        # slightly proud of the partition to avoid coplanar end faces.
        start = -.001 if a == 0 and along == (0,1) else a
        f.solid(bed,start,b,-.036,-.007,low,high)
    for row in range(math.ceil((top-base)/(height+joint))):
        low = base+row*(height+joint)
        x = -(row%2)*(width+joint)/2
        while x < length:
            for a, l, b, h in pieces((max(0,x),low,min(length,x+width),min(top,low+height))):
                f.solid(tiles,a,b,-.007,0,l,h)
            x += width+joint
    bed.finish(name+' light gray grout', M['tile_joint'])
    tiles.finish(name+' %dx6 white running bond' % inches, M['tile_white'], .00055)


def shower_head(name, mount):
    """Shared chrome shower, projecting from the high-X end toward the basin."""
    g = Geometry()
    wall = Vector(mount)
    inward, up = Vector((-1,0,0)), Vector((0,0,1))
    across = Vector((0,1,0))
    axis = (inward-up).normalized()
    radial = across.cross(axis)

    def turn(origin, direction, profile, index=0, sides=32):
        # Axial distance/radius profile; share ring vertices for smooth revolutions.
        v = across.cross(direction)
        start = len(g.vertices)
        for i, (d,r) in enumerate(profile):
            k = len(g.vertices)
            for j in range(sides):
                a = math.tau*j/sides
                g.vertices.append(tuple(origin+direction*d+r*(math.cos(a)*across+math.sin(a)*v)))
                if i:
                    a, b = k+j, k+(j+1)%sides
                    g.faces.append((a-sides,b-sides,b,a))
                    g.indices.append(index)
        for k in (start,k):
            g.faces.append(tuple(range(k,k+sides)))
            g.indices.append(index)

    turn(wall,inward,[(-.002,.038),(.005,.038),(.009,.035),(.012,.019),(.016,.016)])
    turn(wall,inward,[(.012,.011),(.143,.011)])
    elbow = wall+inward*.139
    turn(elbow,axis,[(-.008,.009),(0,.011),(.047,.011),(.049,.016),(.069,.016),
                     (.072,.010),(.078,.014),(.086,.015),(.095,.013)])
    turn(elbow,axis,[(.089,.015),(.096,.021),(.112,.030),(.135,.057),(.141,.064),
                     (.144,.065),(.154,.065),(.157,.063),(.157,.059),(.152,.058)],sides=48)
    turn(elbow,axis,[(.151,.0585),(.155,.0585)],1,48)
    for radius,count in ((0,1),(.014,8),(.029,14),(.043,20),(.053,24)):
        for j in range(count):
            a = math.tau*j/count
            center = elbow+radius*(across*math.cos(a)+radial*math.sin(a))
            turn(center,axis,[(.155,.0026),(.158,.0021)],2,8)
            turn(center,axis,[(.158,.00095),(.1582,.00095)],1,8)
    obj = g.finish('Upper | '+name+' shower head', [M['chrome'], M['int_dark'], M['int_steel']])
    for face in obj.data.polygons:
        face.use_smooth = face.material_index==0 and len(face.vertices)==4


def shower_control(name, mount, sign):
    p = Vector(mount)
    def at(d):
        return p+Vector((sign*d,0,0))
    interior_tube(name+' valve plate', at(-.002), at(.008), .069, M['chrome'], 40)
    interior_tube(name+' valve hub', at(.008), at(.054), .024, M['chrome'], 32)
    beam(name+' control lever', at(.048), at(.062)+Vector((0,0,-.088)), .017,.021,M['chrome'])


def build_second_floor_fixtures():
    z = SECOND_FLOOR_Z
    # masterbath.png upgrade: double vanity on the wall shared with HVAC.
    upper_vanity('master double vanity', (UP_BED_X + 0.09, UP_HVAC_REAR + 0.09),
                 (1, 0), UP_SUITE_X - UP_BED_X - 0.18, sinks=2)
    # doublevanity.png: two sinks along the guest-bath wall beside the loft.
    # Extend toward the entry wall; retain the toilet/tub and existing depth.
    # Compact length fitted to this model, not a dimension from the plan.
    bath2_vanity_y = 8.36
    bath2_vanity_length = UP_BED2_REAR - 0.09 - bath2_vanity_y
    assert bath2_vanity_length / 2 > 0.54, 'Guest vanity too short for two basins'
    upper_vanity('bath 2 double vanity', (UP_BATH2_X - 0.09, bath2_vanity_y),
                 (0, 1), bath2_vanity_length, sinks=2)
    # Tank backs onto the closet partition; bowl faces the shower side.
    upper_toilet('master WC', (UP_MASTER_WC_X + 0.10,
                               (UP_MASTER_WC_FRONT + BACK - 0.205) / 2), (0, -1))
    upper_toilet('bath 2 WC', (UP_BATH2_X - 0.12, 7.90), (0, 1))

    # Real recessed tub, rather than a solid block occupying its bathing space.
    tub_x = (UP_BED_X + UP_BATH2_X - 1.55) / 2
    assert tub_x > UP_BED_X + HALF_WALL
    f = Facade('Interior | Upper | bath 2 tub', (tub_x, FRONT + 0.24), (1, 0), (0, 1), 1.55)
    g = Geometry()
    for a, b, c, d in ((0, 0, 0.09, 0.75), (1.46, 0, 1.55, 0.75),
                        (0.09, 0, 1.46, 0.09), (0.09, 0.66, 1.46, 0.75)):
        f.solid(g, a, c, b, d, z, z + 0.52)
    g.finish(f.name + ' apron and rim', M['int_ceramic'], 0.012)
    upper_basin('bath 2 tub', f, (0.09, 0.09, 1.46, 0.66), z + 0.52, 0.39, M['int_ceramic'])
    tile_wall('Guest tub back', (tub_x, FRONT+.24), (1,0), (0,1), 1.55, z+.52, 6)
    for side in (0,1):
        tile_wall('Guest tub end', (tub_x+side*1.55, FRONT+.24), (0,1),
                  (1-2*side,0), .75, z+.52, 6)
    # Cast filler dimensions in mm from the tiled wall.
    def tap(x,h=0,y=0):
        return f.p(1.55-x*.001,.38+y*.001,z+.72+h*.001)
    g = Geometry()
    for i,(x,h,w,r) in enumerate([(4,0,39,39),(12,0,39,39),(18,0,34,34),
            (45,1,29,29),(106,3,24,24),(142,2,23,25),(157,0,23,27),
            (171,-2,22,26),(181,-4,18,22),(187,-5,11,15),(190,-5,1,2)]):
        k = len(g.vertices)
        for j in range(48):
            a = math.tau*j/48
            g.vertices.append(tuple(tap(x,h+r*math.sin(a),w*math.cos(a))))
            if i:
                q,v = k+j,k+(j+1)%48
                g.faces.append((q-48,q,v,v-48))
                g.indices.append(0)
    g.faces.append(tuple(reversed(range(k,k+48))))
    g.indices.append(0)
    body = g.finish('Upper | bath 2 tub spout', M['chrome'])
    for poly in body.data.polygons:
        poly.use_smooth = True
    for label,a,b,r,mat in [
            ('wall flange',tap(-2),tap(8),44,'chrome'),
            ('outlet collar',tap(157,-18),tap(157,-34),18,'chrome'),
            ('outlet lip',tap(157,-34),tap(157,-37),17,'chrome'),
            ('outlet bore',tap(157,-37),tap(157,-37.4),14,'int_dark'),
            ('diverter seat',tap(147,22),tap(147,30),10,'chrome'),
            ('diverter stem',tap(147,30),tap(147,45),4,'chrome'),
            ('pull knob',tap(147,44),tap(147,52),12,'chrome')]:
        interior_tube('Tub filler | '+label,a,b,r*.001,M[mat],48)
    shower_control('Guest shower', f.p(1.55, .38, z+1.03), -1)
    shower_head('Guest', f.p(1.55, .38, z+1.97))

    # Upgrade: wider rear shower, solid sides and a hinged glass front door.
    # Hardware dimensions are inferred; the user confirmed no shower bench.
    sx0 = UP_BED_X + INTERIOR_WALL_T / 2 + 0.02
    sx1, sy0, sy1 = UP_SUITE_X - 0.08, UP_MASTER_SHOWER_FRONT, BACK - 0.24
    f = Facade('Interior | Upper | master shower', (sx0, sy0), (1, 0), (0, 1), sx1 - sx0)
    build_master_shower_tile_floor(f.name, (sx0, sy0, sx1, sy1), z)
    box(f.name + ' front curb', (sx0, sy0 - 0.035, z),
        (sx1, sy0 + 0.035, z + 0.09), M['int_counter'])
    for x, sign in ((sx0,1), (sx1,-1)):
        tile_wall('Master shower end', (x,sy0), (0,1), (sign,0), sy1-sy0, z+.075, 3)
    # Extend the window returns to the new tile face.
    center = UP_MASTER_SHOWER_WINDOW_X-sx0
    sill = UP_MASTER_BATH_WINDOW_Z
    head = sill+UP_MASTER_BATH_WINDOW_H
    mask = (center-.52, sill-.035, center+.52, head+.065)
    tile_wall('Master shower back', (sx0,sy1), (1,0), (0,-1), sx1-sx0, z+.075, 3, mask)
    for a,b in ((center-.52,center-.455),(center+.455,center+.52)):
        f.part('window return', a,b,sy1-sy0-.003,sy1-sy0+.02,sill,head+.065,M['int_trim'])
    f.part('window head',center-.455,center+.455,sy1-sy0-.003,sy1-sy0+.02,head,head+.065,M['int_trim'])
    # User revision: no shower bench; retain the unobstructed tiled floor.
    door_width = 0.78
    hinge_x = sx0 + door_width
    assert hinge_x + 0.10 < sx1, 'Shower door leaves too little fixed glass'
    glass_panel(f.name + ' fixed front glass',
                [(hinge_x, sy0, z + 0.10), (sx1, sy0, z + 0.10),
                 (sx1, sy0, z + 2.04), (hinge_x, sy0, z + 2.04)])
    hinge = Vector((hinge_x, sy0, z + 0.10))
    # User revision: shower door stays closed independently of room doors.
    along = Vector((-1, 0, 0))
    end = hinge + along * door_width
    door = glass_panel(f.name + ' hinged glass door',
                       [hinge, end, end + Vector((0, 0, 1.94)),
                        hinge + Vector((0, 0, 1.94))])
    door['open_angle_degrees'] = 0
    door['reference'] = 'masterbath.png; glass door closed per user request'
    for h in (z + 0.10, z + 2.04):
        beam(f.name + ' fixed glass edge', (hinge_x, sy0, h), (sx1, sy0, h),
             0.016, 0.016, M['int_steel'])
    beam(f.name + ' glass hinge stile', (hinge_x, sy0, z + 0.10),
         (hinge_x, sy0, z + 2.04), 0.022, 0.022, M['int_steel'])
    side = Vector((-along.y, along.x, 0))
    pull = hinge + along * (door_width - 0.08) + side * 0.025
    beam(f.name + ' door pull', (pull.x, pull.y, z + 0.95),
         (pull.x, pull.y, z + 1.17), 0.016, 0.016, M['int_steel'])
    # Controls stay on the WC side. The shower sprays from the opposite wall.
    shower_y = (sy0 + sy1) / 2
    shower_control('Master shower', (sx0, shower_y, z+1.10), 1)
    shower_head('Master', (sx1, shower_y, z+2.0))

    for number, sign in ((2, -1), (3, 1)):
        near, far = sorted(UP_CLOSET_SPLIT + sign * d for d in (0.08, 0.35))
        rod_y = UP_CLOSET_SPLIT + sign * 0.38
        upper_shelf('bedroom %d closet' % number, (0.27, near, 2.34, far),
                    (0.32, rod_y), (2.29, rod_y))
    y = UP_MASTER_FRONT
    upper_shelf('master reach-in', (UP_MASTER_CLOSET_X + 0.08, y + 0.09,
                                   UP_MASTER_CLOSET_END_X - 0.08, y + 0.42),
                (UP_MASTER_CLOSET_X + 0.12, y + 0.45), (UP_MASTER_CLOSET_END_X - 0.12, y + 0.45))
    upper_shelf('walk-in side', (0.25, 14.74, 0.65, BACK - 0.26),
                (0.69, 14.85), (0.69, BACK - 0.60))
    # Rear storage stops at the new WC wall, not the wider closet entry leg.
    upper_shelf('walk-in rear', (0.66, BACK - 0.60, UP_MASTER_WC_X - 0.10, BACK - 0.26),
                (0.76, BACK - 0.64), (UP_MASTER_WC_X - 0.14, BACK - 0.64))

    # Mechanical equipment is an inferred placeholder; enclosure follows plan.
    box('Interior | Upper | HVAC equipment', (3.78, 13.04, z + 0.06),
        (4.50, 13.76, z + 1.78), M['int_steel'], 0.006)
    for k in range(10):
        box('Interior | Upper | HVAC grille slot', (3.88, 13.022, z + 0.30 + k * 0.07),
            (4.40, 13.039, z + 0.32 + k * 0.07), M['int_dark'])
    # Utility elevation: two W36 units above the 5-foot appliance clearance.
    mid = (UP_HALL_REAR + UP_UTILITY_REAR) / 2
    for i in (-1, 1):
        y = mid + i * 18 * INCH
        upper_pair('utility W36 %d' % i, UP_BED_X + HALF_WALL, y - 18 * INCH,
                   y + 18 * INCH, z + 60 * INCH, z + 102 * INCH, 0.305)
    for k, y in enumerate((11.40, 12.28)):
        box('Interior | Upper | laundry connection box %d' % k,
            (UP_BED_X + 0.058, y - 0.13, z + 0.93),
            (UP_BED_X + 0.09, y + 0.13, z + 1.10), M['int_trim'])
        if SECOND_FLOOR_LAUNDRY_APPLIANCES:
            box('Interior | Upper | optional laundry appliance %d' % k,
                (UP_BED_X + 0.13, y - 0.34, z),
                (UP_BED_X + 0.81, y + 0.34, z + 0.90), M['int_trim'], 0.008)
            interior_tube('Upper | laundry appliance front %d' % k,
                          (UP_BED_X + 0.81, y, z + 0.45),
                          (UP_BED_X + 0.83, y, z + 0.45), 0.23, M['int_dark'], 32)


def build_second_floor():
    before = {obj.name for obj in COL.objects}
    inset, z = 0.205, SECOND_FLOOR_Z
    front, rear = FRONT + inset, BACK - inset
    bx, sx = UP_BED_X, UP_SUITE_X
    # Each partition is emitted once; shared room boundaries are not doubled.
    walls = [
        # T junction: stop at the near face of the continuous hall wall.
        # A centerline endpoint would trigger two redundant L-corner fills.
        ('bedroom 2 east', (bx, front), (bx, UP_BED2_REAR - HALF_WALL), ()),
        ('bath 2 east', (UP_BATH2_X, front), (UP_BATH2_X, UP_BED2_REAR), ()),
        ('bath 2 hall entry', (bx, UP_BED2_REAR), (UP_BATH2_X, UP_BED2_REAR),
         ((0.18, 0.82, 'swing', False, -1),)),
        ('bedroom 2 hall and closet front', (inset, UP_BED2_REAR), (bx, UP_BED2_REAR),
         ((0.35, 1.50, 'bypass', False, 1), (2.42, 0.82, 'swing', True, -1))),
        ('bedroom closets shared back', (inset, UP_CLOSET_SPLIT), (UP_REACHIN_X, UP_CLOSET_SPLIT), ()),
        ('bedroom closets east', (UP_REACHIN_X, UP_BED2_REAR),
         (UP_REACHIN_X, UP_BED3_CLOSET_REAR), ()),
        ('bedroom 3 closet front', (inset, UP_BED3_CLOSET_REAR),
         (UP_REACHIN_X, UP_BED3_CLOSET_REAR), ((0.35, 1.50, 'bypass', False, 1),)),
        ('bedroom 3 hall entry', (UP_REACHIN_X, UP_HALL_REAR), (bx, UP_HALL_REAR),
         ((0.14, 0.86, 'swing', True, 1),)),
        # Mirror bedroom 2: butt the spine against the hall wall, avoiding duplicate corner fills.
        ('bedroom 3 and service spine', (bx, UP_HALL_REAR + HALF_WALL), (bx, UP_BED3_REAR), ()),
        ('bedroom 3 rear', (inset, UP_BED3_REAR), (bx, UP_BED3_REAR), ()),
        ('utility hall entry', (bx, UP_HALL_REAR), (sx, UP_HALL_REAR),
         ((sx - bx - 0.92, 0.78, 'swing', True, 1),)),
        ('HVAC service entry', (bx, UP_UTILITY_REAR), (sx, UP_UTILITY_REAR),
         ((sx - bx - 0.96, 0.80, 'swing', True, 1),)),
        # Upgrade: vanity backs onto HVAC; no old WC wall across the bath.
        ('HVAC to master vanity', (bx, UP_HVAC_REAR), (sx, UP_HVAC_REAR), ()),
        ('suite service and bath boundary', (sx, UP_HALL_REAR), (sx, rear),
         ((14.90 - UP_HALL_REAR, 0.80, 'swing', False, 1),)),
        # L-shaped closet wraps around the relocated rear WC. The passage
        # between closet and vanity/shower is open, not another partition.
        ('walk-in closet entry', (UP_WIC_X, UP_BED3_REAR),
         (UP_WIC_X, UP_MASTER_WC_FRONT), ((0.46, 0.78, 'swing', True, 1),)),
        ('master WC to closet', (UP_MASTER_WC_X, UP_MASTER_WC_FRONT),
         (UP_MASTER_WC_X, rear), ()),
        ('master WC front entry', (UP_MASTER_WC_X, UP_MASTER_WC_FRONT),
         (bx, UP_MASTER_WC_FRONT), ((0.96, 0.82, 'swing', True, 1),)),
        ('master WC to shower', (bx, UP_MASTER_WC_FRONT), (bx, rear), ()),
        ('master bedroom loft entry', (sx, UP_MASTER_FRONT), (UP_MASTER_CLOSET_END_X, UP_MASTER_FRONT),
         ((0.13, 0.88, 'swing', False, 1),)),
        ('master reach-in west', (UP_MASTER_CLOSET_X, UP_MASTER_FRONT),
         (UP_MASTER_CLOSET_X, UP_MASTER_CLOSET_REAR), ()),
        ('master reach-in bedroom opening', (UP_MASTER_CLOSET_X, UP_MASTER_CLOSET_REAR),
         (UP_MASTER_CLOSET_END_X, UP_MASTER_CLOSET_REAR),
         (((UP_MASTER_CLOSET_END_X - UP_MASTER_CLOSET_X - 1.65) / 2,
           1.65, 'bypass', False, 1),)),
    ]
    # Validate every opening before generating any upstairs partitions.
    for name, a, b, doors in walls:
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        for start, width, style, hinge, swing in doors:
            assert 0.06 <= start and start + width <= length - 0.06 + 1e-6, name
    for name, a, b, doors in walls:
        upper_partition(name, a, b, doors)

    wc = (UP_MASTER_WC_X, UP_MASTER_WC_FRONT, bx, rear)
    # Floor masks follow the upgraded partitions; neither old WC nor closet
    # flooring may overlap the new bath or leave an unassigned strip of hall.
    master_wic = (inset, UP_BED3_REAR, UP_WIC_X, rear)
    master_bath_bedroom_exclusion = (UP_WIC_X, UP_HVAC_REAR, bx, UP_BED3_REAR)
    closet3 = (inset, UP_CLOSET_SPLIT, UP_REACHIN_X, UP_BED3_CLOSET_REAR)
    master_closet = (UP_MASTER_CLOSET_X, UP_MASTER_FRONT,
                     UP_MASTER_CLOSET_END_X, UP_MASTER_CLOSET_REAR)
    bedroom3_hall = (UP_REACHIN_X, UP_CLOSET_SPLIT, bx, UP_HALL_REAR)
    # User requested ALL upstairs room floors carpeted, including bath, utility
    # and closet floors. Shower/tub surfaces remain their separate fixtures.
    # Room regions and full-depth stair exclusions are otherwise unchanged.
    rooms = [
        ('Bedroom 2', (inset, front, bx, UP_BED2_REAR), (), '11 ft 2 in x 10 ft 10 in'),
        ('Bedroom 2 closet', (inset, UP_BED2_REAR, UP_REACHIN_X, UP_CLOSET_SPLIT), (), ''),
        ('Bedroom 3', (inset, UP_CLOSET_SPLIT, bx, UP_BED3_REAR),
         (closet3, bedroom3_hall), '11 ft 2 in x 10 ft 9 in'),
        ('Bedroom 3 closet', closet3, (), ''),
        ('Bath 2', (bx, front, UP_BATH2_X, UP_BED2_REAR), (), ''),
        ('Utility', (bx, UP_HALL_REAR, sx, UP_UTILITY_REAR), (), ''),
        ('HVAC', (bx, UP_UTILITY_REAR, sx, UP_HVAC_REAR), (), ''),
        ('Master WC', wc, (), ''),
        ('Master walk-in closet', master_wic, (wc,), ''),
        ('Master bath', (UP_WIC_X, UP_HVAC_REAR, sx, rear),
         (wc, master_bath_bedroom_exclusion), ''),
        ('Master bedroom', (sx, UP_MASTER_FRONT, W - inset, rear),
         (master_closet,), '13 ft 9 in x 15 ft 1 in'),
        ('Master reach-in closet', master_closet, (), ''),
    ]
    covered = []
    for name, rect, holes, brochure_size in rooms:
        pieces = [rect]
        for hole in holes:
            pieces = [p for r in pieces for p in subtract_rect(r, hole)]
        for piece in pieces:
            assert not rectangles_overlap(piece, STAIR_HOLE), name + ' overlaps stair opening'
            assert not any(rectangles_overlap(piece, r) for r in covered), name + ' floor overlap'
        covered.extend(pieces)
        obj = interior_floor('Upper | ' + name, rect, holes=holes,
                             slab_z=UPPER_FLOOR, floor_z=z, carpet=True)
        if obj:
            obj['room'] = name
            obj['brochure_room_size_reference'] = brochure_size
            obj['dimension_note'] = 'Fitted to existing shell; source label is not an as-built measurement'
    exclusions = tuple(covered) + (STAIR_HOLE, STAIR_LANDING)
    if not BUILD_FIRST_FLOOR:
        build_stair_landing()  # Carpet stays consistent in upper-floor-only mode.
    loft = interior_floor('Upper | loft and connecting hall',
                          (inset, front, W - inset, rear), holes=exclusions,
                          slab_z=UPPER_FLOOR, floor_z=z, carpet=True)
    loft['room'] = 'Loft and hall'
    loft['brochure_room_size_reference'] = 'Loft: 11 ft 0 in x 16 ft 0 in'

    # Solid drywall replaces the loft balusters. Keep its full thickness on
    # the floor-plate side of the hole, with no wall across the front arrival.
    hx0, hy0, hx1, hy1 = STAIR_HOLE
    guard_x = STAIR_X0 - INTERIOR_WALL_T
    upper_guard('loft stair edge', (guard_x, hy0), (guard_x, hy1))
    box('Landing | drywall end return', (STAIR_X0 - INTERIOR_WALL_T/2, hy0-.012, UPPER_FLOOR),
        (STAIR_X0 + INTERIOR_WALL_T/2, hy0, SECOND_FLOOR_Z + STAIR_DRYWALL_HEIGHT), M['int_wall'])
    # The straight master/closet wall closes the rear of this opening. A second
    # rear guard would overlap that wall; leave the front stair arrival open.
    if BUILD_SECOND_FLOOR_CEILINGS and not SECOND_FLOOR_CUTAWAY:
        # MASTER BEDROOM TRAY: remove the original ceiling inside the recess,
        # rather than placing a raised panel above an unbroken flat slab.
        # Center on the clear sleeping rectangle behind the reach-in closet.
        border = MASTER_CEILING_BORDER
        tx0 = sx + INTERIOR_WALL_T / 2 + border
        tx1 = W - inset - border
        ty0 = UP_MASTER_CLOSET_REAR + INTERIOR_WALL_T / 2 + border
        ty1 = rear - border
        tray_rect = (tx0, ty0, tx1, ty1)
        raised_z = SECOND_CEILING_Z + MASTER_CEILING_RECESS_RISE
        lining_t = 0.025
        assert tx0 < tx1 and ty0 < ty1, 'Master ceiling border leaves no recess'
        # Conservative clearance to the retained hipped roof deck at all
        # corners of the raised panel, including its enclosing side lining.
        roof_run = min(tx0 - lining_t + OVERHANG,
                       W + OVERHANG - tx1 - lining_t,
                       ty0 - lining_t - FRONT + OVERHANG,
                       BACK + OVERHANG - ty1 - lining_t)
        assert raised_z + 0.10 < ROOF_EAVE + roof_run * MAIN_PITCH - 0.10
        ceiling = Geometry()
        for a, b, c, d in subtract_rect((inset, front, W - inset, rear), tray_rect):
            ceiling.box((a, b, SECOND_CEILING_Z), (c, d, SECOND_CEILING_Z + 0.10))
        ceiling.finish('Interior | Upper | ceiling with master tray opening', M['int_ceiling'])
        # The cut slab supplies the lowest 10 cm of the vertical reveal.
        # Continue its four sides upward without intruding into the opening.
        reveal = Geometry()
        for a, b, c, d in ((tx0 - lining_t, ty0 - lining_t, tx0, ty1 + lining_t),
                            (tx1, ty0 - lining_t, tx1 + lining_t, ty1 + lining_t),
                            (tx0, ty0 - lining_t, tx1, ty0),
                            (tx0, ty1, tx1, ty1 + lining_t)):
            reveal.box((a, b, SECOND_CEILING_Z + 0.10), (c, d, raised_z))
        reveal.finish('Interior | Upper | master tray vertical reveals', M['int_ceiling'])
        tray = box('Interior | Upper | master bedroom raised tray ceiling',
                   (tx0 - lining_t, ty0 - lining_t, raised_z),
                   (tx1 + lining_t, ty1 + lining_t, raised_z + 0.10), M['int_ceiling'])
        tray['room'] = 'Master bedroom'
        tray['recess_rise_m'] = MASTER_CEILING_RECESS_RISE
        tray['perimeter_border_m'] = border
        COL['master_bedroom_ceiling'] = 'Centered upward-recessed tray; border and rise inferred'
        COL['master_bedroom_center_ceiling_height_m'] = raised_z - z
    if BUILD_SECOND_FLOOR_FIXTURES:
        build_second_floor_fixtures()
    for obj in COL.objects:
        if obj.name not in before:
            obj['floor_level'] = 2
            obj['reference'] = 'Main upper plan with masterbath.png upgrade and guest double vanity; mirrored with shell'
    COL['second_floor_interior'] = True
    COL['second_floor_finish'] = 'User requested matching carpet in all upstairs rooms, halls and closets; shower/tub surfaces unchanged'
    COL['second_floor_rooms'] = '; '.join(room[0] for room in rooms) + '; Loft and hall'
    COL['second_floor_ceiling_height_m'] = SECOND_CEILING_Z - z
    COL['second_floor_doors_open'] = SECOND_FLOOR_OPEN_DOORS
    COL['second_floor_cutaway'] = SECOND_FLOOR_CUTAWAY
    COL['second_floor_limitations'] = ('Plan fitted to existing FH-1 shell; stair opening corrected '
                                      'to preserve the straight master/loft wall and reach-in closet. '
                                      'Finishes, fixture details and door sizes inferred. '
                                      'Master bath upgrade follows masterbath.png; master bedroom tray ceiling added with inferred dimensions.')


def fixture_light(name, position, watts, shape='DISK', length=None):
    """Local -Z points down. Light objects bypass Geometry.finish's mirror."""
    if not ENABLE_REAL_LIGHTING or watts <= 0:
        return
    x, y, z = position
    data = bpy.data.lights.new('Honor | ' + name, 'POINT' if shape == 'POINT' else 'AREA')
    data[TAG] = True
    data.energy = watts
    data.color = (1.0, 0.76, 0.54) if shape == 'DISK' else (1.0, 0.68, 0.41)
    data.use_shadow = True
    if shape == 'POINT':
        data.shadow_soft_size = 0.027
    else:
        data.shape = shape
        data.size = 0.12 if shape == 'DISK' else 0.024
        if length is not None:
            data.size_y = length
    obj = bpy.data.objects.new(data.name, data)
    obj[TAG] = True
    obj.location = (W - x if RIGHT_HAND_GARAGE else x, y, z)
    COL.objects.link(obj)
    return data


def glowing_material(name, rgb, strength):
    mat = material(name, rgb)
    if ENABLE_REAL_LIGHTING:
        inputs = mat.node_tree.nodes.get('Principled BSDF').inputs
        color = 'Emission Color' if 'Emission Color' in inputs else 'Emission'
        inputs[color].default_value = (1.0, 0.76, 0.54, 1.0)
        inputs['Emission Strength'].default_value = strength
    return mat


def ceiling_group(room, level, z, points, prewire=False):
    # Place emitters just below the lens, never inside the ceiling.
    if not prewire:
        for i, (x, y) in enumerate(points, 1):
            fixture_light('%s downlight %d' % (room, i), (x, y, z - 0.014), RECESSED_WATTS)
    # Plan marks are centers. Diameters and trim profiles are inferred.
    g = Geometry()
    for x, y in points:
        layers = ((0.052, 0.005, 0),) if prewire else (
            (0.091, 0.008, 0), (0.072, 0.010, 1), (0.063, 0.011, 2))
        for radius, drop, material_index in layers:
            g.prism([(x + radius * math.cos(i * math.tau / 16),
                      y + radius * math.sin(i * math.tau / 16), z - drop)
                     for i in range(16)], (0, 0, 0.002 if drop > 0.008 else drop), material_index)
    label = 'prewire caps' if prewire else 'recessed trim'
    obj = g.finish('Lighting | ' + room + ' | ' + label,
                   [M['int_trim'], M['int_dark'], M['downlight_lens']])
    obj['level'] = level
    obj['fixture_count'] = len(points)
    obj['fixture_type'] = label


def build_lighting():
    # real_home 135204/217 standard, 135225/229 blue selections. 135238/244
    # are spacing guides ONLY. In these rotated plans the pool is on the left:
    # page-down = +X, page-left = +Y before Geometry.finish mirrors once.
    M['downlight_lens'] = (glowing_material('Downlight lens', (0.96, 0.95, 0.91), 2.0)
                           if ENABLE_REAL_LIGHTING and RECESSED_WATTS > 0 else M['int_ceiling'])
    def four(x, y, dx, dy):
        return [(x + i * dx * INCH, y + j * dy * INCH) for i in (-1, 1) for j in (-1, 1)]

    if BUILD_FIRST_FLOOR and BUILD_FIRST_FLOOR_CEILINGS:
        z = INTERIOR_CEILING_Z
        # garage_leds.png: page vertical runs across the garage (local X).
        length = 48*INCH
        lens = glowing_material('Garage LED diffuser', (.98,.98,.97), 3 if GARAGE_LED_WATTS>0 else 0)
        for i, (x,y,h) in enumerate(((GARAGE_W/2,4.20,GARAGE_EAVE-.015), (1.93,8.56,z)), 1):
            label = 'Garage LED %d' % i
            box(label+' housing', (x-length/2,y-.05,h-.032), (x+length/2,y+.05,h), M['int_trim'], .004)
            box(label+' lens', (x-length/2,y-.042,h-.055), (x+length/2,y+.042,h-.032), lens, .007)
            light = fixture_light(label, (x,y,h-.058), GARAGE_LED_WATTS, 'RECTANGLE')
            if light:
                light.size, light.size_y = length, .084
                light.color = (1,.89,.76)
        great = (W - LINING - 98.5 * INCH, BACK - LINING - 83.5 * INCH)
        den = ((GARAGE_EXTENSION_X + HALF_WALL + FOYER_X - DEN_SIDE_T / 2) / 2,
               (FRONT + LINING + DEN_REAR_Y - HALF_WALL) / 2)
        cafe = (5.45, 11.66)
        ceiling_group('Great room', 1, z, four(*great, 48, 36))
        ceiling_group('Den', 1, z, four(*den, 30, 30))
        ceiling_group('Cafe', 1, z, four(*cafe, 30, 30))
        foyer = (FOYER_X + DEN_SIDE_T / 2 + 27.5 * INCH)
        ceiling_group('Foyer', 1, z, [(foyer, 7.2), (foyer, 9.25)])
        ceiling_group('Mud room and pantry', 1, z, [(0.94, 11.22), (2.79, 11.22)])
        # Six kitchen recessed lights retained per user clarification.
        ceiling_group('Kitchen', 1, z, [(x, y) for x in (1.18, 2.25)
                                        for y in (12.98, 14.51, 16.04)])
        ceiling_group('Island pendant', 1, z, [(3.0, y) for y in (13.7, 14.51, 15.32)], True)
        ceiling_group('Fan and cafe', 1, z, [great, den, cafe], True)
        ceiling_group('Lanai', 1, 3.025, [(LANAI_W / 2 + i * 48 * INCH, BACK + LANAI_D / 2)
                                          for i in (-1, 1)])
        ceiling_group('Lanai fan', 1, 3.025, [(LANAI_W / 2, BACK + LANAI_D / 2)], True)
        # No front-porch recessed light is marked in r1.png.
    if BUILD_SECOND_FLOOR and BUILD_SECOND_FLOOR_CEILINGS and not SECOND_FLOOR_CUTAWAY:
        z = SECOND_CEILING_Z
        ceiling_group('Loft', 2, z, four(7.02, 8.57, 42, 36))
        ceiling_group('Upstairs hall', 2, z, [(x, (UP_BED2_REAR + UP_HALL_REAR) / 2)
                                              for x in (3.16, 5.0)])
        # Both lights sit on the high ceiling, inset equally from the opening ends.
        stair_x = (STAIR_X0 + STAIR_X1) / 2
        # Two stairwell recessed lights retained per user clarification.
        ceiling_group('Stairwell', 2, z, [(stair_x, STAIR_Y0 + 0.50),
                                          (stair_x, STAIR_HOLE[3] - 0.50)])
        # Keep the bedroom fan prewires without adding bedroom recessed lights.
        # r2.png marks fan prewires, but no recessed lights in any bedroom.
        # Vanity cans are not marked on the supplied plan either.
        ceiling_group('Master shower', 2, z, [(UP_MASTER_SHOWER_WINDOW_X, 16.39)])
        ceiling_group('Guest tub', 2, z, [((UP_BED_X + UP_BATH2_X) / 2, FRONT + 0.615)])
        ceiling_group('Walk-in closet', 2, z, [(1.04, 15.71)])
        ceiling_group('Utility', 2, z, [(4.92, 11.87)])
        ceiling_group('Bedroom and loft fan', 2, z, [(1.91, 8.09), (1.91, 12.84), (7.02, 8.57)], True)
        ceiling_group('Master tray fan', 2, z + MASTER_CEILING_RECESS_RISE,
                      [((UP_SUITE_X + HALF_WALL + W - LINING) / 2,
                        (UP_MASTER_CLOSET_REAR + HALF_WALL + BACK - LINING) / 2)], True)


def garage_lanterns():
    # Farmhouse coach pair, 10.5 x 21 x 10 inches, open frames for export.
    bronze = material('coach lantern | oil rubbed bronze', (0.20, 0.175, 0.145))
    bulb = glowing_material('coach lantern | warm bulb', (1.0, 0.89, 0.67),
                            3.0 if COACH_WATTS > 0 else 0.0)
    for center in (0.27, GARAGE_W - 0.27):
        g = Geometry()
        def p(x, y, h):
            return (center + x * INCH, -0.035 + y * INCH, FF + 1.62 + h * INCH)
        g.box(p(-3, -0.65, 2), p(3, 0, 16))
        # Turn only the cage around the bulb; keep plate and loop facing the street.
        cage_start = len(g.vertices)
        for y in (-10, -1.25):
            for x in (-5.25, 4.58):
                g.box(p(x, y, 0), p(x + 0.67, y + 0.65, 13))
            g.box(p(-5.25, y, 0), p(5.25, y + 0.65, 0.65))
        for x in (-5.25, 4.58):
            g.box(p(x, -9.35, 0), p(x + 0.67, -1.25, 0.65))
        for i in range(10):
            t, u = i * math.pi / 10, (i + 1) * math.pi / 10
            g.prism([p(r * math.cos(a), -10, 13 + r * math.sin(a))
                     for r, a in ((5.25, t), (5.25, u), (4.65, u), (4.65, t))], (0, 9.4 * INCH, 0))
        # Shift outward 0.55 inches so the deeper cage meets the mounting plate.
        cx, cy, _ = p(0, -5.3, 0)
        g.vertices[cage_start:] = [(cx - (y - cy), cy + (x - cx) - .55 * INCH, z)
                                   for x, y, z in g.vertices[cage_start:]]
        g.box(p(-2.2, -7.5, 17.6), p(2.2, -3.1, 19.2))
        g.box(p(-0.9, -6.2, 13), p(0.9, -4.4, 17.8))
        for i in range(6):
            t, u = i * math.pi / 6, (i + 1) * math.pi / 6
            g.prism([p(r * math.cos(a), -5.45, 19.1 + r * math.sin(a))
                     for r, a in ((1.9, t), (1.9, u), (1.56, u), (1.56, t))], (0, 0.3 * INCH, 0))
        g.finish('Garage | arched coach lantern', bronze)
        fixture_light('Garage coach', p(0, -5.3, 5.6), COACH_WATTS, 'POINT')
        interior_oval('coach bulb', p(0, -5.3, 7),
                      [(r * INCH, r * INCH, h * INCH) for r, h in ((0.4, 0), (1.3, 1),
                        (1.3, 3.6), (0.7, 5), (0.7, 6))], bulb, 10)


if BUILD_LIGHT_TRIM and (BUILD_FIRST_FLOOR or BUILD_SECOND_FLOOR):
    build_lighting()
if BUILD_COACH_LIGHTS:
    garage_lanterns()
if BUILD_FIRST_FLOOR:
    build_first_floor()
if BUILD_SECOND_FLOOR:
    build_second_floor()

# Frame-only glazing: remove actual pane objects from this house only.
# Run after assembly so helpers can still attach metadata to their panes.
# Keep window frames, sash grids, slider rails and shower framing intact.
# Appliance panels and mirrors use other materials and are unaffected.
glazing_materials = {M['glass'], M['clear_glass']}
removed_glazing = 0
for obj in list(COL.objects):
    if obj.type != 'MESH':
        continue
    is_pane = any(mat in glazing_materials for mat in obj.data.materials)
    # A pull attached only to the removed shower door would otherwise float.
    is_glass_pull = obj.name == 'Interior | Upper | master shower door pull'
    if is_pane or is_glass_pull:
        data = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if data.users == 0:
            bpy.data.meshes.remove(data)
        removed_glazing += int(is_pane)
COL['glazing_finish'] = 'Clear lanai slider panes; frame-only windows and shower'
COL['glazing_opacity'] = 0.0
COL['removed_glazing_meshes'] = removed_glazing
print('Frame-only glazing: removed %d pane objects.' % removed_glazing)

# Selection, cameras, lighting, world and units are unchanged.
# Standard/sRGB color management is configured above.
bpy.context.view_layer.update()
print('Honor FH-1 house created: %d objects in %s, including %d lights.' %
      (len(COL.objects), COLLECTION_NAME, sum(o.type == 'LIGHT' for o in COL.objects)))
print('Front is -Y. Unseen elevations and roof dimensions are approximations.')
print('Glazing: clear lanai sliders, satin entry insert, frame-only windows and shower.')
print('GLB: re-export the rebuilt house to apply frame-only glazing.')
if BUILD_FIRST_FLOOR:
    print('First-floor interior added; mirrored with the right-hand garage: %s.' % RIGHT_HAND_GARAGE)
    print('Includes rear garage bay, service/pantry rooms, enclosed den, foyer, powder, kitchen, cafe and great room.')
    print('Downstairs indoor flooring: former upstairs oak planks; garage, porch and lanai unchanged.')
    print('Den: solid rear wall and inward-opening foyer double doors; DEN_DOORS_OPEN = %s.' % DEN_DOORS_OPEN)
    print('Plan-aligned stairs: carpeted treads, risers and landing; solid drywall separators, no balusters.')
    print('Neutral carpet color and drywall half-wall height are placeholders; powder clearance retained.')
    print('Optional kitchen refrigerator: %s.' % FIRST_FLOOR_REFRIGERATOR)
if BUILD_SECOND_FLOOR:
    print('Second floor: master suite, bedrooms 2/3, bath 2, closets, utility, HVAC and loft.')
    print('All upstairs room floors and stairs: matching carpet; shower/tub surfaces unchanged.')
    print('Upper ceiling: 8 ft 8 in. Upgraded master bath; optional appliances: %s.' % SECOND_FLOOR_LAUNDRY_APPLIANCES)
    print('Master upgrade: HVAC-wall double vanity, wider rear shower, rear WC/window and L-shaped closet.')
    print('Prior guest-bath double vanity and added side windows retained.')
    print('Room sizes fitted to the FH-1 shell; straight master boundary and full-width reach-in closet.')
    if SECOND_FLOOR_CUTAWAY:
        print('CUTAWAY ACTIVE: main roof and upper ceiling omitted. Disable before full-house export.')
if BUILD_FIRST_FLOOR or BUILD_SECOND_FLOOR:
    print('All materials are lit. Interior finishes, fixture details and stair dimensions are inferred.')
    print('Reload honor.py in Blender and rerun; inspect both floors, then re-export the GLB.')
