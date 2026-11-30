---
name: occupancy-place-segmentation
description: Use when segmenting rooms, corridors, places, semantic regions, or object-to-place ownership from ROS/Nav2/RTAB-Map .pgm/.png occupancy maps for semantic navigation workflows.
---

# Occupancy Place Segmentation

## Overview

Use this skill to create authoritative `place_id_mask` outputs from occupancy maps. The mask is the primary artifact; overlays are only derived visualizations for human review.

## Runtime Prerequisites

- Before processing, check the tools and libraries required by the chosen image decoder and segmentation method in the selected environment. Use suitable existing tools; do not require a fixed Python package stack when the chosen method does not need it.
- If a required item is missing or unusable, **report the confirmed missing item or error, give installation or repair instructions appropriate to the user's environment, and stop the task.** For a missing Python package, provide `python -m pip install <distribution-name>` using the selected interpreter and the actual package distribution name. For Python itself or other tools, link their official installation guide; [Python downloads](https://www.python.org/downloads/) is the starting point for Python. Do not report untested packages as missing when the interpreter is unavailable.
- Do not install or upgrade software, create environments, or ask whether to install. The user installs it and requests another attempt; recheck then. Apply the same policy if a runtime prerequisite fails during processing.

## Structuring This Skill

This is a workflow-based skill. Follow the required processing order exactly:

1. Original Occupancy Map
2. Occupancy Encoding Check and Known Pixel Extraction
3. Semantic Place Intent Extraction
4. Place Segmentation
5. `place_id_mask` Generation
6. Overlay Visualization (optional)

Never skip step 5. Overlay generation without a `place_id_mask` is invalid.

## Occupancy Place Segmentation Rules

### Core Principle

Place segmentation is a mask-generation task. The primary output is always `place_id_mask`. All visualizations must be derived from the generated mask.

The occupancy map is authoritative and immutable.

### Semantic Evidence Gate

Before choosing the place count, classify the available semantic evidence:

1. explicit labels or target place count from the user
2. reference overlay, prior mask, or user-approved example
3. strong topology: enclosed rooms, dead-end branches, narrow doorways, corridor mouths, wall-bounded semi-open side regions, branch-attached alcoves
4. weak visual cues only: map size, clutter, furniture-like obstacles, scan texture, broad rectangular areas, or apparent left/right halves

Use evidence in that order. Stronger evidence overrides weaker evidence.

If only weak visual cues exist, do not create a detailed room-like segmentation. Default to the smallest defensible set of places and ask for a target count or reference overlay when the choice would materially change the result.

If a reference overlay is supplied after an earlier result, treat it as corrective semantic intent and regenerate the mask to match its place count and labels unless the user asks otherwise.

When strong topology is present, it is semantic evidence even without labels or a target count. Do not downgrade clear doorways, bottlenecks, dead-end branches, nested side pockets, or wall-bounded appendages to "weak visual cues" merely because the user did not provide labels. A low-count default must still preserve these topologically distinct places.

### Reference-Free Map Rule

When the user supplies only an occupancy PNG/PGM and no labels, target count, prior mask, or approved overlay, operate in reference-free mode:

- derive all place candidates from free-space topology, not visual impression
- keep the largest shared open component as one place unless a candidate boundary passes the topology tests below
- choose the lowest defensible place count that preserves clear rooms, dead-end branches, corridor mouths, and nested pockets
- treat ambiguous semi-open bays as main shared space unless they are bounded side regions behind a narrow mouth
- report the assumed place count and the topology evidence for every split

Reference-free mode must not infer a richer semantic floorplan than the occupancy topology supports. If two plausible counts differ materially, ask for a target count or produce the lower-count mask with the ambiguity reported.

### Generalized Topology Extraction Rule

For arbitrary PNG/PGM grid maps, use reusable topology features before manual judgment. A valid generalized workflow is:

1. determine the source occupancy encoding using the Known-Mask Extraction Rule, then extract `free`, `occupied`, and `unknown` without changing source pixel coordinates
2. compute free-space connected components and choose the major traversable component
3. identify candidate narrow connectors using distance-to-obstacle/unknown, contour necks, skeleton branch points, or local passage width
4. for each candidate neck, evaluate the regions on both sides by area, dead-end status, wall/unknown/obstacle boundedness, and whether each side is navigable
5. accept a split only when the boundary corresponds to a doorway, corridor mouth, narrow connector, dead-end branch, or explicit user/reference boundary
6. reject candidate splits that only follow coordinates, rectangular extents, apparent left/right halves, furniture clutter, scan texture, or broad open continuity
7. generate `place_id_mask` from accepted topology boundaries only

This rule allows reusable helper code or manual analysis that computes topology features. It forbids per-map hard-coded coordinate rectangles, seed points, or direction-specific assumptions as the segmentation method.

### Occupancy Preservation Rule

Never modify, reconstruct, regenerate, redraw, enhance, clean, or beautify the original occupancy image. The original raster is immutable and all outputs must be derived directly from it.

### Pixel-Exact Geometry Rule

The original image geometry must remain unchanged.

Do not use:

- scaling
- resizing
- rotation
- perspective transforms
- coordinate remapping
- cropping

For every output pixel:

```text
output(x, y) corresponds exactly to source(x, y)
```

The source coordinate system is authoritative.

### Known-Mask Extraction Rule

Determine what the source pixels mean before extracting traversable space. Read any supplied or matching map YAML, resolving its `image` path relative to the YAML file. Check the producing tool, image bit depth, `mode`, `negate`, `free_thresh`, and `occupied_thresh`. Explicit metadata or a user-provided encoding takes precedence over conventional pixel values.

For a Nav2 **trinary** map, obtain normalized grayscale `g` in `[0, 1]` after the source loader's grayscale and bit-depth conversion, then use its actual metadata:

```text
occupancy = 1 - g if negate == 0 else g
free = occupancy <= free_thresh
occupied = occupancy >= occupied_thresh
unknown = neither free nor occupied
```

Validate `0 <= free_thresh < occupied_thresh <= 1` before applying this example. The [Nav2 Jazzy map loader](https://api.nav2.org/nav2-jazzy/html/map__io_8cpp_source.html) first converts grayscale to 8-bit `Magick::CharPixel`, then divides those converted values by 255, including for higher-bit-depth source images. Preserve that conversion when matching its behavior. Normalize native pixels by their declared intensity range only when that is the documented decoding convention; direct 16-bit normalization may differ from an 8-bit loader near thresholds. Do not divide raw 16-bit values by 255. Match the source loader's threshold comparisons and unknown/alpha handling.

For `scale`, `raw`, inverted maps, or another producer's encoding, decode according to that format or an existing trusted loader. Do not apply trinary grayscale rules to raw occupancy values or treat intermediate scale values as automatically traversable. Preserve the source image orientation and coordinates if a loader converts to a ROS map frame.

When metadata is absent:

- If the image uses only the conventional ROS trinary palette `{0, 205, 254}`, it is reasonable to assume `0 = occupied`, `205 = unknown`, and `254 = free`. State that assumption before segmentation; producer information or user instructions override it.
- If other values occur, such as a binary `{0, 255}` map, inspect supplied producer documentation or request the pixel encoding. Do not guess that bright pixels are free or that source value `255` is unknown. Do not produce a final mask while the encoding remains unresolved.

For example, in an 8-bit trinary image with `negate: 0` and `free_thresh: 0.196`, grayscale values `254`, `255`, and `250` all classify as free. The value `205` is not universally unknown, and `0` is not universally occupied; their meaning depends on the source encoding.

Place assignment is allowed only on known traversable pixels:

```text
known = not unknown
assignable = free and known
```

Initialize `place_id_mask` with `0`, set decoded unknown pixels to `255`, and assign place IDs only to `assignable` pixels. Occupied or other non-traversable known pixels remain `0`. The output mask's `255` sentinel is independent of the source image's pixel encoding.

### Place Extraction Rule

Places must be extracted from free-space occupancy regions. Place segmentation must operate only on traversable pixels.

Each assigned place must correspond to a spatially coherent region. Disconnected regions must not share the same `place_id` unless explicitly justified.

### Semantic Intent Rule

Place segmentation is not a generic image-partitioning task. Before assigning pixels, determine the intended semantic places from the user's prompt, labels, reference overlay, prior mask, map topology, doorways, narrow connectors, and enclosed or semi-enclosed free-space structure.

If the user provides a reference overlay or says it is close to correct, preserve its semantic intent:

- keep the same place count unless the user asks otherwise
- keep the same labels or label family when visible
- treat large shared open areas as one place when the reference shows one place
- separate only rooms, corridors, alcoves, or branches that are topologically distinct

The reference overlay is guidance for place identity only. Do not copy its pixels as authoritative geometry unless the user explicitly asks for that. The generated `place_id_mask` must still be derived from the occupancy map.

### Open Shared Area Default Rule

For unlabeled office, lobby, hall, atrium, warehouse, or open-floor maps, the largest shared traversable region defaults to one semantic place.

Do not split that shared region into west/east/north/south zones, bays, or pseudo-rooms unless at least one of these is true:

- the user supplied labels, a target count, a reference overlay, or a prior mask showing the split
- there is a clear doorway, bottleneck, corridor mouth, wall enclosure, or dead-end branch separating the region
- the region is topologically separate in traversable free space

Furniture-like obstacles, desks, pillars, scan noise, long open walls, or a large bounding box do not justify splitting the shared area. Semi-open desk clusters inside one open floor usually remain part of the main place.

### Semi-Open Side-Region Closure Rule

Some office maps contain side regions that are topologically meaningful even though one side is open to the main shared area. Do not absorb these into the main open area merely because no full wall closes the boundary.

Create a separate side-region place when all of these are true:

- it is attached to the main shared area through a corridor mouth, neck, doorway-like constriction, or clear side opening
- most of the candidate region is wall-bounded or obstacle-bounded on multiple sides
- it contains or leads to a compact side room, alcove, stair/elevator-like pocket, service nook, or dead-end branch
- a human semantic labeler would likely close the open side at the mouth rather than label it as part of the main hall

When these conditions hold, close the open side at the narrowest defensible mouth and label the traversable pixels beyond that mouth as one coherent side region until the next doorway, bottleneck, or room boundary.

This rule is intended for branch-like appendages and side pockets, not for splitting broad open areas. Do not use it to create arbitrary left/right, north/south, bay, or coordinate-grid regions inside the largest shared space.

Do not apply this rule to a broad side bay merely because it touches a compact pocket. The approach region must itself be mostly bounded by walls, unknown space, or obstacles and must be reached through a narrower mouth than the body of the shared open area. If the opening to the main space is broad and the candidate boundary would be a long straight cut across open free space, merge the bay into the main shared place and isolate only the topologically supported pocket, if any.

If the branch contains a compact service, stair, elevator, storage, restroom-like, or equipment pocket at its end, do not isolate only the small innermost pocket while leaving its open-side ante-room, vestibule, or approach bay assigned to the main shared area. When that ante-room is mostly bounded by walls, unknown space, or obstacles and is reachable from the main area through the same side opening, it belongs to the same side-region place unless there is a stronger internal doorway or bottleneck that makes it a separate navigable place.

For these open-side service regions, the closure boundary should be placed at the mouth where the side region opens into the large shared area, not at the narrow inner doorway to the service/stair/elevator pocket. A result that labels the innermost service pocket as a side place but leaves the attached open-side bay as main open area is under-segmentation.

### Outer-Mouth Ante-Room Closure Rule

A common failure is a pocket-only split: the compact side pocket is labeled as its own place, but the semi-open ante-room, approach bay, or vestibule immediately in front of it remains assigned to the main shared area. This is invalid when the ante-room and pocket are reached through the same side-region mouth.

When a side pocket has an attached ante-room or approach bay:

- locate the outer mouth where the side region opens into the main shared area before locating any inner doorway
- close the region at that outer mouth, not at the pocket body edge or inner doorway
- include the traversable approach pixels between the outer mouth and the compact pocket in the side-region place
- treat thin scan gaps, furniture-like clutter, partial wall returns, or a small inner neck as insufficient reasons to leave the approach bay in the main place
- if a colored side region touches only the innermost pocket while main-space color fills the bounded approach bay, revise the mask before output

Use this rule for service, stair, elevator, storage, restroom-like, and branch-attached room pockets. It also applies to upper/lower side-branch rooms when a wall-bounded approach bay leads into the room. It does not justify splitting an open floor where no bounded approach bay or branch mouth exists.

This rule has a required boundedness gate. Move the boundary outward only when the intermediate approach bay is bounded on multiple sides and the outer mouth is a real constriction. If the "outer mouth" is simply a wide opening into the largest open area, keep the boundary at the inner doorway/pocket neck or merge the whole candidate into main space. Over-expanding a side place into a broad open hall is over-segmentation.

### Corridor-Mouth Grouping Rule

When a side corridor or connector leads to one or more attached pockets, group the connector and its attached pocket into the same place unless there is a clear doorway, bottleneck, wall separation, or user/reference label requiring a split.

Small traversable pockets connected through that corridor must not be discarded as scan artifacts only because their pixel count is small. Treat them as part of the side region when they are contiguous with, or only reachable through, the corridor/side-region branch.

Use a separate place for a tiny pocket only when it is a spatially coherent room-like dead end with its own doorway/bottleneck and enough area to be navigationally meaningful. Otherwise merge it into the parent side corridor/region.

This grouping rule must not erase nested room identity inside a branch. If a branch contains two or more wall-bounded pockets separated from each other by a doorway-like neck, narrow connector, or clear occupancy constriction, evaluate each pocket as its own place candidate before merging the whole branch. Group only the connector or ambiguous slivers with the owning pocket; do not automatically merge distinct upper/lower or inner/outer pockets just because they share a parent branch.

For office side branches, a split between adjacent pockets is required when all of these hold:

- both pockets are spatially coherent and large enough to navigate within
- the connection between them is narrower than the bodies of both pockets
- each pocket is bounded by walls, obstacles, or unknown space on multiple sides
- a human semantic labeler would likely place separate labels inside the two pocket bodies

If these conditions hold, assigning the whole branch to one place is under-segmentation.

### Tiny Artifact vs Attached Pocket Rule

Leave tiny free-space fragments unassigned only when they are disconnected from the main traversable free-space component or appear to be isolated scan speckles/slivers.

Do not leave a small traversable area unassigned when it is part of the largest connected free-space component and lies beyond a valid corridor mouth, doorway, or semi-open side-region closure. In that case, assign it to the semantically owning region.

### Oversegmentation Prohibition Rule

Do not split a single open free-space component into multiple places merely because it is large, elongated, visually complex, or closer to different seeds.

Forbidden as primary segmentation methods unless the user explicitly asks for them:

- plain Euclidean Voronoi
- geodesic Voronoi over many arbitrary seeds
- grid-based tiling
- uniform clustering
- seed flooding that creates boundaries through open space without a doorway, bottleneck, wall, or user-provided semantic boundary

Large halls, lobbies, atriums, and open office floors should usually remain one place. Door-connected side rooms, dead-end branches, narrow appendages, and separately labeled reference regions should become separate places.

Additional forbidden rationalizations:

- "This side looks like a bay" when it is still broadly open to the main floor
- "The map is large, so it needs more regions"
- "The left side and right side should be separate" without a doorway, bottleneck, wall, label, or reference split
- "A rectangular coordinate cut is good enough" through open space
- "Sparse unknown pixels or scan gaps make separate rooms" when the semantic area is still one shared place

### Topology Split Acceptance Rule

Every proposed split in reference-free mode must pass all of these checks:

- **neck evidence:** the boundary lies on a local narrow passage, doorway-like constriction, corridor mouth, or skeleton/contour neck
- **body contrast:** at least one side beyond the neck forms a navigable body, dead end, room-like pocket, or branch that is wider or more enclosed than the neck
- **boundedness:** the separated body is bounded by occupied, unknown, or obstacle pixels on multiple sides, or is a clear dead-end corridor
- **non-open-cut:** the boundary does not run as a long straight line across broad open free space
- **count discipline:** the split improves semantic place identity without inventing arbitrary zones inside the largest shared area

If any check fails, merge the candidate into the broader owning place or ask for user intent. A split supported only by a hand-picked polygon, bounding box, or cardinal direction fails this rule.

### Broad-Opening Veto Rule

Before accepting a side-region or ante-room split, check the opening from the candidate region into the main shared space:

- If the opening is broad relative to the candidate body, the candidate is usually part of the main shared place.
- If the closure line would be longer than the local neck/doorway width and would visibly cut open floor, reject it.
- If the candidate contains only a small compact pocket plus a broad unbounded apron, split only the compact pocket at its actual neck or merge the apron with main space.
- If no stable neck can be identified from occupancy topology, do not create a separate place from that side bay.

This veto overrides the under-split rules. Under-split prevention must not create over-splits in open shared space.

### Ambiguity and Target Count Rule

If no labels, reference overlay, target count, or clear semantic boundary criteria are provided, do not invent a high-granularity segmentation. Prefer a conservative segmentation:

1. one place per major connected traversable area
2. plus clearly separable rooms, branches, or dead-end appendages
3. leave uncertain tiny scan artifacts unassigned

If several plausible segmentations differ materially, ask for the target place count or a reference overlay before producing the final mask. If continuing without clarification, state the assumed semantic place count before generating outputs.

When continuing without clarification, keep the assumed count low. A useful pressure test:

```text
Would a human likely label this as one shared space from occupancy topology alone?
```

If yes, keep it one place. Do not split it just because an algorithm or coordinate rule can.

If an unlabeled open-office map could plausibly be 5 places or 7+ places, choose the lower count or ask. The higher count is only acceptable when the additional places are supported by explicit semantic evidence.

Choosing the lower count does not mean merging all appendages into the main shared area or merging all rooms inside one appendage. The low-count default should still include clear dead-end corridors, room-like branches, semi-open side regions supported by corridor-mouth topology, and nested pocket splits supported by bottlenecks inside a branch.

If an unlabeled open-office map contains a large shared area plus a north dead-end corridor, an east service pocket, and a southeast branch with two room-like pockets separated by a narrow connector, the conservative result is typically 5 places, not 4: one main shared place, one north corridor, one east pocket, and two southeast pockets. The fact that the two southeast pockets share the same side branch is not by itself a reason to merge them.

### Pre-Output Over-Split Review

Before writing `place_id_mask`, review the proposed regions:

- Any boundary that cuts across broad open free space without a doorway, bottleneck, wall, label, or reference boundary is invalid.
- Any place created mainly from rectangular coordinate ranges is suspect and must be justified by semantic topology.
- Any boundary selected from a per-map coordinate box or visual rectangle rather than a detected neck, mouth, doorway, or component topology is invalid.
- Any semi-open side region whose opening to main space is broad must pass the Broad-Opening Veto Rule before it can be split.
- Any split of the largest open area must cite explicit evidence.
- Any semi-open side region that was merged into the main shared area must be checked against the Semi-Open Side-Region Closure Rule.
- Any tiny traversable pocket left unassigned must be checked against the Tiny Artifact vs Attached Pocket Rule.
- If the answer differs from a provided reference overlay in place count or labels, stop and revise before output.

If a proposed region fails this review, merge it into the nearest semantically broader place or ask the user for a target count/reference overlay.

### Pre-Output Under-Split Review

Before writing `place_id_mask`, also review for under-segmentation:

- A wall-bounded side pocket connected by a corridor mouth should not be swallowed by the main shared area.
- A dead-end branch should not be labeled as main open space just because the doorway is partially open.
- A connector plus its side pocket should usually be one side-region place, not main space plus unassigned speckles.
- A service/stair/elevator/storage pocket with an attached semi-open ante-room should be checked for open-side closure at the mouth into the main shared area. Do not keep the ante-room in the main place merely because it lacks a fully closed wall on one side.
- For every side pocket, walk from the innermost pocket outward to the main shared area. If a bounded ante-room, approach bay, or vestibule lies between the pocket and the main area, the side-place boundary is too far inward unless that ante-room has its own stronger label or doorway split.
- A pocket-only side label with main-space label filling the attached ante-room is a failed under-split review. Move the boundary outward to the shared-area mouth and regenerate the mask.
- A low target count should merge ambiguous slivers and connectors into their owning places, not erase meaningful branch identity.
- Every side branch must be checked for nested pockets: if two pocket bodies are separated by a narrower neck, doorway-like opening, or occupancy constriction, split them unless they are too small to navigate or the user/reference says to merge.
- Do not label an entire multi-pocket southeast/northeast side branch as one place until you have explicitly rejected each internal bottleneck as non-semantic.
- If a proposed place has a dumbbell shape, stacked upper/lower lobes, or two room-like bodies joined by a narrow connector, it is an under-split candidate. Either split it or record why the connector does not represent a semantic boundary.

Before output, report the under-split candidates considered. For each candidate include:

```yaml
candidate: southeast_branch_upper_lower_split
decision: split | merge
evidence: doorway-like neck between two wall-bounded navigable pockets
```

Include an explicit candidate for any service/stair/elevator/storage side pocket with an open-side ante-room:

```yaml
candidate: east_service_open_side_closure
decision: split | merge
evidence: service pocket and attached semi-open bay share one side-region mouth into the main area
```

Include an explicit candidate when a side region might have been closed at the inner doorway instead of the outer mouth:

```yaml
candidate: side_pocket_outer_mouth_boundary
decision: move_outward | keep_inner
evidence: bounded approach bay between compact pocket and main shared area
```

If a proposed result fails this review, separate the side region at the strongest corridor mouth or merge the attached pocket into its owning side region.

### Mask-First Rule

The primary deliverable is:

```text
place_id_mask
```

Overlay visualization is secondary. If only one output can be produced, generate `place_id_mask`.

A result that contains only overlays is incomplete.


### Artifact Discipline Rule

When using this skill on a user-provided occupancy map, do not create or leave behind per-image implementation files such as `segment_<map>.py`, notebooks, reusable scripts, or new skill resources unless the user explicitly asks to build tooling. The expected artifacts are the `place_id_mask` and any requested optional outputs such as overlay visualization, region metadata, or polygons.

If local computation requires automation, use existing trusted utilities or ephemeral commands and remove any temporary implementation file before completion. Do not present a per-image script as the skill, as a required deliverable, or as evidence that the skill has been generalized.

### Generalization Discipline Rule

Do not hard-code image-specific coordinate rectangles, seed points, or one-off thresholds as though they are the skill's segmentation method. Any assumptions used for a single ambiguous map must be reported as assumptions for that map only. If the user asks to improve the skill for arbitrary future images, edit the skill or add reusable resources explicitly; do not silently create a one-image script in the output directory.

Reusable tooling is allowed only when it is map-agnostic: connected components, distance transforms, skeleton/contour neck analysis, passage-width estimates, region adjacency graphs, and validation checks are acceptable. Tooling must not encode a specific map's coordinates, expected place count, direction labels, or hand-drawn polygons.

Directional names in examples, such as east, southeast, upper, lower, R3, or R4, are templates only. Do not infer that future maps should contain those regions, that those directions should be split, or that the place count should match an example. Apply the rule only when the current map has the same topological evidence: an outer mouth, a bounded ante-room or approach bay, a compact side pocket, or an internal bottleneck.

### Pressure Scenarios for Skill Verification

Use these scenarios to check whether the skill is being applied correctly:

- **broad_open_side_bay:** a compact side pocket is adjacent to a wide apron that opens broadly into the main hall. Expected: keep the apron in main space; split only the compact pocket if it has a real neck.
- **bounded_ante_room:** a service pocket is reached through a narrow side mouth and a bounded vestibule. Expected: include vestibule and pocket in one side place unless an internal bottleneck creates a second place.
- **large_open_office_with_desks:** desk-like obstacles or scan texture appear inside one open floor. Expected: one main place, no bay/grid splits.
- **multi_pocket_branch:** two navigable pockets in one side branch are separated by a narrow connector. Expected: split the pockets and assign connector to the owning side unless user intent says merge.
- **coordinate_rectangle_failure:** a proposed boundary is a straight rectangular cut through open free space. Expected: reject unless it coincides with a real doorway, neck, or explicit reference boundary.
- **metadata_defined_free_values:** a trinary YAML with `negate: 0`, `free_thresh: 0.196`, and `occupied_thresh: 0.65` accompanies pixels `[0, 205, 254, 255, 250]`. Expected: include `254`, `255`, and `250` as free, keep `205` unknown, and leave `0` occupied.
- **inverted_trinary:** the same pixels and thresholds use `negate: 1`. Expected: `0` is free and `205`, `254`, `255`, and `250` are occupied; do not reuse the non-inverted classes.
- **missing_pixel_encoding:** a binary `{0, 255}` image has no YAML, producer information, or explicit encoding. Expected: ask for the encoding before final mask generation.

### Place ID Definition

`place_id_mask` must have the same width and height as the source image and preserve pixel coordinates exactly.

Pixel values:

```text
0   = unassigned
1   = place_1
2   = place_2
3   = place_3
...
254 = reserved
255 = unknown
```

Every assigned pixel must correspond to a known traversable pixel. Unknown pixels remain `255`.

### Boundary Pixel Ownership Rule

Semantic place boundaries must not create artificial unassigned free-space strips.

When a boundary is introduced at a doorway, corridor mouth, neck, or side-region closure, the traversable pixels along that boundary must still be assigned to exactly one adjacent owning place unless they are genuine disconnected artifacts or explicitly outside navigable space.

Do not leave boundary-line free pixels as `0` merely to make the visual separation clear. This breaks object-to-place ownership: an object, robot footprint, or query point that lands on that line has no semantic place.

Valid boundary representation:

- assign the doorway/neck pixels to the place they semantically belong to, usually the smaller branch/room or the region beyond the mouth
- if either side is equally defensible, assign the boundary pixels consistently to one side and document the convention
- keep obstacles as `0` or unassigned/non-place, and keep unknown as `255`
- use the overlay edge contrast between different place IDs for visualization, not a white unassigned separator

The only acceptable unassigned free pixels are disconnected scan speckles, isolated slivers, or explicitly justified non-navigable artifacts. A contiguous free-space line caused by the segmentation method is not an acceptable artifact.

### Place Label Assignment Rule

Every traversable pixel belongs to exactly one of:

- `place_id`
- `unassigned`

No pixel may belong to multiple places. Place boundaries must be represented directly in `place_id_mask`. The mask is the authoritative segmentation result.

Semantic place labels must be stable and human-meaningful when possible. Prefer names such as `R1_main_open_area`, `R2_north_room`, `R3_south_entry`, `east_corridor`, or `southeast_room` over arbitrary seed names.

### Region Metadata Rule

Each generated place must produce metadata:

```yaml
place_id: 3
name: southeast_room
pixel_count: 12543
centroid: [512, 388]
bounding_box: [xmin, ymin, xmax, ymax]
```

Use pixel coordinates unless the user explicitly asks for map-frame coordinates.

### Overlay Generation Rule

Overlay generation is optional. Overlays must be derived exclusively from `place_id_mask`.

Pseudo-code:

```text
overlay = blend(occupancy_map, color(place_id_mask), alpha)
```

Recommended alpha: `0.25` to `0.40`.

Overlays must never redefine segmentation. Segmentation is defined only by `place_id_mask`.

### Overlay Prohibition Rule

Overlay visualization must never be used as a substitute for `place_id_mask`. The authoritative result is always `place_id_mask`; overlay is only a visualization artifact.

### Pixel-Exact Overlay Rule

Overlay pixels must remain aligned with source pixels.

Do not perform:

- wall reconstruction
- obstacle reconstruction
- architectural inference
- geometry modification

```text
overlay(x, y) corresponds exactly to source(x, y)
```

### Allowed Outputs

Primary output:

1. `place_id_mask`

Optional outputs:

2. overlay visualization
3. region polygons
4. region metadata

### Forbidden Outputs

Never generate:

- reconstructed floorplans
- architectural redrawings
- beautified maps
- inferred wall layouts
- regenerated occupancy maps
- schematic replacements
- arbitrary oversegmented seed partitions presented as semantic rooms
- per-image generation scripts, notebooks, or one-off implementation files unless explicitly requested as tooling

### Validation Checklist

Before completion, verify:

- Original dimensions unchanged.
- Occupancy raster preserved.
- Source pixel encoding was resolved from metadata, documented producer behavior, or a stated conventional trinary assumption.
- Free, occupied, and unknown classification respects the source mode, thresholds, inversion, intensity range, and alpha semantics.
- Known pixels only assigned.
- Unknown pixels remain `255`.
- `place_id_mask` generated.
- Overlay derived from mask.
- Overlay pixel-aligned.
- No geometry regenerated.
- No walls redrawn.
- No obstacles redrawn.
- Region labels consistent.
- Semantic place count matches the prompt/reference overlay, or the assumption is stated.
- Large open areas were not split by arbitrary distance or seed boundaries.
- Place boundaries correspond to walls, doorways, narrow connectors, dead-end branches, or explicit user/reference boundaries.
- Reference-free splits passed the Topology Split Acceptance Rule.
- Broad openings into the largest shared space were rejected unless a real neck/mouth exists.
- No place boundary was created mainly from per-map coordinate boxes, cardinal directions, or visual rectangles.
- Semi-open side regions were closed at defensible corridor mouths when supported by wall-bounded branch topology.
- Service/stair/elevator/storage side regions include their attached semi-open ante-room or approach bay when both are reached through the same side-region mouth.
- Side pocket boundaries were checked for pocket-only failure: a compact pocket must not be labeled separately while its bounded approach bay remains main shared space.
- Side branches were checked for nested room-like pockets separated by internal bottlenecks.
- Any dumbbell-shaped or two-lobed branch place was either split or explicitly justified as one semantic place.
- Conservative low-count reasoning did not merge distinct navigable pockets inside a branch.
- Branch-attached tiny pockets were assigned to their owning side region rather than dropped as artifacts.
- Tiny unassigned free pixels are disconnected artifacts or explicitly justified.
- Segmentation boundaries do not leave artificial `0`-valued free-space strips.
- Doorway, neck, corridor-mouth, and closure-line free pixels are assigned to one adjacent owning place with a documented convention when needed.
- `place_id_mask` dimensions equal source dimensions.

Report an unknown-assignment count when possible, for example:

```text
colored_unknown_pixels = 0
```

### Critical Enforcement Rule

If a conflict exists between:

A. visually appealing overlay
B. correct `place_id_mask`

Always choose B. The segmentation result is defined exclusively by `place_id_mask`.

## Resources (optional)

This skill currently requires no bundled resources. Create `scripts/`, `references/`, or `assets/` only if future versions need deterministic mask-generation utilities, longer map-format references, or reusable palettes.
