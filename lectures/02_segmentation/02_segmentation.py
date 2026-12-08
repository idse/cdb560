import marimo

__generated_with = "0.25.2"
app = marimo.App(width="full")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Segmentation: finding the nuclei

    In lecture 1 we measured the average pERK signal of a whole image. But we want to know what happens in **each cell**. To measure single cells we
    first have to find them in the image. That is called **segmentation**: deciding,
    for every pixel, which object it belongs to (or that it is background).

    We start with the **nuclear stain** (DAPI) of the pERK time series from lecture 1.
    Nuclei are bright and well separated from the background, so they are the easiest
    objects to find.
    """)
    return


@app.cell
def _():
    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np
    import tifffile
    from pathlib import Path

    # cellpose: a trained program that finds cells and nuclei in images (see section 2)
    from cellpose import models

    # scikit-image: label2rgb gives every labeled object its own color,
    # find_boundaries finds the outline pixels of labeled objects,
    # remove_small_objects and clear_border clean up a label image (see section 6),
    # regionprops measures the objects in a label image (see section 7),
    # label finds the separate objects in a mask, and disk and dilation grow
    # objects outward (see section 9)
    from skimage.color import label2rgb
    from skimage.measure import label, regionprops
    from skimage.morphology import dilation, disk, remove_small_objects
    from skimage.segmentation import clear_border, find_boundaries

    return (
        Path,
        clear_border,
        dilation,
        disk,
        find_boundaries,
        label,
        label2rgb,
        mo,
        models,
        np,
        plt,
        regionprops,
        remove_small_objects,
        tifffile,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Load a nuclear image

    We use the same images as in lecture 1 (downloaded by `setup.sh`). Channel 0
    (`w0000`) is the nuclear stain. We take the sample at 0 minutes: well A2,
    position 6.

    This time we build the file path with `Path`: writing `folder / "name.tif"` joins a
    folder and a file name for us.
    """)
    return


@app.cell
def _(Path, tifffile):
    # setup.sh downloads the lecture images here, outside the course repo.
    data_folder = Path.home() / "cdb560-data" / "pERK"

    # the first part of the file name of each sample (well and position), as in lecture 1;
    # used in section 8 to choose a sample
    file_prefix = {
        "MEKi": "A1_200819_ppERK_timeseries_E6T_MIP_p0000",
        "0 min": "A2_200819_ppERK_timeseries_E6T_MIP_p0006",
        "5 min": "A3_200819_ppERK_timeseries_E6T_MIP_p0009",
        "10 min": "A4_200819_ppERK_timeseries_E6T_MIP_p0012",
        "30 min": "A5_200819_ppERK_timeseries_E6T_MIP_p0016",
        "60 min": "A6_200819_ppERK_timeseries_E6T_MIP_p0020",
        "120 min": "A7_200819_ppERK_timeseries_E6T_MIP_p0024",
        "240 min": "A8_200819_ppERK_timeseries_E6T_MIP_p0028",
    }

    nuclear_file = data_folder / "A2_200819_ppERK_timeseries_E6T_MIP_p0006_w0000.tif"
    nuclear_image = tifffile.imread(nuclear_file)
    return data_folder, file_prefix, nuclear_image


@app.cell
def _(nuclear_image, plt):
    fig_nuclei, ax_nuclei = plt.subplots(figsize=(6, 6))
    shown_nuclei = ax_nuclei.imshow(nuclear_image, cmap="gray")
    ax_nuclei.set_title("Nuclear stain (DAPI), 0 min")
    ax_nuclei.set_xlabel("x (pixels)")
    ax_nuclei.set_ylabel("y (pixels)")
    fig_nuclei.colorbar(shown_nuclei, ax=ax_nuclei, label="intensity (a.u.)", shrink=0.8)
    fig_nuclei
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Cellpose: a segmentation tool that has learned what cells look like

    **What it is.** Cellpose is a free, open-source program for segmentation. At its heart is a **neural network**
    that has learned what cells and nuclei look like from examples: microscopy images in
    which people had outlined every cell or nucleus by hand.

    The current version, **Cellpose-SAM**, was trained in two stages:

    1. *General vision first.* It starts from the image-analysis part of SAM ("Segment
       Anything Model"), a network that was trained on huge numbers of ordinary photographs.
       That training taught it general visual skills such as recognizing edges, textures,
       shapes and separate objects, but it knows nothing about cells in particular.
    2. *Then cells.* The Cellpose authors trained this network further on the hand-outlined
       microscopy images, so that it learned to find cells and nuclei in the way described
       below.

    The hand-outlined cell images teach the network *what to segment*. Starting from SAM
    gives it a head start in *seeing*, which helps it work on many different kinds of images.

    **How it works.** For every pixel, the network predicts two things: whether the pixel
    belongs to a cell, and in which direction the center of that cell lies. Pixels whose
    directions lead to the same center are given to the same cell. The result is a **label
    image**: an image of the same size in which the background is 0 and every cell has its
    own number (1, 2, 3, ...). We will look at one in the next section.

    **Why we use it.** The simplest segmentation is a *threshold*: call every pixel brighter
    than some value a nucleus. In our image that runs into trouble:

    - nuclei that touch end up merged into one object;
    - nuclei differ in brightness, so a threshold that finds the bright ones misses the dim ones;
    - the right threshold has to be tuned by hand for every new image or experiment.

    Cellpose has already learned how nuclei look, so it usually works on new images without
    tuning, and it separates touching nuclei. It can also be trained further on your own
    images if the standard model does not work for your data.

    **What to keep in mind.** Cellpose is not magic. It can merge two nuclei, split one in
    two, or miss a faint one, so we always check the result by eye. It is slower than a
    threshold, especially on a computer without a graphics card (GPU). And the first time you
    use it, the trained network (about 1.2 GB) is downloaded, which takes a while.

    **Learn more.**

    - Cellpose website: [www.cellpose.org](https://www.cellpose.org), with the
      [documentation](https://cellpose.readthedocs.io/en/latest/)
    - The original paper: Stringer, Wang, Michaelos and Pachitariu (2021),
      [Cellpose: a generalist algorithm for cellular segmentation](https://doi.org/10.1038/s41592-020-01018-x),
      *Nature Methods* 18, 100-106
    - The Cellpose-SAM paper (a preprint, so not yet peer reviewed): Pachitariu, Rariden and
      Stringer (2025),
      [Cellpose-SAM: superhuman generalization for cellular segmentation](https://www.biorxiv.org/content/10.1101/2025.04.28.651001v1),
      *bioRxiv*
    """)
    return


@app.cell
def _(models):
    # models.CellposeModel(...) loads the trained network into memory;
    # gpu=True uses the graphics card when there is one, otherwise the normal processor
    cellpose_model = models.CellposeModel(gpu=True)
    print("Cellpose is ready, running on:", cellpose_model.device)
    return (cellpose_model,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Run Cellpose on the nuclear image

    Segmenting the image takes one line: `cellpose_model.eval(image)`. It gives back three
    things. The first one, the **masks**, is the label image: this is the result we want. The
    other two are intermediate results of the network that we do not need here. `[0]` picks
    the first of the three: we count from 0, like the position of an item in a list.
    """)
    return


@app.cell
def _(cellpose_model, nuclear_image):
    import warnings

    # hide a harmless technical warning from PyTorch, so that the output stays readable:
    # the lines indented under `with` run with this setting, and afterwards warnings are
    # shown as normal again
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Sparse invariant checks")
        nuclear_masks = cellpose_model.eval(nuclear_image)[0]

    print("label image shape:", nuclear_masks.shape)
    print("data type:", nuclear_masks.dtype)
    print("number of nuclei found:", nuclear_masks.max())
    return (nuclear_masks,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Look at the label image

    The label image has the same shape as the nuclear image. Every pixel holds the number of
    the nucleus it belongs to, and 0 for the background. So the largest number is also the
    number of nuclei. To see it, we give each number its own color (`label2rgb`) and put it
    next to the original image.

    In the original image we stretch the gray levels a bit (the top 0.2% brightest pixels are
    shown as white) so that the dim nuclei are visible too. This only changes how the image is
    drawn, not the data.
    """)
    return


@app.cell
def _(label2rgb, np, nuclear_image, nuclear_masks, plt):
    # plt.subplots(1, 2) gives the figure and two axes; the brackets unpack the two axes
    # into two names
    fig_masks, (ax_original, ax_labels) = plt.subplots(
        1, 2, figsize=(14, 6), sharex=True, sharey=True
    )
    ax_original.imshow(nuclear_image, cmap="gray", vmax=np.percentile(nuclear_image, 99.8))
    ax_original.set_title("Nuclear stain (DAPI), 0 min")

    ax_labels.imshow(label2rgb(nuclear_masks, bg_label=0))
    ax_labels.set_title(f"Cellpose label image: {nuclear_masks.max()} nuclei")

    for ax_whole in (ax_original, ax_labels):
        ax_whole.set_xlabel("x (pixels)")
        ax_whole.set_ylabel("y (pixels)")
    fig_masks.tight_layout()
    fig_masks
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. Check the result by eye

    A segmentation is only useful if it is right, so we always look at it closely. We cut
    out a small part of the image (a *crop*, with the slicing from lecture 1) and draw the
    outline of every nucleus on top of it, in red. We look at the original image on the left
    and at the same crop with outlines on the right.

    To draw red outlines we need a color image. `np.dstack` stacks three copies of the gray
    crop as the red, green and blue layers (equal layers look gray), and then we paint the
    outline pixels red: `find_boundaries(crop_masks, mode="inner")` is `True` for the pixels
    along the edge of every nucleus. The gray crop is stretched to the 99.8th percentile, so some pixels
    become brighter than 1; `np.clip(x, 0, 1)` sets everything below 0 to 0 and everything
    above 1 to 1, because a color image needs values between 0 and 1.

    Look for nuclei that are merged, split in two, or missed.

    To keep a figure, right-click it and choose *Save image as...*.
    """)
    return


@app.cell
def _(find_boundaries, np, nuclear_image, nuclear_masks, plt):
    # the part of the image to look at: rows 500 to 756, columns 300 to 556
    first_row, last_row = 500, 756
    first_column, last_column = 300, 556

    crop_image = nuclear_image[first_row:last_row, first_column:last_column]
    crop_masks = nuclear_masks[first_row:last_row, first_column:last_column]

    # a gray version of the crop, as red-green-blue image, with the outline pixels painted red
    crop_gray = np.clip(crop_image / np.percentile(nuclear_image, 99.8), 0, 1)
    crop_outlined = np.dstack([crop_gray, crop_gray, crop_gray])
    crop_edges = find_boundaries(crop_masks, mode="inner")
    crop_outlined[crop_edges] = [1, 0, 0]

    # extent labels the axes with the pixel coordinates of the full image
    crop_extent = (first_column, last_column, last_row, first_row)

    fig_crop, (ax_crop, ax_crop_outlined) = plt.subplots(1, 2, figsize=(14, 6))
    ax_crop.imshow(crop_gray, cmap="gray", extent=crop_extent)
    ax_crop.set_title("Crop of the nuclear image")
    ax_crop_outlined.imshow(crop_outlined, extent=crop_extent)
    ax_crop_outlined.set_title("The same crop with the Cellpose outlines in red")
    for ax_zoomed in (ax_crop, ax_crop_outlined):
        ax_zoomed.set_xlabel("x (pixels)")
        ax_zoomed.set_ylabel("y (pixels)")
    fig_crop.tight_layout()
    fig_crop
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. Clean up the segmentation

    Not every object that Cellpose found is a nucleus we want to measure. Some objects are
    small bits (fragments, debris), and some are cut off by the edge of the image, so their
    size and brightness are not those of a whole nucleus. Removing such objects from the
    label image is a standard cleanup step.

    We do not have to write this ourselves: **scikit-image contains many built-in functions
    for working with segmentations**. For example:

    - `skimage.morphology`: functions that work on shapes, such as `remove_small_objects`,
      `remove_small_holes` and `opening`
    - `skimage.segmentation`: `clear_border` (removes objects at the edge of the image),
      `expand_labels`, `relabel_sequential` and `find_boundaries`
    - `skimage.measure`: `regionprops`, which measures properties such as the area and the
      brightness of every object

    We use two of them. `remove_small_objects(labels, max_size=299)` removes every object of
    299 pixels or fewer, so objects smaller than 300 pixels. The 300 is a choice: look at the
    result and adjust it if needed. `clear_border(labels)` removes every object that touches
    the edge of the image. Both work directly on the label image, and every nucleus that is
    left keeps its number.
    """)
    return


@app.cell
def _(clear_border, np, nuclear_masks, remove_small_objects):
    # remove objects of 299 pixels or fewer
    masks_no_small = remove_small_objects(nuclear_masks, max_size=299)

    # remove objects that touch the edge of the image
    masks_clean = clear_border(masks_no_small)

    # Removing objects leaves gaps in the numbering, so the largest label is no longer the
    # number of nuclei. Instead we list the different label numbers (`np.unique` lists
    # every number in an array once) and count them, minus 1 for the background (0).
    labels_found = np.unique(nuclear_masks)
    labels_no_small = np.unique(masks_no_small)
    labels_clean = np.unique(masks_clean)

    print("nuclei found by Cellpose:      ", len(labels_found) - 1)
    print("after removing small objects:  ", len(labels_no_small) - 1)
    print("after removing border objects: ", len(labels_clean) - 1)
    return (masks_clean,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    To see what the cleanup removed, we make a color image with three layers (red, green
    and blue, like in lecture 1). `np.stack` puts the layers on top of each other. Each layer is
    a **mask**: `nuclear_masks > 0` compares every pixel with 0 and gives `True` where there
    is a nucleus and `False` everywhere else (numpy does this for all pixels at once).
    `.astype(float)` turns `True` and `False` into the numbers 1.0 and 0.0, which the image
    display needs as colors. The red layer shows everything Cellpose found, the green layer only what we kept, and the blue
    layer is empty. Nuclei that we kept are red and green together, which is **yellow**.
    Nuclei that were removed only appear in the red layer, so they are **red**.
    """)
    return


@app.cell
def _(masks_clean, np, nuclear_masks, plt):
    # one mask for each color layer
    found_mask = nuclear_masks > 0  # red: everything Cellpose found
    kept_mask = masks_clean > 0  # green: what we kept
    empty_mask = np.zeros(nuclear_masks.shape, dtype=bool)  # blue: nothing

    # put the three layers on top of each other, and turn True and False into 1.0 and 0.0
    cleanup_layers = np.stack([found_mask, kept_mask, empty_mask], axis=2)
    cleanup_overlay = cleanup_layers.astype(float)

    fig_cleanup, ax_cleanup = plt.subplots(figsize=(6, 6))
    ax_cleanup.imshow(cleanup_overlay)
    ax_cleanup.set_title("Cleanup: yellow = kept, red = removed")
    ax_cleanup.set_xlabel("x (pixels)")
    ax_cleanup.set_ylabel("y (pixels)")
    fig_cleanup.tight_layout()
    fig_cleanup
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7. Measure the nuclei

    Now that every nucleus has its own label, we can measure each nucleus separately.
    `regionprops` (from `skimage.measure`) measures many properties of every labeled
    object, for example:

    - `area`: the number of pixels of the object
    - `centroid`: the center of the object, as (row, column)
    - `perimeter`: the length of the outline
    - `eccentricity`: how elongated the object is, 0 for a circle and closer to 1 for a
      more stretched shape
    - `solidity`: how compact the shape is, 1 for a smooth blob and lower for a ragged shape
    - `intensity_mean` and `intensity_max`: the mean and maximum brightness inside the
      object, measured on an intensity image that we give to `regionprops`

    `regionprops(masks_clean)` gives a list with one item for every nucleus. Each item
    has the properties above as attributes: `region.area`, `region.centroid`, and so on.
    """)
    return


@app.cell
def _(masks_clean, regionprops):
    nucleus_regions = regionprops(masks_clean)

    print("number of nuclei measured:", len(nucleus_regions))
    print("area of the first nucleus:", nucleus_regions[0].area, "pixels")
    return (nucleus_regions,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### How big are the nuclei?

    For a histogram we need the areas of all nuclei in one list.
    `[region.area for region in nucleus_regions]` is a short way to write a loop that builds
    a list: for every `region` in `nucleus_regions`, take its `area` and add it to the list.

    `ax.hist(values, bins=30)` counts how many values fall in each of 30 ranges (bins) and
    draws a bar for each range.
    """)
    return


@app.cell
def _(nucleus_regions, plt):
    nuclear_areas = [region.area for region in nucleus_regions]

    fig_areas, ax_areas = plt.subplots(figsize=(8, 6))
    ax_areas.hist(nuclear_areas, bins=30, color="gray")
    ax_areas.set_xlabel("nuclear area (pixels)")
    ax_areas.set_ylabel("number of nuclei")
    ax_areas.set_title("Areas of the nuclei")
    fig_areas.tight_layout()
    fig_areas
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 7.1:** `regionprops` measures many more properties than the area. Look at the
    [documentation of regionprops](https://scikit-image.org/docs/stable/api/skimage.measure.html#skimage.measure.regionprops)
    and choose a different property of the nuclei, for example `eccentricity`, `solidity`
    or `perimeter`. Make a histogram of it, like the one above. What does the histogram tell
    you about the nuclei?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Where are the nuclei?

    Every region also knows its position. `region.centroid` is the center of the nucleus as
    (row, column), which is (y, x). We collect all y values and all x values in two lists, and
    draw a dot at each position on top of the image with `ax.scatter(x, y)`. Note that
    `scatter` wants x first and then y, while the centroid gives the row (y) first.
    `s=5` sets the size of the dots.
    """)
    return


@app.cell
def _(np, nuclear_image, nucleus_regions, plt):
    nucleus_y = [region.centroid[0] for region in nucleus_regions]
    nucleus_x = [region.centroid[1] for region in nucleus_regions]

    fig_positions, ax_positions = plt.subplots(figsize=(6, 6))
    ax_positions.imshow(nuclear_image, cmap="gray", vmax=np.percentile(nuclear_image, 99.8))
    ax_positions.scatter(nucleus_x, nucleus_y, s=5, color="red")
    ax_positions.set_title("Position of every nucleus")
    ax_positions.set_xlabel("x (pixels)")
    ax_positions.set_ylabel("y (pixels)")
    fig_positions.tight_layout()
    fig_positions
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### How much pERK is in each nucleus?

    `regionprops` can also measure a *different* image under the nuclear masks. We load the
    pERK image of the same sample (channel 1, `w0001`) and give it to `regionprops` with
    `intensity_image=perk_image`. The nuclear labels fit on the pERK image because both
    channels were taken at the same position. Then `region.intensity_mean` is the mean pERK
    brightness inside each nucleus.
    """)
    return


@app.cell
def _(data_folder, masks_clean, regionprops, tifffile):
    perk_file = data_folder / "A2_200819_ppERK_timeseries_E6T_MIP_p0006_w0001.tif"
    perk_image = tifffile.imread(perk_file)

    perk_regions = regionprops(masks_clean, intensity_image=perk_image)
    nuclear_perk = [region.intensity_mean for region in perk_regions]
    return (nuclear_perk,)


@app.cell
def _(nuclear_perk, plt):
    fig_perk_hist, ax_perk_hist = plt.subplots(figsize=(8, 6))
    ax_perk_hist.hist(nuclear_perk, bins=30, color="gray")
    ax_perk_hist.set_xlabel("mean pERK intensity in the nucleus (camera counts)")
    ax_perk_hist.set_ylabel("number of nuclei")
    ax_perk_hist.set_title("Nuclear pERK, 0 min")
    fig_perk_hist.tight_layout()
    fig_perk_hist
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Question:** have we captured all relevant information here? If not, why not?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 8. Cell outlines from the pERK image

    So far we only found the nuclei. To measure pERK in the cytoplasm of each cell, we need
    the outline of every whole cell. pERK is found throughout the cell, so the pERK image may
    show where the cells are. Can Cellpose find the cell outlines in it?

    We cannot give Cellpose our nuclei as starting points (*seeds*): `eval` has no option for
    that. But Cellpose can look at **several channels at once**. So we try two inputs: the
    pERK image alone, and the pERK image together with the nuclear image. `np.stack` puts the
    two images on top of each other as two channels, and `channel_axis=-1` tells Cellpose
    that the channels are in the last dimension.

    To compare the samples, this section has its own variable `outline_condition` in the next
    cell. Change the text between the quotes and run the cell again: the cells below then
    repeat the steps from the previous sections for that sample. This takes a few seconds.
    """)
    return


@app.cell
def _():
    # CHOOSE THE SAMPLE FOR THIS SECTION: "MEKi", "0 min", "5 min", "10 min", "30 min", "60 min", "120 min" or "240 min"
    outline_condition = "0 min"
    return (outline_condition,)


@app.cell
def _(data_folder, file_prefix, outline_condition, tifffile):
    outline_prefix = file_prefix[outline_condition]

    outline_nuclear_image = tifffile.imread(data_folder / f"{outline_prefix}_w0000.tif")
    outline_perk_image = tifffile.imread(data_folder / f"{outline_prefix}_w0001.tif")
    return outline_nuclear_image, outline_perk_image


@app.cell
def _(
    cellpose_model,
    clear_border,
    np,
    outline_nuclear_image,
    remove_small_objects,
):
    # the nuclei of this sample: the same steps as in sections 3 and 6
    nuclei_found = cellpose_model.eval(outline_nuclear_image)[0]
    nuclei_no_small = remove_small_objects(nuclei_found, max_size=299)
    outline_nuclei = clear_border(nuclei_no_small)

    outline_labels = np.unique(outline_nuclei)
    print("nuclei after cleanup:", len(outline_labels) - 1)
    return (outline_nuclei,)


@app.cell
def _(cellpose_model, np, outline_nuclear_image, outline_perk_image):
    # Cellpose on the pERK image alone
    cell_masks_perk = cellpose_model.eval(outline_perk_image)[0]

    # Cellpose on the pERK and the nuclear image together, as two channels
    perk_and_nuclei = np.stack([outline_perk_image, outline_nuclear_image], axis=-1)
    cell_masks_both = cellpose_model.eval(perk_and_nuclei, channel_axis=-1)[0]

    print("cells found, pERK only:     ", cell_masks_perk.max())
    print("cells found, pERK + nuclei: ", cell_masks_both.max())
    return cell_masks_both, cell_masks_perk


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Is there a cell around every nucleus? We get the position of every nucleus with
    `regionprops`, like in section 7. `cell_masks[rows, columns]` looks up the label of the
    cell mask at many positions at once. A label of 0 means that there is no cell at that
    position.

    Positions in an array must be whole numbers, so we round the centroids with `np.round` and
    convert them with `.astype(int)`. `cell_at_nucleus == 0` is `True` for every nucleus
    without a cell, and `np.sum` of `True` and `False` values counts the `True` ones.
    """)
    return


@app.cell
def _(cell_masks_both, cell_masks_perk, np, outline_nuclei, regionprops):
    outline_regions = regionprops(outline_nuclei)

    # the centroid of every nucleus: the row (y) and the column (x)
    outline_y = [region.centroid[0] for region in outline_regions]
    outline_x = [region.centroid[1] for region in outline_regions]

    # positions in an array must be whole numbers
    nucleus_rows = np.round(outline_y).astype(int)
    nucleus_columns = np.round(outline_x).astype(int)

    # the cell label at the position of each nucleus (0 = no cell there)
    cell_at_nucleus_perk = cell_masks_perk[nucleus_rows, nucleus_columns]
    cell_at_nucleus_both = cell_masks_both[nucleus_rows, nucleus_columns]

    print("nuclei measured:                      ", len(nucleus_rows))
    print("nuclei without a cell, pERK only:     ", np.sum(cell_at_nucleus_perk == 0))
    print("nuclei without a cell, pERK + nuclei: ", np.sum(cell_at_nucleus_both == 0))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Now look at the outlines. We show the whole image three times: the pERK image, and the
    outlines of the cells that Cellpose found from the pERK image alone and from the pERK
    image together with the nuclei, in red. The outlines of the nuclei are drawn in cyan.
    The pERK image is dim, so its gray levels are stretched to the 2nd and 99.5th percentile
    (display only).
    """)
    return


@app.cell
def _(
    cell_masks_both,
    cell_masks_perk,
    find_boundaries,
    np,
    outline_condition,
    outline_nuclei,
    outline_perk_image,
    plt,
):
    view_low, view_high = np.percentile(outline_perk_image, (2, 99.5))
    perk_gray = np.clip((outline_perk_image - view_low) / (view_high - view_low), 0, 1)

    # the pERK image as a red-green-blue image, with the cell outline pixels painted red
    # and the nuclear outline pixels painted cyan (mode="thick" makes the lines wider)
    cell_edges_perk = find_boundaries(cell_masks_perk, mode="thick")
    cell_edges_both = find_boundaries(cell_masks_both, mode="thick")
    nuclear_edges = find_boundaries(outline_nuclei, mode="thick")

    outlines_perk = np.dstack([perk_gray, perk_gray, perk_gray])
    outlines_perk[cell_edges_perk] = [1, 0, 0]
    outlines_perk[nuclear_edges] = [0, 1, 1]

    outlines_both = np.dstack([perk_gray, perk_gray, perk_gray])
    outlines_both[cell_edges_both] = [1, 0, 0]
    outlines_both[nuclear_edges] = [0, 1, 1]

    fig_cells, axes_cells = plt.subplots(1, 3, figsize=(18, 6))
    axes_cells[0].imshow(perk_gray, cmap="gray")
    axes_cells[0].set_title(f"pERK image, {outline_condition}")
    axes_cells[1].imshow(outlines_perk)
    axes_cells[1].set_title("Cell outlines (red) from pERK only, nuclei (cyan)")
    axes_cells[2].imshow(outlines_both)
    axes_cells[2].set_title("Cell outlines (red) from pERK + nuclei, nuclei (cyan)")
    for ax_cell in axes_cells:
        ax_cell.set_xlabel("x (pixels)")
        ax_cell.set_ylabel("y (pixels)")
    fig_cells.tight_layout()
    fig_cells
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Question:** which of the two inputs gives the better cell outlines? Where do the
    outlines still go wrong? Is this cell segmentation usable for all the timepoints?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 9. Cytoplasmic rings

    In section 8, Cellpose found the cell outlines well when the pERK signal is strong, but
    from the pERK image alone it missed many cells in dim samples such as 0 min and 240 min.
    So we cannot rely on the cell segmentation for all the images.

    An approximation that only needs the nuclei, which Cellpose finds reliably, is to draw a
    **ring** around every nucleus. If the ring is thin, it lies in the cytoplasm of the same
    cell, so the pERK signal in the ring approximates the cytoplasmic pERK of that cell.

    **First attempt.** We grow the nuclear mask outward and then keep only the new pixels:
    - `nuclear_mask = masks_clean > 0` is a mask (see section 6): `True` inside the nuclei and
      `False` outside.
    - `disk(3)` is a small disk with a radius of 3 pixels. It sets how far the mask grows,
      so it sets the width of the ring.
    - `dilation(mask, disk)` makes every object in the mask bigger by that disk.
    - `^` ("exclusive or") keeps the pixels that are in one of the two masks but not in
      both: here the pixels of the grown mask that are not in the original mask. That is the ring.
    - `label(mask)` finds the separate objects in a mask and numbers them.
    """)
    return


@app.cell
def _(dilation, disk, label, masks_clean, np):
    ring_footprint = disk(3)
    nuclear_mask = masks_clean > 0

    # grow the mask, then keep only the pixels that are not in the original mask
    first_ring_mask = dilation(nuclear_mask, ring_footprint) ^ nuclear_mask

    # the number of nuclei, and the number of separate objects in the ring mask
    nucleus_labels = np.unique(masks_clean)
    first_ring_objects = label(first_ring_mask)

    print("number of nuclei:               ", len(nucleus_labels) - 1)
    print("number of objects in ring mask: ", first_ring_objects.max())
    return first_ring_objects, nucleus_labels, ring_footprint


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Question:** the two numbers are different. Why? What does this mean if we want to
    measure the ring of each cell separately?

    **Solution.** The rings of nuclei that lie close together touch and merge into one object,
    and a mask does not know which ring belongs to which nucleus. So we do the dilation on
    the **label image** instead of the mask. Now every nucleus grows with its own number
    (where two growing nuclei meet, the larger number wins). Afterwards we set the nuclei
    themselves to 0, with `np.where(masks_clean > 0, 0, grown_labels)`: where the pixel is
    inside a nucleus take 0, everywhere else take the grown label. What is left are the rings,
    and every ring has the number of its nucleus.
    """)
    return


@app.cell
def _(dilation, masks_clean, np, nucleus_labels, ring_footprint):
    # grow every nucleus with its own number
    grown_labels = dilation(masks_clean, ring_footprint)

    # set the nuclei themselves to 0: what is left are the rings
    cytoplasm_rings = np.where(masks_clean > 0, 0, grown_labels)

    ring_labels = np.unique(cytoplasm_rings)

    print("number of nuclei: ", len(nucleus_labels) - 1)
    print("number of rings:  ", len(ring_labels) - 1)
    return (cytoplasm_rings,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Now we compare the two results. In both images every object has its own color. In the
    first attempt neighboring rings have merged into big objects. In the solution there is
    one ring for every nucleus.
    """)
    return


@app.cell
def _(cytoplasm_rings, first_ring_objects, label2rgb, plt):
    # give every object its own color
    first_ring_colors = label2rgb(first_ring_objects, bg_label=0)
    ring_colors = label2rgb(cytoplasm_rings, bg_label=0)

    fig_rings, axes_rings = plt.subplots(1, 2, figsize=(14, 6))
    axes_rings[0].imshow(first_ring_colors)
    axes_rings[0].set_title("First attempt: the objects in the ring mask")
    axes_rings[1].imshow(ring_colors)
    axes_rings[1].set_title("Solution: one ring for every nucleus")
    for ax_ring in axes_rings:
        ax_ring.set_xlabel("x (pixels)")
        ax_ring.set_ylabel("y (pixels)")
    fig_rings.tight_layout()
    fig_rings
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 10. Measure all samples

    So far we looked at one sample at a time. To follow pERK over time we need the same steps
    for all 8 samples: find the nuclei with Cellpose, clean them up, make the rings, and
    measure the mean pERK in every nucleus and in its ring. We repeat the steps for every
    sample with a `for` loop, like in lecture 1. This takes a while, because Cellpose runs
    8 times (roughly 20 seconds with a graphics card, longer without).

    The results go into a dictionary `results` with one entry for every sample, named like in
    `file_prefix`, for example `results["10 min"]`. Each entry is itself a dictionary with
    four items: the label image of the nuclei (`"nuclei"`), the label image of the rings
    (`"rings"`), and the mean pERK of every nucleus (`"nuclear_perk"`) and of every ring
    (`"ring_perk"`). A ring has the number of its nucleus, so the n-th number of
    `"nuclear_perk"` and the n-th number of `"ring_perk"` belong to the same cell.

    `file_prefix.items()` gives the name and the file prefix of every sample, one pair in
    every round of the loop.

    **Saving the label images.** Segmenting takes a while, and we do not want to do it again
    every time we need the result, for example in the next lecture. So we save the label
    images of every sample to files. `tifffile.imwrite(file, array)` writes an array to a TIF
    file: it is the opposite of `tifffile.imread`. A label image holds whole numbers
    (`uint16`, see lecture 1), and the file keeps them as they are. The files can also be
    opened in Fiji or ImageJ. They go in a new folder next to the images:
    `segmentation_folder.mkdir(exist_ok=True)` creates the folder, and `exist_ok=True` means
    that nothing happens if the folder exists already. The file names are the file prefix
    followed by `_nuclei.tif` or `_rings.tif`.
    """)
    return


@app.cell
def _(
    Path,
    cellpose_model,
    clear_border,
    data_folder,
    dilation,
    file_prefix,
    np,
    regionprops,
    remove_small_objects,
    ring_footprint,
    tifffile,
):
    results = {}

    # the folder for the label images, next to the folder with the images
    segmentation_folder = Path.home() / "cdb560-data" / "pERK_segmentation"
    segmentation_folder.mkdir(exist_ok=True)

    for sample_name, sample_prefix in file_prefix.items():
        sample_nuclear_image = tifffile.imread(data_folder / f"{sample_prefix}_w0000.tif")
        sample_perk_image = tifffile.imread(data_folder / f"{sample_prefix}_w0001.tif")

        # the nuclei: Cellpose, then remove small objects and objects at the border
        # (sections 3 and 6)
        sample_nuclei = cellpose_model.eval(sample_nuclear_image)[0]
        sample_nuclei = remove_small_objects(sample_nuclei, max_size=299)
        sample_nuclei = clear_border(sample_nuclei)

        # the rings around the nuclei (section 9)
        sample_grown = dilation(sample_nuclei, ring_footprint)
        sample_rings = np.where(sample_nuclei > 0, 0, sample_grown)

        # save the two label images, so that we do not have to segment again
        nuclei_path = segmentation_folder / f"{sample_prefix}_nuclei.tif"
        rings_path = segmentation_folder / f"{sample_prefix}_rings.tif"
        tifffile.imwrite(nuclei_path, sample_nuclei)
        tifffile.imwrite(rings_path, sample_rings)

        # the mean pERK in every nucleus and in every ring (section 7)
        sample_nucleus_regions = regionprops(sample_nuclei, intensity_image=sample_perk_image)
        sample_ring_regions = regionprops(sample_rings, intensity_image=sample_perk_image)

        sample_nuclear_perk = np.array([region.intensity_mean for region in sample_nucleus_regions])
        sample_ring_perk = np.array([region.intensity_mean for region in sample_ring_regions])

        results[sample_name] = {
            "nuclei": sample_nuclei,
            "rings": sample_rings,
            "nuclear_perk": sample_nuclear_perk,
            "ring_perk": sample_ring_perk,
        }
        print(f"{sample_name:>8}: {len(sample_nucleus_regions)} nuclei, {len(sample_ring_regions)} rings")

    print("label images saved in:", segmentation_folder)
    return (results,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 11. Nuclear and cytoplasmic pERK

    Now we compare the pERK in the nuclei with the pERK in the rings, one sample at a time.
    The variable `histogram_condition` in the next cell chooses the sample. Change the text
    between the quotes to one of the names in `file_prefix`, and run the cell again.

    The histogram shows, for every cell, the mean pERK in its nucleus and in its ring. Both
    histograms use the same bins, so they can be compared: `np.linspace(a, b, 31)` gives 31
    evenly spaced values from `a` to `b`, which are the edges of 30 bins. `alpha=0.6` makes
    the bars see-through, so that both histograms stay visible. `label=` gives every histogram
    a name, and `ax.legend()` shows the names.
    """)
    return


@app.cell
def _():
    # CHOOSE THE SAMPLE FOR THE HISTOGRAM: "MEKi", "0 min", "5 min", "10 min", "30 min", "60 min", "120 min" or "240 min"
    histogram_condition = "10 min"
    return (histogram_condition,)


@app.cell
def _(histogram_condition, np, plt, results):
    nuclear_values = results[histogram_condition]["nuclear_perk"]
    ring_values = results[histogram_condition]["ring_perk"]

    # the same bins for both histograms
    bin_edges = np.linspace(
        min(nuclear_values.min(), ring_values.min()),
        max(nuclear_values.max(), ring_values.max()),
        31,
    )

    fig_nuclear_ring, ax_nuclear_ring = plt.subplots(figsize=(8, 6))
    ax_nuclear_ring.hist(nuclear_values, bins=bin_edges, alpha=0.6, label="nuclear")
    ax_nuclear_ring.hist(ring_values, bins=bin_edges, alpha=0.6, label="cytoplasmic ring")
    ax_nuclear_ring.set_xlabel("mean pERK intensity in the cell (camera counts)")
    ax_nuclear_ring.set_ylabel("number of cells")
    ax_nuclear_ring.set_title(f"pERK in nuclei and cytoplasmic rings, {histogram_condition}")
    ax_nuclear_ring.legend()
    fig_nuclear_ring.tight_layout()
    fig_nuclear_ring
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
