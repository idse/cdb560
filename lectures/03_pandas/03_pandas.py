import marimo

__generated_with = "0.25.2"
app = marimo.App(width="full")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Storing the numbers: tables with pandas

    In lecture 2 we segmented the nuclei, made rings around them and measured every cell. The
    numbers ended up in a dictionary of arrays, such as `results["10 min"]["nuclear_perk"]`.
    That works, but it becomes awkward when we want to ask questions like *which cells have a
    large nucleus and a lot of pERK?* or *what is the average at each time point?*

    The natural way to store measurements is a **table**: one row for every cell and one column
    for every property of the cell, like a spreadsheet. In Python, tables are handled by the
    library **pandas**, and a table is called a **DataFrame**.

    In this notebook we collect the measurements of all cells in one table, save it to a file,
    and explore it. We do not segment again: in lecture 2 we saved the label images of all
    samples to files, and here we load them.
    """)
    return


@app.cell
def _():
    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    import tifffile
    from pathlib import Path

    # scikit-image: regionprops_table measures the objects in a label image and gives the
    # result as a dictionary of columns
    from skimage.measure import regionprops_table

    return Path, mo, np, pd, plt, regionprops_table, tifffile


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. A first table

    A DataFrame can be made from a dictionary. Every **key** becomes the name of a column, and
    every **value** is a list with the numbers of that column. Here are three cells with
    made-up numbers:
    """)
    return


@app.cell
def _(pd):
    # a dictionary: the keys are the column names, the values are the lists of numbers
    small_data = {
        "cell": [1, 2, 3],
        "nuclear_area": [452, 510, 388],
        "nuclear_perk": [700, 745, 1210],
    }
    small_table = pd.DataFrame(small_data)
    small_table
    return (small_table,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The numbers on the left (0, 1, 2) are the **index**: the label of every row. Every
    DataFrame knows its own size and column names, as properties that we read with a dot, like
    the `shape` of an image:
    """)
    return


@app.cell
def _(small_table):
    print("shape (rows, columns):", small_table.shape)
    print("column names:", list(small_table.columns))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 1.1:** in the dictionary `small_data`, add a fourth cell: every list needs a
    fourth number. What is the `shape` now? Then add a new column `"cytoplasmic_perk"` with
    four numbers of your own.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### How many digits to show

    Measurements have many decimals, which makes a table hard to read. With
    `pd.set_option("display.precision", 2)` we tell pandas to show numbers with 2 decimals.
    This changes only how tables are *shown*, not the numbers in them. In the same way,
    `display.max_rows` is the largest number of rows that a table shows (marimo starts with 10).
    Change a number in the cell below and run it, and then run the cells that show a table
    again to see the effect.
    """)
    return


@app.cell
def _(pd):
    # the number of decimals that tables show
    pd.set_option("display.precision", 2)

    # the largest number of rows that tables show
    pd.set_option("display.max_rows", 10)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. The numbers of one sample

    Now the real data. We use the same images as in lecture 2. First the folders and the file
    names, in the dictionary `file_prefix` that holds the first part of the file name of every
    sample. The label images that we saved in lecture 2 are in the folder `pERK_segmentation`
    (if that folder does not exist yet, run lecture 2 first).
    """)
    return


@app.cell
def _(Path):
    # setup.sh downloads the lecture images here, outside the course repo.
    data_folder = Path.home() / "cdb560-data" / "pERK"

    # lecture 2 saved the label images of the nuclei and the rings here
    segmentation_folder = Path.home() / "cdb560-data" / "pERK_segmentation"

    # the first part of the file name of each sample (well and position), as in lecture 1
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
    return data_folder, file_prefix, segmentation_folder


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    For the 10 min sample we load the pERK image and the two label images that lecture 2
    saved, the nuclei and the rings, with `tifffile.imread`, like we load the images
    themselves.
    """)
    return


@app.cell
def _(data_folder, file_prefix, np, segmentation_folder, tifffile):
    example_prefix = file_prefix["10 min"]

    perk_file = data_folder / f"{example_prefix}_w0001.tif"
    nuclei_file = segmentation_folder / f"{example_prefix}_nuclei.tif"
    rings_file = segmentation_folder / f"{example_prefix}_rings.tif"

    example_perk_image = tifffile.imread(perk_file)
    example_nuclei = tifffile.imread(nuclei_file)
    example_rings = tifffile.imread(rings_file)

    # the number of nuclei: the different label numbers, minus 1 for the background (0)
    label_numbers = np.unique(example_nuclei)
    print("number of nuclei:", len(label_numbers) - 1)
    return example_nuclei, example_perk_image, example_rings


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    In lecture 2 we measured the nuclei with `regionprops` and then collected the values in
    lists. `regionprops_table` does the measuring and the collecting in one step: it returns a
    dictionary with one list of numbers for every property we ask for. A dictionary of lists is
    exactly what `pd.DataFrame` turns into a table. We ask for the label number of the nucleus,
    its area, its centroid (position), its eccentricity (how elongated it is), and the mean pERK
    inside it, measured on the pERK image. First we write the names of these properties in a
    list, then we measure them, then we turn the result into a table.
    """)
    return


@app.cell
def _(example_nuclei, example_perk_image, pd, regionprops_table):
    # the properties that we want to measure
    nuclear_properties = ["label", "area", "centroid", "eccentricity", "intensity_mean"]

    # measure them: the result is a dictionary with one list of numbers for every property
    nuclear_measurements = regionprops_table(
        example_nuclei,
        intensity_image=example_perk_image,
        properties=nuclear_properties,
    )

    # turn the dictionary into a table
    nuclear_table = pd.DataFrame(nuclear_measurements)
    nuclear_table
    return nuclear_properties, nuclear_table


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The centroid has two numbers, so it became two columns: `centroid-0` is the row (y) and
    `centroid-1` is the column (x). The column names are not very descriptive, and later we
    will add the measurements of the rings, so we give every column a clearer name with
    `rename(columns=...)` with a dictionary of old name: new name:
    """)
    return


@app.cell
def _(nuclear_table):
    # the old names and the new names
    nuclear_names = {
        "label": "cell",
        "area": "nuclear_area",
        "centroid-0": "y",
        "centroid-1": "x",
        "eccentricity": "nuclear_eccentricity",
        "intensity_mean": "nuclear_perk",
    }
    nuclear_table_renamed = nuclear_table.rename(columns=nuclear_names)
    nuclear_table_renamed
    return nuclear_names, nuclear_table_renamed


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 2.1:** add one more name to the list `nuclear_properties`, for example
    `"perimeter"` (the length of the outline), and run the cell again. Which column appears? Do you have to change the cell with `rename`?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The same measurements for the rings give a second table. Both tables have a column `cell`
    with the number of the nucleus, because a ring has the number of its nucleus.
    `merge(..., on="cell")` joins two tables on a shared column: each row of the first table
    gets the row of the second table with the same cell number (like looking up values in
    Excel). The result is one table with the properties of the nucleus and of its ring.
    """)
    return


@app.cell
def _(
    example_perk_image,
    example_rings,
    nuclear_table_renamed,
    pd,
    regionprops_table,
):
    ring_properties = ["label", "area", "intensity_mean"]
    ring_names = {"label": "cell", "area": "ring_area", "intensity_mean": "ring_perk"}

    ring_measurements = regionprops_table(
        example_rings,
        intensity_image=example_perk_image,
        properties=ring_properties,
    )
    ring_table = pd.DataFrame(ring_measurements)
    ring_table_renamed = ring_table.rename(columns=ring_names)

    # join the two tables on the column "cell"
    example_table = nuclear_table_renamed.merge(ring_table_renamed, on="cell")
    example_table
    return ring_names, ring_properties


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. All samples in one table

    The table above holds one sample. We repeat the steps for every sample with the loop from
    lecture 2, and the tables of the different samples are glued under each other. For every
    sample we add a column `sample` with its name: assigning one value to a new column,
    `table["sample"] = "10 min"`, fills the whole column with it. We collect the tables in a
    list, and `pd.concat(list, ignore_index=True)` stacks them into one table and numbers the
    rows 0, 1, 2, ... again. The properties and the new names are the ones from above.
    """)
    return


@app.cell
def _(
    data_folder,
    file_prefix,
    nuclear_names,
    nuclear_properties,
    pd,
    regionprops_table,
    ring_names,
    ring_properties,
    segmentation_folder,
    tifffile,
):
    sample_tables = []

    for sample_name, sample_prefix in file_prefix.items():
        # the pERK image and the two label images that we saved in lecture 2
        sample_perk_file = data_folder / f"{sample_prefix}_w0001.tif"
        sample_nuclei_file = segmentation_folder / f"{sample_prefix}_nuclei.tif"
        sample_rings_file = segmentation_folder / f"{sample_prefix}_rings.tif"

        sample_perk_image = tifffile.imread(sample_perk_file)
        sample_nuclei = tifffile.imread(sample_nuclei_file)
        sample_rings = tifffile.imread(sample_rings_file)

        # the table of the nuclei, as above
        sample_nuclear_measurements = regionprops_table(
            sample_nuclei,
            intensity_image=sample_perk_image,
            properties=nuclear_properties,
        )
        sample_nuclear_table = pd.DataFrame(sample_nuclear_measurements)
        sample_nuclear_table = sample_nuclear_table.rename(columns=nuclear_names)

        # the table of the rings, as above
        sample_ring_measurements = regionprops_table(
            sample_rings,
            intensity_image=sample_perk_image,
            properties=ring_properties,
        )
        sample_ring_table = pd.DataFrame(sample_ring_measurements)
        sample_ring_table = sample_ring_table.rename(columns=ring_names)

        # one table for this sample, with a column with the name of the sample
        sample_table = sample_nuclear_table.merge(sample_ring_table, on="cell")
        sample_table["sample"] = sample_name
        sample_tables.append(sample_table)

        print(f"{sample_name:>8}: {len(sample_table)} cells")

    stacked_cells = pd.concat(sample_tables, ignore_index=True)
    stacked_cells
    return (stacked_cells,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Two more columns

    Calculations with whole columns give a new column, which we store under a new name. The
    ratio of the pERK in the nucleus to the pERK in the ring tells us where the pERK is: a
    ratio above 1 means more pERK in the nucleus than in the cytoplasm.

    The names of the samples are text, so we cannot plot them over time. We add a column
    `minutes` with the number of minutes of every sample. `map` looks up every sample name in
    a dictionary and gives the matching value. The MEKi sample has no time, so we give it
    `np.nan`, which means "not a number": a missing value.

    We first make a copy of the table with `copy()`, so that the original table stays as it
    was, and add the columns to the copy, which we call `all_cells`.
    """)
    return


@app.cell
def _(np, stacked_cells):
    all_cells = stacked_cells.copy()

    all_cells["perk_ratio"] = all_cells["nuclear_perk"] / all_cells["ring_perk"]

    minutes_of_sample = {
        "MEKi": np.nan,
        "0 min": 0,
        "5 min": 5,
        "10 min": 10,
        "30 min": 30,
        "60 min": 60,
        "120 min": 120,
        "240 min": 240,
    }
    all_cells["minutes"] = all_cells["sample"].map(minutes_of_sample)

    all_cells[["sample", "minutes", "nuclear_perk", "ring_perk", "perk_ratio"]]
    return (all_cells,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Exploring the table

    Now all measurements are in one table, `all_cells`, with one row for every cell. Note that
    the cell numbers only identify a cell *within* its sample: every sample has a cell 5. A
    cell is identified by its sample and its number together.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Looking at the table

    `all_cells.head()` shows the first rows (`all_cells.head(10)` the first ten), and
    `describe()` summarizes every column: the count, mean, standard deviation, minimum,
    quartiles and maximum.
    """)
    return


@app.cell
def _(all_cells):
    print("shape (rows, columns):", all_cells.shape)
    all_cells.describe()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 4.1:** how many cells are in the table, and how many properties does every
    cell have? What are the mean and the largest nuclear area? Read it from the table, not
    from the plots of lecture 2.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Selecting columns

    A column is selected with its name in square brackets: `all_cells["nuclear_area"]`. It is a
    list of numbers with the index of the table, called a *Series*. To select several columns at
    once, give a list of names: `all_cells[["nuclear_area", "nuclear_perk"]]` has double
    brackets, because the inner brackets make the list. A column behaves like a numpy array, so
    we can calculate with it, for example `all_cells["nuclear_area"].mean()`.
    """)
    return


@app.cell
def _(all_cells):
    print("mean nuclear area:", all_cells["nuclear_area"].mean())
    all_cells[["nuclear_area", "nuclear_perk"]]
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Selecting rows: filtering

    To select rows, we first make a column of `True` and `False` values, a **mask**:
    `all_cells["nuclear_area"] > 600` is `True` for the cells with a nucleus larger than 600
    pixels. Putting a mask in square brackets keeps only the rows where it is `True`:
    `all_cells[mask]`. Masks can be combined with `&` ("and") and `|` ("or"). Below we give every mask a name
    first; if you write the conditions directly inside the brackets, every condition needs
    its own parentheses, as in `all_cells[(a > 1) & (b < 2)]`.
    """)
    return


@app.cell
def _(all_cells):
    large_nucleus = all_cells["nuclear_area"] > 600
    high_perk = all_cells["nuclear_perk"] > 2000

    large_and_high = all_cells[large_nucleus & high_perk]
    print("cells with a large nucleus and high nuclear pERK:", len(large_and_high))
    large_and_high
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 4.2:** how many cells have a nuclear area above 600 pixels? In which sample are
    these cells found most often? (Hint: the column `all_cells["sample"]` has a method
    `value_counts()`, and a mask can be applied to a column as well as to the whole table.)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Grouping: one number per sample

    `all_cells.groupby("sample")` splits the table into one group per sample. After a
    `groupby` we pick the columns we want, and apply a calculation to every group: `.mean()`,
    `.median()`, `.std()` or `.size()` (the number of rows).
    """)
    return


@app.cell
def _(all_cells):
    # one group of rows for every sample
    sample_groups = all_cells.groupby("sample")

    print(sample_groups.size())

    # the mean of three columns, for every sample
    columns_to_average = ["nuclear_perk", "ring_perk", "perk_ratio"]
    sample_groups[columns_to_average].mean()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The groups are sorted alphabetically, so `"10 min"` comes before `"5 min"`. Grouping by the
    numerical column `minutes` sorts the groups by time instead. The MEKi cells have no
    `minutes`, so they are left out of that grouping.

    **Exercise 4.3:** calculate the *median* nuclear pERK of every sample instead of the mean.
    Are the numbers different? What does that tell you about the distribution of the pERK
    values within a sample?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Plotting the table

    We plot the mean and the standard deviation of the pERK over time. The bars are the
    standard deviation between the cells of a time point, not the uncertainty of the mean. The
    result of a `groupby` has the grouping column as its index, so `mean_perk.index` holds the
    minutes.
    """)
    return


@app.cell
def _(all_cells, plt):
    # one group of rows for every time point, then the mean and the standard deviation
    time_groups = all_cells.groupby("minutes")
    perk_columns = ["nuclear_perk", "ring_perk"]
    mean_perk = time_groups[perk_columns].mean()
    std_perk = time_groups[perk_columns].std()

    # the numbers that we plot
    minutes = mean_perk.index
    nuclear_mean = mean_perk["nuclear_perk"]
    nuclear_std = std_perk["nuclear_perk"]
    ring_mean = mean_perk["ring_perk"]
    ring_std = std_perk["ring_perk"]

    fig_time, ax_time = plt.subplots(figsize=(8, 6))
    # errorbar draws every mean as a point with bars (yerr) of the standard deviation;
    # capsize is the width of the caps at the ends of the bars
    ax_time.errorbar(minutes, nuclear_mean, yerr=nuclear_std, marker="o", capsize=3, label="nuclear")
    ax_time.errorbar(minutes, ring_mean, yerr=ring_std, marker="o", capsize=3, label="cytoplasmic ring")
    ax_time.set_xlabel("time after stimulation (min)")
    ax_time.set_ylabel("mean pERK intensity per cell (camera counts)")
    ax_time.set_title("pERK over time, from the table of all cells")
    ax_time.legend()
    fig_time.tight_layout()
    fig_time
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 4.4:** add a gray dashed horizontal line for the mean nuclear pERK of the MEKi
    sample with `ax_time.axhline(...)`, like in lecture 1. First select the MEKi cells with a
    mask, `all_cells[all_cells["sample"] == "MEKi"]`, and take the mean of their column
    `"nuclear_perk"`.

    **Exercise 4.5:** plot the mean `perk_ratio` over time. At which time points is there more
    pERK in the nucleus than in the ring, and at which time points less?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. Saving and loading the table

    A table is saved as a **CSV** file (comma-separated values), a plain text file that every
    program can read, including Excel. `to_csv` saves it and `pd.read_csv` loads it again.
    `index=False` leaves out the row numbers. The file goes in the data folder, outside the
    course repository.
    """)
    return


@app.cell
def _(Path, all_cells, pd):
    table_file = Path.home() / "cdb560-data" / "pERK_cells.csv"
    all_cells.to_csv(table_file, index=False)

    loaded_table = pd.read_csv(table_file)
    print("saved in:", table_file)
    print("shape of the table that we loaded:", loaded_table.shape)
    loaded_table.head()
    return (table_file,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 5.1:** look at the file itself in VS Code: choose *File > Open File...* and
    paste the path that is printed above (`saved in: ...`). The file is not in the course
    folder, so you will not find it in the Explorer on the left. What is in the first line?
    How are the values of one row separated? And what stands at the end of the first rows, in
    the column `minutes`, and why? (These are the MEKi cells, which have no time.)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Downloading the file to your own computer

    On Great Lakes you only have VS Code, so you cannot open the CSV with Excel there. marimo
    can send a file to your own computer: `mo.download(...)` makes a download button. The page
    that you look at is in the browser on your own computer, so the file ends up in your
    Downloads folder. `table_file.read_bytes()` reads the file as raw bytes, and `filename=` is
    the name of the downloaded file.
    """)
    return


@app.cell
def _(mo, table_file):
    # the content of the file, as raw bytes
    csv_bytes = table_file.read_bytes()

    mo.download(
        csv_bytes,
        filename="pERK_cells.csv",
        mimetype="text/csv",
        label="Download pERK_cells.csv",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 5.2 (optional):** click the button and open the downloaded file with Excel, or
    another spreadsheet program, on your own computer. Do you see the same columns?
    """)
    return


if __name__ == "__main__":
    app.run()
