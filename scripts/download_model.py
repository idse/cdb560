"""Download the Cellpose model (about 1.2 GB) to ~/.cellpose/models (outside the repo)."""
import sys

# the model Cellpose uses by default
MODEL_NAME = "cpsam_v2"


def model_works(models):
    """True if Cellpose can open the downloaded model file."""
    try:
        models.CellposeModel(gpu=False, pretrained_model=MODEL_NAME)
        return True
    except Exception:
        return False


def main():
    from cellpose import models

    model_file = models.MODEL_DIR / MODEL_NAME
    if model_file.exists():
        print("The Cellpose model is already downloaded. Checking that it works...", flush=True)
    else:
        print("Downloading the Cellpose model (about 1.2 GB). "
              "This can take several minutes...", flush=True)
    models.cache_model_path(MODEL_NAME)  # downloads only if the file is missing

    if not model_works(models):
        # a damaged file (for example from an interrupted earlier download): start over once
        print("The model file could not be opened. Downloading it again...", flush=True)
        model_file.unlink(missing_ok=True)
        models.cache_model_path(MODEL_NAME)
        if not model_works(models):
            raise RuntimeError("the downloaded Cellpose model cannot be opened")

    size_gb = model_file.stat().st_size / 1e9
    print(f"The Cellpose model is ready ({size_gb:.1f} GB, saved in {models.MODEL_DIR}).")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("The Cellpose model download could not finish. Check your internet connection "
              "and run setup.sh again. If it still fails, ask a TA.", file=sys.stderr)
        print(f"Details for your TA: {error}", file=sys.stderr)
        sys.exit(1)
