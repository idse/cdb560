import marimo

__generated_with = "0.25.2"
app = marimo.App(width="full")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Advanced segmentation: when the objects are not blobs

    *This notebook is a first outline and is not finished yet.*

    Cellpose works very well for objects that look like blobs: nuclei and cells. But many
    structures that biologists want to measure are not blobs:

    - **axons**: long, thin, branching lines;
    - **microtubules**: filaments that form networks;
    - other structures such as vessels, fibers, membranes and organelle networks.

    There is no single object to find, and a line that is only a few pixels wide cannot be
    outlined like a cell. For such images we need something more than Cellpose.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Outline

    1. **Why blob segmentation fails** for thin, long and branching structures.
    2. **Enhance the structure first:** filters that respond to lines and ridges
       (`skimage.filters`: `frangi`, `sato`, `meijering`).
    3. **Threshold, clean up and skeletonize** (`skimage.morphology.skeletonize`): measure
       length, branch points and the number of branches.
    4. **Pixel classification:** train a classifier from a few examples that you paint
       yourself (for example with ilastik, or `skimage.future.TrainableSegmenter`).
    5. **Deep learning models** trained on your own type of structure: when are they worth it?
    6. **Checking the result and choosing what to measure:** length, width, orientation, density.
    """)
    return


@app.cell
def _():
    import marimo as mo

    return (mo,)


if __name__ == "__main__":
    app.run()
