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
    small_table = pd.DataFrame({
        "cell": [1, 2, 3],
        "nuclear_area": [452, 510, 388],
        "nuclear_perk": [700, 745, 1210],
    })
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
    **Exercise 1.1:** in the cell with `small_table`, add a fourth cell: every list needs a
    fourth number. What is the `shape` now? Then add a new column `"cytoplasmic_perk"` with
    four numbers of your own.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. The numbers of one sample

    Now the real data. We use the same images as in lecture 2. First the folders and the file
    names, in the dictionary `file_prefix` that holds the first part of the file name of every
    sample. The label images that we saved in lecture 2 are in the folder `pERK_segmentation`.
    """)
    return


@app.cell
def _(Path):
    # setup.sh downloads the lecture images here, outside the course repo.
    data_folder = Path.home() / "cdb560-data" / "pERK"

    # lecture 2 saved the label images of the nuclei and the rings here
    segmentation_folder = Path.home() / "cdb560-data" / "pERK_segmentation"
    assert segmentation_folder.exists(), "The label images are missing: run lecture 2 first."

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
    example_perk_image = tifffile.imread(data_folder / f"{example_prefix}_w0001.tif")
    example_nuclei = tifffile.imread(segmentation_folder / f"{example_prefix}_nuclei.tif")
    example_rings = tifffile.imread(segmentation_folder / f"{example_prefix}_rings.tif")

    print("number of nuclei:", len(np.unique(example_nuclei)) - 1)
    return example_nuclei, example_perk_image, example_rings


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    In lecture 2 we measured the nuclei with `regionprops` and then collected the values in
    lists. `regionprops_table` does the measuring and the collecting in one step: it returns a
    dictionary with one list of numbers for every property we ask for. A dictionary of lists is
    exactly what `pd.DataFrame` turns into a table. We ask for the label number of the nucleus,
    its area, its centroid (position), its eccentricity (how elongated it is), and the mean pERK
    inside it, measured on the pERK image.
    """)
    return


@app.cell
def _(example_nuclei, example_perk_image, pd, regionprops_table):
    nuclear_table = pd.DataFrame(
        regionprops_table(
            example_nuclei,
            intensity_image=example_perk_image,
            properties=("label", "area", "centroid", "eccentricity", "intensity_mean"),
        )
    )
    nuclear_table
    return (nuclear_table,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The centroid has two numbers, so it became two columns: `centroid-0` is the row (y) and
    `centroid-1` is the column (x). The column names are not very descriptive, and later we
    will add the measurements of the rings, so we give every column a clearer name with
    `rename(columns={...})`, a dictionary of old name: new name:
    """)
    return


@app.cell
def _(nuclear_table):
    nuclear_table_renamed = nuclear_table.rename(
        columns={
            "label": "cell",
            "area": "nuclear_area",
            "centroid-0": "y",
            "centroid-1": "x",
            "eccentricity": "nuclear_eccentricity",
            "intensity_mean": "nuclear_perk",
        }
    )
    nuclear_table_renamed
    return (nuclear_table_renamed,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 2.1:** add one more property to the list `properties=(...)` in the cell that
    makes `nuclear_table`, for example `"perimeter"` (the length of the outline), and run it
    again. Which column appears? Do you have to change the cell with `rename`?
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
    ring_table = pd.DataFrame(
        regionprops_table(
            example_rings,
            intensity_image=example_perk_image,
            properties=("label", "area", "intensity_mean"),
        )
    ).rename(columns={"label": "cell", "area": "ring_area", "intensity_mean": "ring_perk"})

    example_table = nuclear_table_renamed.merge(ring_table, on="cell")
    example_table
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. All samples in one table

    The table above holds one sample. We repeat the steps for every sample with the loop from
    lecture 2, and the tables of the different samples are glued under each other. For every
    sample we add a column `sample` with its name: assigning one value to a new column,
    `table["sample"] = "10 min"`, fills the whole column with it. We collect the tables in a
    list, and `pd.concat(list, ignore_index=True)` stacks them into one table and numbers the
    rows 0, 1, 2, ... again.
    """)
    return


@app.cell
def _(
    data_folder,
    file_prefix,
    pd,
    regionprops_table,
    segmentation_folder,
    tifffile,
):
    sample_tables = []

    for sample_name, sample_prefix in file_prefix.items():
        # the pERK image and the label images that we saved in lecture 2
        sample_perk_image = tifffile.imread(data_folder / f"{sample_prefix}_w0001.tif")
        sample_nuclei = tifffile.imread(segmentation_folder / f"{sample_prefix}_nuclei.tif")
        sample_rings = tifffile.imread(segmentation_folder / f"{sample_prefix}_rings.tif")

        # the measurements of the nuclei and of the rings, as above
        sample_nuclear_table = pd.DataFrame(
            regionprops_table(
                sample_nuclei,
                intensity_image=sample_perk_image,
                properties=("label", "area", "centroid", "eccentricity", "intensity_mean"),
            )
        ).rename(
            columns={
                "label": "cell",
                "area": "nuclear_area",
                "centroid-0": "y",
                "centroid-1": "x",
                "eccentricity": "nuclear_eccentricity",
                "intensity_mean": "nuclear_perk",
            }
        )
        sample_ring_table = pd.DataFrame(
            regionprops_table(
                sample_rings,
                intensity_image=sample_perk_image,
                properties=("label", "area", "intensity_mean"),
            )
        ).rename(columns={"label": "cell", "area": "ring_area", "intensity_mean": "ring_perk"})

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
    `all_cells[mask]`. Masks can be combined with `&` ("and") and `|` ("or"); every condition
    needs its own parentheses.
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

    ### Grouping: one number per sample

    `all_cells.groupby("sample")` splits the table into one group per sample. After a
    `groupby` we pick the columns we want, and apply a calculation to every group: `.mean()`,
    `.median()`, `.std()` or `.size()` (the number of rows).
    """)
    return


@app.cell
def _(all_cells):
    print(all_cells.groupby("sample").size())
    all_cells.groupby("sample")[["nuclear_perk", "ring_perk", "perk_ratio"]].mean()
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

    ### Plotting the table

    We plot the mean and the standard deviation of the pERK over time. The bars are the
    standard deviation between the cells of a time point, not the uncertainty of the mean. The
    result of a `groupby` has the grouping column as its index, so `mean_perk.index` holds the
    minutes.
    """)
    return


@app.cell
def _(all_cells, plt):
    mean_perk = all_cells.groupby("minutes")[["nuclear_perk", "ring_perk"]].mean()
    std_perk = all_cells.groupby("minutes")[["nuclear_perk", "ring_perk"]].std()

    fig_time, ax_time = plt.subplots(figsize=(8, 6))
    ax_time.errorbar(
        mean_perk.index, mean_perk["nuclear_perk"], yerr=std_perk["nuclear_perk"],
        marker="o", capsize=3, label="nuclear",
    )
    ax_time.errorbar(
        mean_perk.index, mean_perk["ring_perk"], yerr=std_perk["ring_perk"],
        marker="o", capsize=3, label="cytoplasmic ring",
    )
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
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Exercise 5.1:** open the file `pERK_cells.csv` in the folder `cdb560-data` with Excel (or
    another spreadsheet program). Do you see the same columns? What happened to the missing
    values of the MEKi cells?
    """)
    return


if __name__ == "__main__":
    app.run()
