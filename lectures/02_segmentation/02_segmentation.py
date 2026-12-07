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

    return Path, mo, models, plt, tifffile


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

    nuclear_file = data_folder / "A2_200819_ppERK_timeseries_E6T_MIP_p0006_w0000.tif"
    nuclear_image = tifffile.imread(nuclear_file)
    return (nuclear_image,)


@app.cell
def _(nuclear_image, plt):
    fig_nuclei, ax_nuclei = plt.subplots(figsize=(7, 7))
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
    # gpu=True uses the graphics card when there is one, otherwise the normal processor
    cellpose_model = models.CellposeModel(gpu=True)
    print("Cellpose is ready, running on:", cellpose_model.device)
    return


if __name__ == "__main__":
    app.run()
