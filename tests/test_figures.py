"""The figures of the paper and their data."""
import json
import shutil
import subprocess

import pytest

from nudmgp import figures, limits


def test_every_figure_has_its_data():
    assert len(figures.MODULES) == 15
    for name in figures.MODULES:
        doc = json.loads(limits.data_file(f"figures/{name}.json").read_text())
        assert doc["plotting_module"] == f"nudmgp.figures.{name}"
        if name != "figB1_plane_terms":                    # Fig. B.1 draws regions of the sky; it reads no numbers
            assert doc["objects"], name
        assert all(entry["description"] for entry in doc["objects"].values()), name


def test_data_read_back_as_arrays_and_tables():
    pd = pytest.importorskip("pandas")
    import numpy as np
    from nudmgp.figures import data
    sky = data.load("fig2_sky")["sky"]
    assert isinstance(sky["J_NFW"], np.ndarray) and sky["J_NFW"].shape == (12 * 64 ** 2,)
    assert any(isinstance(v, pd.DataFrame) for v in data.load("fig8_9_channels").values())


def test_unknown_figure_is_refused():
    with pytest.raises(ValueError):
        figures.make("fig99")


@pytest.mark.slow
def test_figures_are_those_of_the_repository(tmp_path):
    """Draws every figure again and compares it with the file in figures/.

    By default the test checks that every figure is drawn, with the width of the stored one and nearly its height.
    The details of a drawn figure depend on the versions of matplotlib, of LaTeX and its fonts, and of the program
    that turns the PDF into pixels, so two systems rarely give the same pixels. On the system that drew the figures
    of the paper they are the same: set the environment variable NUDMGP_EXACT_FIGURES=1 to require it."""
    matplotlib = pytest.importorskip("matplotlib")
    pytest.importorskip("pandas")
    Image = pytest.importorskip("PIL.Image")
    import numpy as np
    for tool in ("latex", "pdftoppm"):
        if shutil.which(tool) is None:
            pytest.skip(f"{tool} is not installed")
    import os
    import pathlib
    stored = pathlib.Path(__file__).resolve().parents[1] / "figures"
    matplotlib.use("Agg")
    figures.set_output_folder(tmp_path)
    figures.make_all()
    drawn = sorted(p.name for p in tmp_path.glob("*.pdf"))
    assert drawn == sorted(p.name for p in stored.glob("*.pdf"))
    exact = os.environ.get("NUDMGP_EXACT_FIGURES") == "1"
    for name in drawn:
        images = []
        for folder in (tmp_path, stored):
            subprocess.run(["pdftoppm", "-r", "100", "-png", "-singlefile", str(folder / name),
                            str(tmp_path / "page")], check=True)
            images.append(np.asarray(Image.open(tmp_path / "page.png").convert("L")))
        if exact:
            assert images[0].shape == images[1].shape and np.array_equal(images[0], images[1]), name
        else:
            assert images[0].shape[1] == images[1].shape[1], name
            assert abs(images[0].shape[0] - images[1].shape[0]) <= 0.01 * images[1].shape[0], name
