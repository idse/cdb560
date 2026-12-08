import marimo

__generated_with = "0.25.2"
app = marimo.App(width="full")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Our first python script
    Marimo scripts have two types of cells: code and markdown. This is a markdown cell.
    Different heading levels are created in a markdown cell with different numbers of leading hashtages.
    Try to edit this cell (double click) and you will see.
    """)
    return


@app.cell
def _():
    # import the modules we'll need, this is best done at the top of the script
    # module are reusable collection of functions

    # marimo gives the notebook functionality so we can see the output (plots, etc) embedded in our code
    import marimo as mo 

    # matplotlib gives standard plotting functionality in python
    import matplotlib.pyplot as plt

    # lets us make our own colormap (used to show pERK in red)
    from matplotlib.colors import LinearSegmentedColormap

    # tifffile reads microscopy tif files, unlike other readers it can handle imagej hyperstacks and OME metadata
    import tifffile

    # numpy handles grids of numbers (arrays); we use it to build a color image
    import numpy as np

    return mo, np, plt, tifffile


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # pERK after stimulation: a first look at the data

    In this notebook you will look at microscope images, see that an image is a grid
    of numbers, and measure how the signal of **pERK** (phosphorylated ERK, a readout
    of MAPK signaling) changes over time after cells are stimulated.

    The cells were fixed at different times after stimulation and stained for two things:

    - **Channel 0**: the nuclei (DAPI, a DNA stain).
    - **Channel 1**: pERK, the signal we want to measure.

    One sample was treated with a **MEK inhibitor (MEKi)**, which blocks the pathway
    upstream of ERK. If the pERK staining is specific, this sample should show very
    little signal.

    Run the cells from top to bottom. Read the text above each cell first.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Load and look at one image

    First we tell Python where the data is and which files we want: the nuclear
    image and the pERK image of the sample at **0 min** (before stimulation).

    In the code below, a line like `data_folder = "data/pERK"` creates a **variable**:
    a name (left of the `=`) that stores a value (right of the `=`), so we can use the
    name later instead of retyping the value. Text in quotes, like a folder name or
    filename, is called a **string**. Adding two strings with `+` glues them together.

    The filename itself tells us which sample it is: `A2` is the well, `p0006` the
    position, and `w0000` / `w0001` the channel.
    """)
    return


@app.cell
def _():
    from pathlib import Path

    # setup.sh downloads the lecture images here, outside the course repo.
    # Path.home() is your home folder, so this works on every computer.
    data_path = Path.home() / "cdb560-data" / "pERK"

    # str(...) turns the path into text, so that we can glue file names to it with +.
    data_folder = str(data_path)

    # folder + "/" + filename gives the full path of each file
    nuclear_file = data_folder + "/A2_200819_ppERK_timeseries_E6T_MIP_p0006_w0000.tif"
    perk_file = data_folder + "/A2_200819_ppERK_timeseries_E6T_MIP_p0006_w0001.tif"
    return data_folder, nuclear_file, perk_file


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    So far we only have the *names* of the files. Now we read them from disk.

    `tifffile.imread(...)` is a **function** from the `tifffile` module: it takes input parameters in the parentheses (here a filename) and it returns something
    (here the image). It returns the image as an **array**, which is a grid of
    numbers, like a table in a spreadsheet where every cell holds one number.
    We store each array in a variable so we can work with it below.
    """)
    return


@app.cell
def _(nuclear_file, perk_file, tifffile):
    # read each file and keep the resulting array under a descriptive name
    nuclear_image = tifffile.imread(nuclear_file)
    perk_image = tifffile.imread(perk_file)
    return nuclear_image, perk_image


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Now let's look at the pERK image. `plt.imshow(...)` draws an image; the option
    `cmap="gray"` (short for *colormap*) says to show it in gray levels.
    The last line, `plt.gca()`, hands the finished plot to marimo so it appears
    below the cell.
    """)
    return


@app.cell
def _(perk_image, plt):
    plt.imshow(perk_image, cmap="gray")
    plt.gca()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 1.1:** modify the code above to show the nuclear image

    **Question:** the pERK image looks dark. Why? Keep the question in mind;
    we come back to it in section 4.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. An image is a grid of numbers

    To the computer, the picture above is just the array we loaded: a table with one
    number per pixel. We can ask the array about itself by writing a dot after its
    name, followed by a **property** (a fact about the array, for example
    `perk_image.shape`) or a **method** (a function that belongs to the array, with
    parentheses, for example `perk_image.min()`). `print` shows the answer below the cell.

    The array is a **numpy** array: numpy is the Python library for grids of numbers, which we
    imported at the top as `np`. Functions from numpy, such as `np.zeros` or `np.percentile`,
    work directly on arrays. And a calculation with an array is done for every number in it
    at once: `perk_image / 2` halves every pixel. (Section 3 uses this to scale an image to
    values between 0 and 1.)

    - **shape** (property): the size of the table, as (rows, columns)
    - **dtype** (property): the kind of number stored (more on this below)
    - **min() / max()** (methods): the smallest and largest number in the table
    """)
    return


@app.cell
def _(perk_image):
    print("shape (rows, columns):", perk_image.shape)
    print("dtype:", perk_image.dtype)
    print("smallest value:", perk_image.min())
    print("largest value:", perk_image.max())
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    `uint16` means *unsigned 16-bit integer*: whole numbers from 0 to 65535.
    A higher number means more light reached the camera at that pixel.

    Here is the value of a single pixel. Python counts from 0, and we give the
    **row first, then the column**.
    """)
    return


@app.cell
def _(perk_image):
    row = 500
    column = 300
    print("pERK value at that pixel:", perk_image[row, column])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Now a small square of 20 × 20 pixels. To cut a piece out of an array we use a
    **slice**: `start:stop` selects the rows (or columns) from `start` up to, but
    **not including**, `stop`. So `perk_image[500:520, 300:320]` is rows 500 to 519 and
    columns 300 to 319: 20 × 20 pixels. If you leave out the start, it begins at 0
    (`:6` means the first six, 0 to 5). A colon on its own (`:`) means everything.

    In the plot, every square is one pixel. Below it, the top left corner of the
    same square is printed as numbers.
    """)
    return


@app.cell
def _(perk_image, plt):
    crop = perk_image[500:520, 300:320]

    # interpolation="nearest" shows every pixel as a sharp square
    plt.imshow(crop, cmap="gray", interpolation="nearest")
    plt.gca()
    return (crop,)


@app.cell
def _(crop):
    # the first 6 rows and 6 columns of the crop
    print(crop[:6, :6])
    print("shape of the crop:", crop.shape)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 2.1:** change `row` and `column` above to look at another pixel, or change
    the numbers in `perk_image[500:520, 300:320]` to zoom in somewhere else.
    Or ask Claude: *"Write code that finds the row and column of the brightest pixel
    in the pERK image."*

    **Exercise 2.2:** change the slice so that the crop has 10 rows and 30 columns.
    Check the printed shape of the crop above. Then run
    `print(perk_image[:, 300].shape)` in a new cell. What does this slice select?

    **Note:** an image is just a table of numbers, so what you practiced here (reading
    a value, slicing out a piece, checking the shape) works the same for any other table:
    a plate-reader plate, a spreadsheet of measurements, a time series.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Making a better figure

    The quick plots above have no titles or labels. To control a figure, we first
    create it ourselves with `plt.subplots()`. It gives back two **objects**:

    - `fig_single`, the **figure**: the whole canvas, like a blank sheet of paper.
    - `ax_single`, the **axes**: the plot area on that sheet, with the x and y axis.
      (In matplotlib one "axes" object is one plot.)

    Like the array in section 2, an object has properties and methods. The axes
    has **methods** that draw things and change how the plot looks. We call a method by
    writing the object's name, a dot, the method name, and the parameters in parentheses:

    - `ax_single.imshow(perk_image, cmap="gray")` draws the image on this axes
    - `ax_single.set_title("...")` writes a title above the axes
    - `ax_single.set_xlabel("...")` and `ax_single.set_ylabel("...")` label the axes.
      Always say what is plotted and in which unit.

    The last line, `fig_single`, shows the figure.
    """)
    return


@app.cell
def _(perk_image, plt):
    fig_single, ax_single = plt.subplots()

    ax_single.imshow(perk_image, cmap="gray")
    ax_single.set_title("pERK (channel 1)")
    ax_single.set_xlabel("x (pixels)")
    ax_single.set_ylabel("y (pixels)")

    fig_single
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 3.1:** In the cell above, change the title to `"pERK, 0 min"` and run
    the cell again. Then replace `cmap="gray"` by `cmap="magma"` and run it again.

    Question: which numbers in `perk_image` changed? (Check with
    `perk_image.max()` in a new cell.) What does the colormap change?

    **Exercise 3.2:** Ask Claude Code to turn off the tick marks and tick labels (numbers on the side of the image). Can you explain how it did that?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Now both channels side by side, the nuclei in gray and pERK in red.

    - `plt.subplots(1, 2)` makes a figure with 1 row and 2 columns of axes. It returns
      the figure and a *pair* of axes, which we name `ax_nuclear` and `ax_perk`
      (the parentheses on the left unpack the pair). Then we call the same methods
      as above, once for each axes.
    - `figsize=(11, 6)` sets the size of the figure in inches. `tight_layout()` is
      a method of the *figure*: it spaces the axes so labels do not overlap.
    """)
    return


@app.cell
def _(nuclear_image, perk_image, plt):
    fig_side, (ax_nuclear, ax_perk) = plt.subplots(1, 2, figsize=(11, 6))

    ax_nuclear.imshow(nuclear_image, cmap="gray")
    ax_nuclear.set_title("Nuclei (channel 0)")
    ax_nuclear.set_xlabel("x (pixels)")
    ax_nuclear.set_ylabel("y (pixels)")

    ax_perk.imshow(perk_image, cmap="gray")
    ax_perk.set_title("pERK (channel 1)")
    ax_perk.set_xlabel("x (pixels)")
    ax_perk.set_ylabel("y (pixels)")

    fig_side.tight_layout()
    fig_side
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 3.3:** Ask Claude to show the nuclei in blue instead of gray. How does that work?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Overlaying both channels in one picture

    So far each channel had its own panel. To see where pERK is *relative to the
    nuclei*, we can put both in one picture, in different colors.

    A color image is an array with **three grids** (layers) instead of one: how much
    **R**ed, **G**reen and **B**lue light each pixel gets. Its shape is
    `(rows, columns, 3)`. Your screen mixes the three lights: red + green = yellow,
    red + blue = magenta, all three = white, none = black.

    We start with an all-black color image (`np.zeros`), then fill one layer per
    channel. In `overlay[:, :, 0]` the colons mean "all rows" and "all columns", and the
    last number picks the layer: 0 = red, 1 = green, 2 = blue (Python counts from 0).
    For color images, `imshow` expects values between 0 and 1, so we divide each
    channel by its largest value. The result will look dark, for the same reason the
    pERK image looked dark at the start; we fix that in section 4.
    """)
    return


@app.cell
def _(np, nuclear_image, perk_image, plt):
    rows, columns = perk_image.shape

    # an all-black color image: 3 layers of zeros
    overlay = np.zeros((rows, columns, 3))

    # layer 0 = red, layer 1 = green, layer 2 = blue
    overlay[:, :, 0] = perk_image / perk_image.max()  # pERK in red
    overlay[:, :, 2] = nuclear_image / nuclear_image.max()  # nuclei in blue

    fig_overlay, ax_overlay = plt.subplots(figsize=(6.5, 6))
    ax_overlay.imshow(overlay)
    ax_overlay.set_title("Overlay: pERK (red) and nuclei (blue)")
    ax_overlay.set_xlabel("x (pixels)")
    ax_overlay.set_ylabel("y (pixels)")
    fig_overlay.tight_layout()
    fig_overlay
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 3.4:** in the cell above, put the nuclei in the green layer (index 1)
    instead of the blue one (index 2), and update the title. Which color is each
    channel now? Look at where the red pERK signal is compared to the green nuclei.

    **Exercise 3.5:** now also copy the pERK data into the blue layer, so that pERK
    uses both red and blue (`overlay[:, :, 2] = perk_image / perk_image.max()`).
    Which color does pERK have now? Why does mixing red and blue give that color?

    **Question:** the colors are only for display. Why might this magenta and green
    combination be a better choice than red and green for a colleague who is
    red-green colorblind?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Contrast

    To display an image, the numbers are turned into gray levels. By default the
    smallest value is shown black and the largest white. If a few pixels are very
    bright, everything else looks dark. That is why the pERK image looked dim.

    The **histogram** shows how many pixels there are at each intensity. The y-axis
    is logarithmic, because there are far more dim pixels than bright ones.
    """)
    return


@app.cell
def _(perk_image, plt):
    fig_hist, ax_hist = plt.subplots(figsize=(8, 6))
    # hist counts how many pixels fall in each of 200 intensity ranges (bins), one bar each
    ax_hist.hist(perk_image.ravel(), bins=200, color="gray")
    # a logarithmic y-axis, because there are far more dim pixels than bright ones
    ax_hist.set_yscale("log")
    ax_hist.set_xlabel("pixel intensity (camera counts)")
    ax_hist.set_ylabel("number of pixels")
    ax_hist.set_title("pERK intensity histogram")
    fig_hist.tight_layout()
    fig_hist
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 4.1**: Do you understand all the code in the cell above? What does perk_image.ravel() do? Ask Claude to explain if you don't know.

    **Moving forward make sure you understand the code in each cell and ask Claude to explain if you don't.**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The below slider sets the **display limits** for the image after it: pixels at or below the left handle are
    drawn black, pixels at or above the right handle are drawn white.
    Move the handles and watch the image. This changes only how the image is shown,
    not the data.
    """)
    return


@app.cell
def _(mo, perk_image):
    # int(...) turns a number into a whole number: the slider works with whole numbers
    lowest_value = int(perk_image.min())
    highest_value = int(perk_image.max())

    contrast_slider = mo.ui.range_slider(
        start=0,
        stop=highest_value,
        step=50,
        value=[lowest_value, highest_value],
        label="display limits",
        show_value=True,
        full_width=True,
    )
    contrast_slider
    return (contrast_slider,)


@app.cell
def _(contrast_slider, perk_image, plt):
    lower_limit, upper_limit = contrast_slider.value

    fig_contrast, ax_contrast = plt.subplots(figsize=(6.5, 6))
    contrast_view = ax_contrast.imshow(
        perk_image, cmap="gray", vmin=lower_limit, vmax=upper_limit
    )
    ax_contrast.set_title("pERK with chosen display limits")
    ax_contrast.set_xlabel("x (pixels)")
    ax_contrast.set_ylabel("y (pixels)")
    fig_contrast.colorbar(contrast_view, ax=ax_contrast, label="intensity (camera counts)")
    fig_contrast.tight_layout()
    fig_contrast
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 4.2:** look at the histogram above and guess an upper display limit
    that would show the cells well. Then set the right handle of the slider to
    your guess and adjust both handles until the cells are easy to see.
    Write down your two numbers.

    **Exercise 4.3:** now move the left handle far to the right, to about 2000.

    **Question:** what disappears? Is the image with the best contrast the "true" image?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Choosing display limits with percentiles

    Moving sliders until the image looks right is slow, and everybody ends up with
    different numbers. A practical, repeatable alternative is to let the data decide,
    using **percentiles**.

    The 2nd percentile is the value below which 2% of all pixels lie, and the 98th
    percentile is the value below which 98% of all pixels lie.
    `np.percentile(image, (2, 98))` gives both numbers. If we use them as the black and
    white points, the darkest 2% of the pixels are drawn black and the brightest 2% white,
    and all gray levels are used for the 96% in between. A few extremely bright pixels no
    longer decide how the whole image looks.

    The next cell prints the numbers with an **f-string**: text that starts with `f`, where
    everything between `{...}` is replaced by the value of the variable or calculation inside.
    In `{percentile_low:.0f}` the `:.0f` after the colon means: show the number without
    decimals (`:.2f` would show two).
    """)
    return


@app.cell
def _(np, perk_image):
    percentile_low, percentile_high = np.percentile(perk_image, (2, 98))

    print(f"2nd percentile: {percentile_low:.0f}   98th percentile: {percentile_high:.0f}")
    print(f"lowest value:   {perk_image.min()}   highest value:   {perk_image.max()}")
    return percentile_high, percentile_low


@app.cell
def _(percentile_high, percentile_low, perk_image, plt):
    fig_percentile, axes_percentile = plt.subplots(1, 2, figsize=(13, 6))

    # left: the default, lowest value = black and highest value = white
    view_default = axes_percentile[0].imshow(perk_image, cmap="gray")
    axes_percentile[0].set_title("default: lowest to highest value")
    fig_percentile.colorbar(view_default, ax=axes_percentile[0], label="intensity (camera counts)", shrink=0.8)

    # right: 2nd percentile = black and 98th percentile = white
    view_percentile = axes_percentile[1].imshow(
        perk_image, cmap="gray", vmin=percentile_low, vmax=percentile_high
    )
    axes_percentile[1].set_title("display limits from the 2nd and 98th percentile")
    fig_percentile.colorbar(view_percentile, ax=axes_percentile[1], label="intensity (camera counts)", shrink=0.8)

    # a for loop repeats the indented lines for every item of a list: here it labels both axes
    for ax_percentile in axes_percentile:
        ax_percentile.set_xlabel("x (pixels)")
        ax_percentile.set_ylabel("y (pixels)")
    fig_percentile.tight_layout()
    fig_percentile
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Like the slider, this changes only how the image is *shown*: `vmin` and `vmax` tell
    `imshow` which values to draw black and white, and the numbers in `perk_image` stay
    exactly the same. That matters, because all measurements should be made on the original
    numbers. (scikit-image has a function, `exposure.rescale_intensity`, that makes a new,
    rescaled *copy* of the image. It gives the same picture, but never measure on such a copy.)

    **Exercise 4.4:** in the first cell above, change `(2, 98)` to `(0.1, 99.9)` and then to
    `(10, 90)`. How do the two numbers and the image change? Which version would you show
    to a colleague, and why?

    **Exercise 4.5:** do the same for the nuclear image: compute its 2nd and 98th
    percentile and show it with these display limits.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. Browse the time series

    There is one image for each of 8 samples. Their filenames differ only in the
    first part (well and position), so we keep that part for each sample.
    The end of the filename (`_w0000.tif` or `_w0001.tif`) selects the channel.

    To keep many values together, Python has two common containers (data structures):

    - A **list** is an ordered collection in square brackets, `[0, 5, 10]`. We pick an
      item by its **position**, counting from 0 as with pixels: `times[0]` is the first. `len(times)` gives the number
      of items, and `times.append(30)` adds an item at the end.
    - A **dictionary** is a collection of pairs in curly braces, `{key: value}`. We pick
      a value by its **key**, the name it is filed under: `well["MEKi"]`. Keys are
      usually text, so they are written in quotes.

    A list is like a row of numbered boxes; a dictionary is like a phone book, where
    you look up a name and get a number.
    """)
    return


@app.cell
def _():
    sample_times = [0, 5, 10, 30]  # a list of time points (minutes)
    print("first item:", sample_times[0])
    print("third item:", sample_times[2])
    print("number of items:", len(sample_times))

    well_of_sample = {"MEKi": "A1", "0 min": "A2", "5 min": "A3"}  # a dictionary
    print("well of the 5 min sample:", well_of_sample["5 min"])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Now the dictionary for our experiment. The keys are the sample names, the values
    are the first part of each filename. Notice that a dictionary can go over
    several lines: one `key: value` pair per line, separated by commas.
    """)
    return


@app.cell
def _():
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
    return (file_prefix,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 5.1:** in a new cell, look up the filename prefix of the 30 min sample
    with `file_prefix["30 min"]` and show it with `print(...)`.

    **Exercise 5.2:** now look up a sample that is not in the dictionary, for example
    `file_prefix["15 min"]`. Read the error message. What does it tell you?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    To compare samples by eye, all images must be shown with the **same display limits**.
    If every image were stretched to its own range, a weak sample would look as bright as
    a strong one. We choose the shared limits with the percentiles from above, using all
    8 samples: the **lowest 2nd percentile** becomes black and the **highest 98th
    percentile** becomes white. Then no image has more than 2% of its pixels drawn pure
    white or pure black. Nuclei and pERK are different stains, so each gets its own pair
    of limits.

    To go through all samples we use a `for` loop. `for sample_prefix in
    file_prefix.values():` repeats the indented lines below it once for each sample
    (`file_prefix.values()` gives the values of the dictionary, the first parts of the
    filenames). In every round we load the two images and store their percentiles in
    lists. The lists start empty (`a, b = [], []` makes two empty lists in one line) and
    `append` adds a value at the end of a list. Section 6 uses loops again and explains them
    further. `min(...)` and `max(...)`
    give the smallest and the largest number in a list.
    """)
    return


@app.cell
def _(data_folder, file_prefix, np, tifffile):
    nuclear_lows, nuclear_highs = [], []
    perk_lows, perk_highs = [], []

    for sample_prefix in file_prefix.values():
        nuclear_sample = tifffile.imread(data_folder + "/" + sample_prefix + "_w0000.tif")
        perk_sample = tifffile.imread(data_folder + "/" + sample_prefix + "_w0001.tif")

        low_nuclear, high_nuclear = np.percentile(nuclear_sample, (2, 98))
        low_perk, high_perk = np.percentile(perk_sample, (2, 98))

        nuclear_lows.append(low_nuclear)
        nuclear_highs.append(high_nuclear)
        perk_lows.append(low_perk)
        perk_highs.append(high_perk)

    # shared display limits: lowest of the 2nd percentiles, highest of the 98th percentiles
    nuclear_low, nuclear_high = min(nuclear_lows), max(nuclear_highs)
    perk_low, perk_high = min(perk_lows), max(perk_highs)

    print(f"nuclei: black = {nuclear_low:.0f}, white = {nuclear_high:.0f}")
    print(f"pERK:   black = {perk_low:.0f}, white = {perk_high:.0f}")
    return nuclear_high, nuclear_low, perk_high, perk_low


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The dropdown (`mo.ui.dropdown`) is a widget from marimo. Its options are the names
    in our dictionary: `file_prefix.keys()` gives the keys, and `list(...)` turns them
    into a list. After you choose, `file_prefix[condition]` looks up the filename prefix
    of that sample, and `+` glues the rest of the name to it.
    """)
    return


@app.cell
def _(file_prefix, mo):
    # the names of the samples: the keys of the dictionary, as a list
    sample_names = list(file_prefix.keys())

    condition_dropdown = mo.ui.dropdown(
        options=sample_names,
        value="0 min",
        label="sample",
    )
    condition_dropdown
    return (condition_dropdown,)


@app.cell
def _(
    condition_dropdown,
    data_folder,
    file_prefix,
    nuclear_high,
    nuclear_low,
    perk_high,
    perk_low,
    plt,
    tifffile,
):
    condition = condition_dropdown.value
    browse_prefix = data_folder + "/" + file_prefix[condition]

    browse_nuclear = tifffile.imread(browse_prefix + "_w0000.tif")
    browse_perk = tifffile.imread(browse_prefix + "_w0001.tif")

    # the same display limits for every sample (computed in the cell above)
    fig_browse, (ax_n, ax_p) = plt.subplots(1, 2, figsize=(13, 6))

    view_n = ax_n.imshow(browse_nuclear, cmap="gray", vmin=nuclear_low, vmax=nuclear_high)
    ax_n.set_title("Nuclei: " + condition)
    ax_n.set_xlabel("x (pixels)")
    ax_n.set_ylabel("y (pixels)")
    fig_browse.colorbar(view_n, ax=ax_n, label="intensity (camera counts)", shrink=0.8)

    view_p = ax_p.imshow(browse_perk, cmap="gray", vmin=perk_low, vmax=perk_high)
    ax_p.set_title("pERK: " + condition)
    ax_p.set_xlabel("x (pixels)")
    ax_p.set_ylabel("y (pixels)")
    fig_browse.colorbar(view_p, ax=ax_p, label="intensity (camera counts)", shrink=0.8)

    fig_browse.tight_layout()
    fig_browse
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 5.3:** use the dropdown to go through the samples in time order
    (0 min to 240 min). For each one, note whether you see pERK signal and where in
    the cell it is (nucleus, cytoplasm, both). Then look at the MEKi sample.

    **Question:** at which time point is the pERK signal strongest?

    **Exercise 5.4:** the MEKi and 0 min pERK images look dark. In the browse cell, replace
    `vmin=perk_low, vmax=perk_high` in the pERK `imshow` by the limits of the image itself:
    `vmin=np.percentile(browse_perk, 2), vmax=np.percentile(browse_perk, 98)`. Look at the
    MEKi, 0 min and 10 min samples again. What changes? Why would it be wrong to compare
    samples that are shown like this?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. pERK over time

    Now we measure one number per image: the **mean pERK intensity**, the average
    of all pixel values. We load the pERK image of each time point, take its mean,
    and collect the results in a list.

    We repeat the same steps for 7 images, so we use a **loop** again (the first one was in
    section 5). Here is how it works in detail. In the cell below:

    - `time_points` is a list of the times. `mean_perk = []` is an empty list that
      we will fill.
    - `for minutes in time_points:` repeats the **indented** lines below it once
      for each item of the list. In the first round `minutes` is 0, then 5, and so on.
      The indentation (4 spaces) tells Python which lines belong to the loop.
    - `mean_perk.append(...)` is a method of a list: it adds a value at the end.
    - `f"{minutes} min"` is an **f-string** again (first used in section 4). For
      `minutes = 30` it gives `"30 min"`, exactly a key of our dictionary `file_prefix`. In
      `{minutes:>4}` the `:>4` pads the number to width 4, and `{image.mean():.0f}` shows no
      decimals.
    """)
    return


@app.cell
def _(data_folder, file_prefix, tifffile):
    time_points = [0, 5, 10, 30, 60, 120, 240]  # minutes after stimulation

    mean_perk = []
    for minutes in time_points:
        image_prefix = data_folder + "/" + file_prefix[f"{minutes} min"]
        image = tifffile.imread(image_prefix + "_w0001.tif")
        mean_perk.append(image.mean())
        print(f"{minutes:>4} min: mean pERK = {image.mean():.0f}")
    return mean_perk, time_points


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 6.1:** change `:.0f` to `:.2f` in the cell above and run it. What
    changes? Then remove `240` from `time_points` and run it again: how many lines are
    printed now, and what happens to the plot below?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The MEKi sample has no time point, so we measure it separately and later draw it
    as a horizontal line: the "inhibited" baseline.
    """)
    return


@app.cell
def _(data_folder, file_prefix, tifffile):
    meki_image = tifffile.imread(data_folder + "/" + file_prefix["MEKi"] + "_w0001.tif")
    mean_perk_meki = meki_image.mean()
    print(f"MEKi: mean pERK = {mean_perk_meki:.0f}")
    return (mean_perk_meki,)


@app.cell
def _(mean_perk, mean_perk_meki, plt, time_points):
    fig_time, ax_time = plt.subplots(figsize=(8, 6))
    # "o-" means: a round marker ("o") at each point, joined by a line ("-")
    ax_time.plot(time_points, mean_perk, "o-", color="tab:red", markersize=8,
                 label="stimulated")
    # axhline draws a horizontal line across the plot, here at the MEKi value
    ax_time.axhline(mean_perk_meki, color="gray", linestyle="--", label="MEKi")
    ax_time.set_xlabel("time after stimulation (min)")
    ax_time.set_ylabel("mean pERK intensity (camera counts)")
    ax_time.set_title("pERK response to stimulation")
    # legend shows the names that we gave with label=...
    ax_time.legend()
    fig_time.tight_layout()
    fig_time
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 6.2:** describe the curve in words. How fast does it rise, when is the
    peak, does it return to baseline?

    **Exercise 6.3:** in a new cell, compute how many times higher the peak is than the
    MEKi sample: `max(mean_perk) / mean_perk_meki`. Is that a big effect?

    **Exercise 6.4:** ask Claude to *"plot the time axis on a log scale"* or
    *"rescale the curve so that MEKi is 0 and the peak is 1"*.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7. Discussion: is this a fair measurement?

    We averaged every pixel in the image. That was quick, but think about what the
    number contains.

    1. **Background.** Even where there are no cells, the camera reports a value
       (see the lowest values in the histogram). How does this offset change the
       shape of the curve? The ratio between samples?
    2. **Cell density.** If one image has twice as many cells as another, the mean
       goes up even if each cell has the same amount of pERK. How could you check
       this with the nuclear channel?
    3. **Nuclear vs. cytoplasmic signal.** Is pERK in the nucleus, the cytoplasm, or
       both? Can the whole-image mean tell you? Could the location of pERK change
       over time?
    4. **Single cells.** Do all cells respond alike, or do a few respond strongly
       while most do not? What does a mean hide?
    5. **Replicates.** We looked at one image per sample. How sure are you about the
       differences between time points?

    All of these point to the same solution: find each cell (or nucleus) in the image
    and measure per cell. That is **segmentation**, the topic of the next lecture.
    """)
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
