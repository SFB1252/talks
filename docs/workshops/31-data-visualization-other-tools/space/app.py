"""Hugging Face Space: sketch a figure, keep the script.

An esquisse-style builder for Workshop 31. You bring data — the bundled
examples or your own CSV — map the columns, choose an engine, and the server
draws the figure and hands back the code that reproduces it, in Python and in
ggplot2.

Three tabs, one argument:

- **Build** — the builder. Upload a file, map x/y/colour/facet, pick
  seaborn, plotnine or plotly. Figure on the left, script on the right.
- **Audit** — what the figure decided for you. The same estimate with the
  interval computed over rows and over subjects, side by side.
- **Scale** — the same mapping through Datashader, plus a spectrogram whose
  window you can widen.

Why this needs a server: it parses a file you bring, runs pandas, seaborn,
plotnine, plotly and Datashader, and returns a runnable script. A static page
can only ship figures that were already made.

Data: vowels::ohiovowels, languageR::lexdec, Workshop 30 prominence trials,
and a public-domain audio excerpt. Sources in ../data/README.md.
"""

from __future__ import annotations

import hashlib
import tempfile
import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import gradio as gr
from matplotlib.figure import Figure
from scipy import signal, stats

try:  # Only present on ZeroGPU Spaces; the app itself is CPU-only.
    import spaces

    @spaces.GPU(duration=1)
    def _zerogpu_startup_check():
        return True

except ImportError:  # local runs
    pass

try:
    import seaborn as sns

    HAVE_SEABORN = True
except Exception:  # pragma: no cover - degrade rather than fail at import
    HAVE_SEABORN = False

try:
    import plotnine as p9

    HAVE_PLOTNINE = True
except Exception:  # pragma: no cover
    HAVE_PLOTNINE = False

try:
    import plotly.express as px

    HAVE_PLOTLY = True
except Exception:  # pragma: no cover
    HAVE_PLOTLY = False

try:
    import datashader as ds
    import datashader.transfer_functions as tf

    HAVE_DATASHADER = True
except Exception:  # pragma: no cover
    HAVE_DATASHADER = False

try:
    import soundfile as sf

    AUDIO, SR = sf.read(Path(__file__).resolve().parent / "wonderland_excerpt.wav")
    if AUDIO.ndim > 1:
        AUDIO = AUDIO.mean(axis=1)
    HAVE_AUDIO = True
except Exception:  # pragma: no cover
    AUDIO, SR = np.zeros(1, dtype="float32"), 1
    HAVE_AUDIO = False

BLUE = "#005176"
CORAL = "#ea564f"
MUTED = "#547685"
INK = "#1a2b33"

HERE = Path(__file__).resolve().parent
EXAMPLES = {
    "lexdec · English lexical decision": "lexdec-rt.csv",
    "ohiovowels · Ohio vowel formants": "ohiovowels.csv",
    "prominence · workshop 30, simulated": "prominence_trials.csv",
}
NONE = "(none)"

# A good first mapping for each example; uploads fall back to the heuristics.
DEFAULTS = {
    "lexdec-rt.csv": {"x": "Frequency", "y": "RT_ms", "colour": "Class",
                      "audit_x": "Class", "unit": "Subject"},
    "ohiovowels.csv": {"x": "F2", "y": "F1", "colour": "speaker",
                       "audit_x": "speaker", "unit": "speaker"},
    "prominence_trials.csv": {"x": "condition", "y": "f0_peak",
                              "colour": NONE, "audit_x": "condition",
                              "unit": "speaker"},
}
TMP = Path(tempfile.mkdtemp(prefix="sketch-"))
PYPLOT_LOCK = threading.Lock()
_R_SAFE_IDENT = re.compile(r"^[A-Za-z.][A-Za-z0-9._]*$")


def _py_str(value: Any) -> str:
    return json.dumps(str(value))


def _r_sym(name: str) -> str:
    if _R_SAFE_IDENT.match(name):
        return name
    escaped = name.replace("\\", "\\\\").replace("`", "\\`")
    return f"`{escaped}`"

GEOMS = {
    "points": "points",
    "box": "box plot",
    "violin": "violin",
    "mean_ci": "mean ± 95% CI",
    "density": "density",
    "smooth": "points + fit",
}
ENGINES = ["seaborn", "plotnine", "plotly"]


# --------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------


def example_path(name: str) -> Path:
    return HERE / EXAMPLES[name]


def read_table(path: str | Path) -> pd.DataFrame:
    """Read a CSV/TSV/whitespace table, trying the fast C parser first."""
    path = Path(path)
    last: Exception | None = None
    if path.suffix.lower() == ".csv":
        try:
            df = pd.read_csv(path, nrows=200_000, on_bad_lines="skip")
            if df.shape[1] > 1:
                return df
        except Exception as exc:
            last = exc
    for sep in (None, ",", ";", "\t"):
        try:
            df = pd.read_csv(
                path,
                sep=sep,
                engine="python",
                nrows=200_000,
                on_bad_lines="skip",
            )
            if df.shape[1] > 0:
                return df
        except Exception as exc:  # try the next separator
            last = exc
    raise ValueError(f"Could not read {path.name}: {last}")


@functools.lru_cache(maxsize=8)
def _read_example_cached(path_str: str) -> pd.DataFrame:
    return read_table(Path(path_str))


def load_data(source: str, upload: str | None) -> tuple[pd.DataFrame, str]:
    """Return the active table and the file name the reader should cite."""
    if upload:
        path = Path(upload)
        return read_table(path), path.name
    path = example_path(source)
    return _read_example_cached(str(path)).copy(), path.name


def column_roles(df: pd.DataFrame) -> tuple[list[str], list[str]]:
    """Split columns into numeric and categorical, tolerating string numbers."""
    numeric, categorical = [], []
    for name in df.columns:
        s = df[name]
        if pd.api.types.is_numeric_dtype(s):
            numeric.append(name)
            continue
        converted = pd.to_numeric(s, errors="coerce")
        if converted.notna().mean() >= 0.95 and converted.nunique() > 2:
            numeric.append(name)
        else:
            categorical.append(name)
    return numeric, categorical


def guess_unit(df: pd.DataFrame) -> str | None:
    """Pick the column that looks like a sampling unit."""
    needles = ("subject", "speaker", "participant", "subj", "item", "file")
    lowered = {c.lower(): c for c in df.columns}
    for needle in needles:
        for low, original in lowered.items():
            if needle == low or low.startswith(needle):
                return original
    return None


@dataclass
class Spec:
    """Everything the renderers and the code writers need."""

    df: pd.DataFrame
    datafile: str
    x: str
    y: str
    colour: str | None = None
    facet: str | None = None
    geom: str = "points"
    engine: str = "seaborn"
    normalise: bool = False
    filter_col: str | None = None
    filter_values: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


class SpecError(ValueError):
    """A mapping that cannot be drawn, with a hint for the reader."""


# --------------------------------------------------------------------------
# preparing the data
# --------------------------------------------------------------------------


def apply_filter(df: pd.DataFrame, spec: Spec) -> pd.DataFrame:
    if spec.filter_col and spec.filter_values:
        keep = df[spec.filter_col].astype(str).isin([str(v) for v in spec.filter_values])
        df = df.loc[keep]
    return df


def prepare(source: str, upload: str | None, x: str, y: str, colour: str,
            facet: str, geom: str, engine: str, normalise: bool,
            filter_col: str, filter_values: list[str]) -> Spec:
    df, datafile = load_data(source, upload)
    if df.empty:
        raise SpecError("That file has no rows.")
    if not x or not y:
        raise SpecError("Choose a column for x and one for y.")
    for name in (x, y):
        if name not in df.columns:
            raise SpecError(f"Column `{name}` is not in this table.")

    colour = None if colour in (None, "", NONE) else colour
    facet = None if facet in (None, "", NONE) else facet
    filter_col = None if filter_col in (None, "", NONE) else filter_col
    spec = Spec(df=df, datafile=datafile, x=x, y=y, colour=colour, facet=facet,
                geom=geom, engine=engine, normalise=normalise,
                filter_col=filter_col,
                filter_values=[v for v in (filter_values or []) if v != ""])

    needed = [c for c in (x, y, colour, facet, filter_col) if c]
    spec.df = apply_filter(spec.df, spec).dropna(subset=needed).copy()
    if spec.df.empty:
        raise SpecError("No rows left after dropping missing values and the filter.")

    if spec.normalise:
        groups = spec.colour or spec.facet
        if not groups:
            raise SpecError("Normalising needs a grouping column: set colour or facet.")
        for name in {x, y}:
            if pd.api.types.is_numeric_dtype(spec.df[name]):
                spec.df[name] = spec.df.groupby(groups)[name].transform(
                    lambda s: (s - s.mean()) / s.std(ddof=1)
                )
        spec.notes.append(f"numeric axes z-scored within {groups}")

    spec.df = spec.df.sort_values(by=[c for c in (spec.colour, spec.facet) if c] or [x])
    return spec


def check_geom(spec: Spec) -> None:
    """Validate the mapping against the shape the geom needs."""
    numeric, _ = column_roles(spec.df)
    x_num, y_num = spec.x in numeric, spec.y in numeric
    if spec.geom in ("points", "smooth") and not (x_num and y_num):
        raise SpecError(
            f"{GEOMS[spec.geom]} needs two numeric columns. "
            f"`{spec.x}` or `{spec.y}` is categorical."
        )
    if spec.geom in ("box", "violin", "mean_ci") and not y_num:
        raise SpecError(f"{GEOMS[spec.geom]} needs a numeric y; `{spec.y}` is not.")
    if spec.geom == "density" and not x_num:
        raise SpecError(f"A density needs a numeric x; `{spec.x}` is not.")
    if spec.geom in ("box", "violin", "mean_ci") and spec.x == spec.y:
        raise SpecError("Use a categorical x and a numeric y for this geom.")


# --------------------------------------------------------------------------
# renderers
# --------------------------------------------------------------------------


def figure_title(spec: Spec) -> str:
    labels = {"points": "points", "box": "box plot", "violin": "violin",
              "mean_ci": "mean with 95% CI", "density": "density",
              "smooth": "points with a linear fit"}
    return f"{spec.y} by {spec.x} · {labels[spec.geom]}"


def render_seaborn(spec: Spec) -> Figure:
    if not HAVE_SEABORN:
        raise SpecError("seaborn is not installed on this server.")
    with PYPLOT_LOCK:
        sns.set_theme(style="whitegrid")
        kw: dict[str, Any] = {"data": spec.df, "height": 4.4, "aspect": 1.55}
        if spec.colour:
            kw["hue"] = spec.colour
        if spec.facet:
            kw["col"] = spec.facet

        if spec.geom == "points":
            grid = sns.relplot(x=spec.x, y=spec.y, kind="scatter", alpha=0.5,
                               linewidths=0, **kw)
        elif spec.geom == "smooth":
            grid = sns.lmplot(x=spec.x, y=spec.y, scatter_kws={"alpha": 0.35, "s": 14},
                              **kw)
        elif spec.geom in ("box", "violin", "mean_ci"):
            kind = {"box": "box", "violin": "violin", "mean_ci": "point"}[spec.geom]
            grid = sns.catplot(x=spec.x, y=spec.y, kind=kind, **kw)
        elif spec.geom == "density":
            grid = sns.displot(x=spec.x, kind="kde", fill=True, **kw)
        else:
            raise SpecError(f"Unknown geom {spec.geom!r}")

        y_label = "density" if spec.geom == "density" else spec.y
        grid.set_axis_labels(spec.x, y_label)
        grid.figure.suptitle(figure_title(spec), x=0.02, ha="left",
                             fontsize=12, fontweight="bold", color=BLUE)
        return grid.figure


def render_plotnine(spec: Spec) -> Figure:
    if not HAVE_PLOTNINE:
        raise SpecError("plotnine is not installed on this server.")

    aes: dict[str, str] = {"x": spec.x}
    if spec.geom != "density":
        aes["y"] = spec.y
    if spec.colour:
        aes["fill" if spec.geom in ("box", "violin", "density") else "colour"] = spec.colour

    plot = p9.ggplot(spec.df, p9.aes(**aes))
    if spec.geom == "points":
        plot = plot + p9.geom_point(alpha=0.5, size=1.4)
    elif spec.geom == "smooth":
        plot = (plot + p9.geom_point(alpha=0.35, size=1.2)
                     + p9.geom_smooth(method="lm", colour=INK))
    elif spec.geom == "box":
        plot = plot + (p9.geom_boxplot(alpha=0.85, outlier_size=0.8)
                       if spec.colour else
                       p9.geom_boxplot(fill=BLUE, alpha=0.6, outlier_size=0.8))
    elif spec.geom == "violin":
        plot = plot + (p9.geom_violin(alpha=0.75)
                       if spec.colour else
                       p9.geom_violin(fill=BLUE, alpha=0.6, colour="white"))
    elif spec.geom == "mean_ci":
        plot = plot + p9.stat_summary(fun_data="mean_cl_boot", geom="pointrange",
                                      size=0.9)
    elif spec.geom == "density":
        plot = plot + (p9.geom_density(alpha=0.45)
                       if spec.colour else
                       p9.geom_density(fill=BLUE, alpha=0.45))
    else:
        raise SpecError(f"Unknown geom {spec.geom!r}")

    y_label = "density" if spec.geom == "density" else spec.y
    plot = plot + p9.labs(x=spec.x, y=y_label, title=figure_title(spec))
    if spec.facet:
        plot = plot + p9.facet_wrap(spec.facet)
    plot = plot + p9.theme_minimal(base_size=11)

    with PYPLOT_LOCK:
        fig = plot.draw(show=False)
        if fig is None:  # older plotnine
            fig = plt.gcf()
        return fig


def render_plotly(spec: Spec) -> Any:
    if not HAVE_PLOTLY:
        raise SpecError("plotly is not installed on this server.")
    base: dict[str, Any] = {"data_frame": spec.df, "template": "simple_white"}
    if spec.colour:
        base["color"] = spec.colour
    if spec.facet:
        base["facet_col"] = spec.facet

    if spec.geom == "points":
        fig = px.scatter(x=spec.x, y=spec.y, opacity=0.5, **base)
    elif spec.geom == "smooth":
        fig = px.scatter(x=spec.x, y=spec.y, opacity=0.4, trendline="ols",
                         trendline_color_override=INK, **base)
    elif spec.geom == "box":
        fig = px.box(x=spec.x, y=spec.y, points="outliers", **base)
    elif spec.geom == "violin":
        fig = px.violin(x=spec.x, y=spec.y, box=True, points=False, **base)
    elif spec.geom == "density":
        # plotly has no 1-D KDE; a density-scaled histogram is the equivalent.
        fig = px.histogram(x=spec.x, histnorm="probability density", nbins=50,
                           **base)
    elif spec.geom == "mean_ci":
        keys = list(dict.fromkeys(
            [spec.x] + [c for c in (spec.colour, spec.facet) if c]))
        agg = (spec.df.groupby(keys, dropna=False)[spec.y]
               .agg(["mean", "sem", "size"]).reset_index())
        dof = agg["size"].sub(1).clip(lower=1)
        agg["half"] = stats.t.ppf(0.975, dof) * agg["sem"].fillna(0)
        fig = px.scatter(agg, x=spec.x, y="mean", error_y="half",
                         template="simple_white",
                         **{k: v for k, v in (("color", spec.colour),
                                              ("facet_col", spec.facet)) if v})
    else:
        raise SpecError(f"Unknown geom {spec.geom!r}")

    fig.update_layout(title={"text": figure_title(spec), "x": 0.02,
                             "xanchor": "left", "font": {"color": BLUE,
                                                          "size": 14}},
                      margin={"l": 60, "r": 20, "t": 60, "b": 50})
    return fig


def render(spec: Spec) -> Any:
    return {"seaborn": render_seaborn,
            "plotnine": render_plotnine,
            "plotly": render_plotly}[spec.engine](spec)


# --------------------------------------------------------------------------
# the script, written to match the figure
# --------------------------------------------------------------------------


def _filter_py(spec: Spec) -> list[str]:
    if not (spec.filter_col and spec.filter_values):
        return []
    vals = ", ".join(_py_str(v) for v in spec.filter_values)
    return [f"df = df[df[{_py_str(spec.filter_col)}].astype(str).isin([{vals}])]"]


def _normalise_py(spec: Spec) -> list[str]:
    if not spec.normalise:
        return []
    groups = spec.colour or spec.facet
    axes = ", ".join(_py_str(c) for c in dict.fromkeys((spec.x, spec.y)))
    return [
        f"# z-score each numeric axis within {groups}",
        f"for axis in [{axes}]:",
        f"    df[axis] = df.groupby({_py_str(groups)})[axis].transform(",
        "        lambda s: (s - s.mean()) / s.std(ddof=1)",
        "    )",
    ]


def _filter_r(spec: Spec) -> list[str]:
    if not (spec.filter_col and spec.filter_values):
        return []
    vals = ", ".join(_py_str(v) for v in spec.filter_values)
    return [f"df <- df[df[[{_py_str(spec.filter_col)}]] %in% c({vals}), ]"]


def _normalise_r(spec: Spec) -> list[str]:
    if not spec.normalise:
        return []
    groups = spec.colour or spec.facet
    axes = ", ".join(_py_str(c) for c in dict.fromkeys((spec.x, spec.y)))
    return [
        f"for (axis in c({axes})) {{",
        f"  df[[axis]] <- ave(df[[axis]], df[[{_py_str(groups)}]],",
        "                   FUN = function(s) (s - mean(s)) / sd(s))",
        "}",
    ]


def _header(spec: Spec, imports: list[str]) -> list[str]:
    return [
        "# Figure and code from the Workshop 31 Space (sketch it, keep the script).",
        "# Libraries' defaults are the tool's, not yours -- check the interval.",
        *imports,
        "",
        f"df = pd.read_csv({_py_str(spec.datafile)})",
        *_filter_py(spec),
        *_normalise_py(spec),
    ]


def code_seaborn(spec: Spec) -> str:
    parts = ["data=df", f"x={_py_str(spec.x)}"]
    if spec.geom != "density":
        parts.append(f"y={_py_str(spec.y)}")
    if spec.colour:
        parts.append(f"hue={_py_str(spec.colour)}")
    if spec.facet:
        parts.append(f"col={_py_str(spec.facet)}")

    note: list[str] = []
    if spec.geom == "points":
        parts += ['kind="scatter"', "alpha=0.5", "linewidths=0", "height=4.4",
                  "aspect=1.55"]
        call = "sns.relplot"
    elif spec.geom == "smooth":
        parts += ['scatter_kws={"alpha": 0.35, "s": 14}', "height=4.4",
                  "aspect=1.55"]
        call = "sns.lmplot"
    elif spec.geom in ("box", "violin", "mean_ci"):
        kind = {"box": "box", "violin": "violin", "mean_ci": "point"}[spec.geom]
        parts += [f'kind="{kind}"', "height=4.4", "aspect=1.55"]
        call = "sns.catplot"
        if spec.geom == "mean_ci":
            note = ["# kind='point' bootstraps the CI over rows, not over subjects"]
    else:
        parts += ['kind="kde"', "fill=True", "height=4.4", "aspect=1.55"]
        call = "sns.displot"

    y_label = "density" if spec.geom == "density" else spec.y
    body = ",\n    ".join(parts)
    lines = [
        *_header(spec, ["import pandas as pd", "import seaborn as sns",
                        "import matplotlib.pyplot as plt", "",
                        'sns.set_theme(style="whitegrid")']),
        "",
        *note,
        f"g = {call}(",
        f"    {body},",
        ")",
        f"g.set_axis_labels({_py_str(spec.x)}, {_py_str(y_label)})",
        f"g.figure.suptitle({_py_str(figure_title(spec))}, x=0.02, ha=\"left\")",
        'g.figure.savefig("figure.png", dpi=300, bbox_inches="tight")',
    ]
    return "\n".join(lines)


def code_plotnine(spec: Spec) -> str:
    aes = [f"x={_py_str(spec.x)}"]
    if spec.geom != "density":
        aes.append(f"y={_py_str(spec.y)}")
    if spec.colour:
        key = "fill" if spec.geom in ("box", "violin", "density") else "colour"
        aes.append(f"{key}={_py_str(spec.colour)}")
    aes_src = ", ".join(aes)

    layer = {
        "points": "    + geom_point(alpha=0.5, size=1.4)",
        "smooth": ("    + geom_point(alpha=0.35, size=1.2)\n"
                   '    + geom_smooth(method="lm", colour="' + INK + '")'),
        "box": "    + geom_boxplot(alpha=0.85, outlier_size=0.8)",
        "violin": '    + geom_violin(alpha=0.75)',
        "mean_ci": ('    + stat_summary(fun_data="mean_cl_boot", '
                    'geom="pointrange")\n'
                    "    # mean_cl_boot resamples rows, not subjects"),
        "density": "    + geom_density()",
    }[spec.geom]
    if spec.geom == "box" and not spec.colour:
        layer = (f'    + geom_boxplot(fill="{BLUE}", alpha=0.6, '
                 "outlier_size=0.8)")
    if spec.geom == "violin" and not spec.colour:
        layer = f'    + geom_violin(fill="{BLUE}", alpha=0.6, colour="white")'
    if spec.geom == "density":
        layer = ("    + geom_density(alpha=0.45)" if spec.colour
                 else f'    + geom_density(fill="{BLUE}", alpha=0.45)')

    y_label = "density" if spec.geom == "density" else spec.y
    facet = f"\n    + facet_wrap({_py_str(spec.facet)})" if spec.facet else ""
    lines = [
        *_header(spec, ["from plotnine import *"]),
        "",
        "plot = (",
        f"    ggplot(df, aes({aes_src}))",
        layer,
        f"    + labs(x={_py_str(spec.x)}, y={_py_str(y_label)}, title={_py_str(figure_title(spec))})",
        "    + theme_minimal()" + facet,
        ")",
        "",
        'plot.save("figure.png", width=7, height=4.4, dpi=300)',
    ]
    return "\n".join(lines)


def code_plotly(spec: Spec) -> str:
    parts = ["df", f'x="{spec.x}"', f'y="{spec.y}"']
    if spec.colour:
        parts.append(f'color="{spec.colour}"')
    if spec.facet:
        parts.append(f'facet_col="{spec.facet}"')
    parts.append('template="simple_white"')

    if spec.geom == "points":
        parts.append("opacity=0.5")
        call = "px.scatter"
    elif spec.geom == "smooth":
        parts += ['opacity=0.4', 'trendline="ols"',
                  f'trendline_color_override="{INK}"']
        call = "px.scatter"
    elif spec.geom == "box":
        parts.append('points="outliers"')
        call = "px.box"
    elif spec.geom == "violin":
        parts += ["box=True", "points=False"]
        call = "px.violin"
    elif spec.geom == "density":
        parts += ['histnorm="probability density"', "nbins=50"]
        call = "px.histogram"
    else:  # mean_ci: aggregate first, then plot the interval
        keys = list(dict.fromkeys(
            [spec.x] + [c for c in (spec.colour, spec.facet) if c]))
        key_src = ", ".join(f'"{k}"' for k in keys)
        call = "px.scatter"
        parts = ["agg", f'x="{spec.x}"', 'y="mean"', 'error_y="half"',
                 'template="simple_white"']
        if spec.colour:
            parts.append(f'color="{spec.colour}"')
        if spec.facet:
            parts.append(f'facet_col="{spec.facet}"')
        body = ",\n    ".join(parts)
        return "\n".join([
            *_header(spec, ["from scipy import stats", "import plotly.express as px"]),
            "",
            "# plotly has no mean-with-CI geom: aggregate, then draw the interval",
            f"keys = [{key_src}]",
            'agg = df.groupby(keys, dropna=False)["' + spec.y + '"]'
            '.agg(["mean", "sem", "size"]).reset_index()',
            'agg["half"] = stats.t.ppf(0.975, agg["size"].sub(1).clip(lower=1))'
            ' * agg["sem"]',
            "",
            f"fig = {call}(",
            f"    {body},",
            ")",
            'fig.write_html("figure.html")',
        ])

    body = ",\n    ".join(parts)
    return "\n".join([
        *_header(spec, ["import plotly.express as px"]),
        "",
        f"fig = {call}(",
        f"    {body},",
        ")",
        'fig.write_html("figure.html")   # or fig.write_image("figure.png")',
    ])


def code_r(spec: Spec) -> str:
    """The same figure in ggplot2, so the grammar travels with the reader."""
    aes = [f"x = {_r_sym(spec.x)}"]
    if spec.geom != "density":
        aes.append(f"y = {_r_sym(spec.y)}")
    if spec.colour:
        key = "fill" if spec.geom in ("box", "violin", "density") else "colour"
        aes.append(f"{key} = {_r_sym(spec.colour)}")
    aes_src = ", ".join(aes)

    density_layer = (
        "  geom_density(alpha = 0.45) +"
        if spec.colour
        else f'  geom_density(fill = "{BLUE}", alpha = 0.45) +'
    )
    layer = {
        "points": "  geom_point(alpha = 0.5) +",
        "smooth": '  geom_point(alpha = 0.35) +\n  geom_smooth(method = "lm") +',
        "box": "  geom_boxplot() +",
        "violin": "  geom_violin() +",
        "mean_ci": '  stat_summary(fun.data = mean_cl_boot, geom = "pointrange") +',
        "density": density_layer,
    }[spec.geom]
    facet = f"\n  facet_wrap(~ {_r_sym(spec.facet)}) +" if spec.facet else ""
    y_label = "density" if spec.geom == "density" else spec.y

    lines = [
        "# The same figure in ggplot2: the grammar travels, the defaults do not.",
        "library(ggplot2)",
        "",
        f"df <- read.csv({_py_str(spec.datafile)})",
        *_filter_r(spec),
        *_normalise_r(spec),
        "",
        f"p <- ggplot(df, aes({aes_src})) +",
        layer + facet,
        f"  labs(x = {_py_str(spec.x)}, y = {_py_str(y_label)}, title = {_py_str(figure_title(spec))}) +"
        "\n  theme_minimal()",
        "",
        'ggsave("figure.png", p, width = 7, height = 4.4, dpi = 300)',
    ]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# handlers
# --------------------------------------------------------------------------


def _save(text: str, suffix: str) -> str:
    digest = hashlib.md5(text.encode("utf-8")).hexdigest()[:10]
    path = TMP / f"figure-{digest}{suffix}"
    path.write_text(text, encoding="utf-8")
    return str(path)


def _save_data(spec: Spec) -> str:
    digest = hashlib.md5(
        pd.util.hash_pandas_object(spec.df, index=True).values.tobytes()
    ).hexdigest()[:10]
    path = TMP / f"data-{digest}.csv"
    spec.df.to_csv(path, index=False)
    return str(path)


def build_status(spec: Spec) -> str:
    bits = [f"**{len(spec.df):,} rows** plotted from `{spec.datafile}`."]
    if spec.colour:
        bits.append(f"Colour: `{spec.colour}`.")
    if spec.facet:
        bits.append(f"Facets: `{spec.facet}`.")
    if spec.filter_col and spec.filter_values:
        bits.append(f"Filter: `{spec.filter_col}` in {spec.filter_values}.")
    if spec.notes:
        bits.append("Normalisation: " + "; ".join(spec.notes) + ".")
    if spec.geom == "mean_ci":
        bits.append(
            "**The error bars are the tool's choice.** seaborn and plotnine "
            "bootstrap over rows; open **Audit** to see the same estimate with "
            "the interval over subjects."
        )
    if spec.engine == "plotly" and spec.geom == "density":
        bits.append("plotly has no 1-D KDE, so this is a density-scaled histogram.")
    return "\n\n".join(bits)


def build(source: str, upload: str | None, x: str, y: str, colour: str,
          facet: str, geom: str, engine: str, normalise: bool,
          filter_col: str, filter_values: list[str]):
    try:
        spec = prepare(source, upload, x, y, colour, facet, geom, engine,
                       normalise, filter_col, filter_values)
        check_geom(spec)
        figure = render(spec)
        py = {"seaborn": code_seaborn, "plotnine": code_plotnine,
              "plotly": code_plotly}[engine](spec)
        r = code_r(spec)
        return (figure, py, r, _save(py, ".py"), _save(r, ".R"),
                _save_data(spec), build_status(spec))
    except SpecError as exc:
        return None, "", "", None, None, None, f"**Not yet.** {exc}"
    except Exception:
        detail = traceback.format_exc(limit=4)
        return (None, "", "", None, None, None,
                f"**The engine failed on this mapping.**\n\n```\n{detail}\n```")


def _two_intervals(df: pd.DataFrame, x: str, y: str, unit: str) -> pd.DataFrame:
    rows = []
    for level in pd.Series(df[x].astype(str)).dropna().unique():
        part = df[df[x].astype(str) == level]
        values = part[y].astype(float)
        n = len(values)
        if n < 2:
            continue
        half_rows = stats.t.ppf(0.975, n - 1) * values.std(ddof=1) / np.sqrt(n)
        per_unit = part.groupby(unit)[y].mean().astype(float).dropna()
        k = len(per_unit)
        if k < 2:
            half_units = np.nan
        else:
            half_units = (stats.t.ppf(0.975, k - 1) * per_unit.std(ddof=1)
                          / np.sqrt(k))
        rows.append({
            "level": str(level),
            "mean": float(values.mean()),
            "ci_rows": float(half_rows),
            "ci_units": float(half_units),
            "n_rows": n,
            "n_units": k,
        })
    return pd.DataFrame(rows)


def audit(source: str, upload: str | None, x: str, y: str, unit: str):
    try:
        df, name = load_data(source, upload)
        if not x or not y:
            raise SpecError("Choose a categorical x, a numeric y and a unit column.")
        if not unit:
            unit = guess_unit(df) or ""
        if not unit:
            raise SpecError(
                "No sampling unit found. Pick the column that identifies "
                "subjects, speakers or items."
            )
        for name_ in (x, y, unit):
            if name_ not in df.columns:
                raise SpecError(f"Column `{name_}` is not in this table.")
        if x == unit:
            raise SpecError("The unit column and x are the same; pick another unit.")
        data = df.dropna(subset=[x, y, unit])
        if data[x].nunique() > 12:
            raise SpecError(
                f"`{x}` has {data[x].nunique()} levels. For this table pick a "
                "categorical column with a handful of levels."
            )
        table = _two_intervals(data, x, y, unit)
        if table.empty:
            raise SpecError("Not enough rows per level to compute an interval.")

        levels = list(table["level"])
        pos = np.arange(len(levels))
        fig = Figure(figsize=(7.6, 4.4), dpi=130)
        ax = fig.subplots()
        ax.errorbar(pos - 0.11, table["mean"], yerr=table["ci_rows"],
                    fmt="o", color=BLUE, ecolor=BLUE, elinewidth=2, capsize=4,
                    markersize=7, label="95% CI over rows (trials)")
        ax.errorbar(pos + 0.11, table["mean"], yerr=table["ci_units"],
                    fmt="o", mfc="white", color=CORAL, ecolor=CORAL,
                    elinewidth=2, capsize=4, markersize=7,
                    label="95% CI over " + unit.lower() + "s")
        rng = np.random.default_rng(7)
        for level, p in zip(levels, pos):
            per_unit = data[data[x].astype(str) == level].groupby(unit)[y].mean()
            jitter = rng.uniform(-0.05, 0.05, len(per_unit))
            ax.scatter(p + jitter, per_unit, s=14, color=MUTED, alpha=0.55,
                       linewidths=0, zorder=0)
        ax.set_xticks(pos, levels)
        ax.set_xlabel(x)
        ax.set_ylabel(y)
        ax.set_title("Same estimate, two intervals", loc="left", pad=12,
                     fontweight="bold", color=BLUE)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e8e8e8")
        ax.set_axisbelow(True)
        ax.legend(frameon=False, fontsize=9, loc="upper center",
                  bbox_to_anchor=(0.5, -0.14), ncol=2)
        fig.tight_layout()

        ratio = (table["ci_units"] / table["ci_rows"]).mean()
        gap = table.assign(gap=table["ci_units"] - table["ci_rows"]).sort_values("gap").iloc[-1]
        verdict = (
            f"Grey dots are one mean per {unit.lower()}. The interval over "
            f"**{unit.lower()}s** is about **{ratio:.1f}× wider** than the "
            f"interval over rows. For `{gap['level']}`: ±{gap['ci_rows']:.1f} "
            f"over {int(gap['n_rows'])} trials, ±{gap['ci_units']:.1f} over "
            f"{int(gap['n_units'])} {unit.lower()}s. Both are computed "
            "correctly. Only the second answers *how much would this shift for "
            f"new {unit.lower()}s?*"
        )
        snippet = "\n".join([
            "# The tool's default: resample rows",
            f'sns.pointplot(data=df, x="{x}", y="{y}", errorbar=("ci", 95))',
            "",
            "# The version a reader is asking for: resample the sampling unit",
            f'means = df.groupby(["{unit}", "{x}"], as_index=False)["{y}"].mean()',
            f'sns.pointplot(data=means, x="{x}", y="{y}", errorbar=("ci", 95))',
        ])
        shown = table.copy()
        for c in ("mean", "ci_rows", "ci_units"):
            shown[c] = shown[c].round(1)
        return (fig, shown, f"### What the interval is over\n\n{verdict}",
                snippet)
    except SpecError as exc:
        return None, pd.DataFrame(), f"**Not yet.** {exc}", ""
    except Exception:
        detail = traceback.format_exc(limit=4)
        return None, pd.DataFrame(), f"**Audit failed.**\n\n```\n{detail}\n```", ""


def datashade_view(source: str, upload: str | None, x: str, y: str,
                   resolution: float):
    try:
        df, name = load_data(source, upload)
        numeric, _ = column_roles(df)
        if x not in numeric or y not in numeric:
            raise SpecError(
                f"Datashader needs two numeric columns; `{x}` or `{y}` is not."
            )
        data = df.dropna(subset=[x, y])
        if data.empty:
            raise SpecError("No rows left after dropping missing values.")
        width = int(resolution)
        height = int(width * 0.62)
        xmin, xmax = float(data[x].min()), float(data[x].max())
        ymin, ymax = float(data[y].min()), float(data[y].max())
        if xmax <= xmin:
            xmax = xmin + 1
        if ymax <= ymin:
            ymax = ymin + 1

        if HAVE_DATASHADER:
            canvas = ds.Canvas(plot_width=width, plot_height=height,
                               x_range=(xmin, xmax), y_range=(ymin, ymax))
            agg = canvas.points(data, x, y, ds.count())
            image = tf.shade(agg, cmap=["#ffffff", BLUE], how="eq_hist")
            image = tf.set_background(image, "white")
            raster = image.to_pil()
        else:
            raise SpecError("Datashader is not installed on this server.")

        fig = Figure(figsize=(7.8, 4.6), dpi=130)
        ax = fig.subplots()
        ax.imshow(raster, extent=(xmin, xmax, ymin, ymax), origin="upper",
                  aspect="auto")
        ax.set_xlabel(x)
        ax.set_ylabel(y)
        ax.set_title(f"{len(data):,} points into {width} × {height} pixels",
                     loc="left", fontweight="bold", color=BLUE)
        fig.tight_layout()

        table = pd.DataFrame([
            ["rows", f"{len(data):,}"],
            ["pixels", f"{width * height:,}"],
            ["rows per pixel", f"{len(data) / (width * height):.2f}"],
        ], columns=["metric", "value"])
        note = (f"At {width} pixels wide, {len(data) / (width * height):.2f} rows "
                "share the average pixel. Fewer pixels hide structure; more "
                "pixels redraw single points and lose the density.")
        if len(data) < 50_000:
            note += (f" With only {len(data):,} rows this table does not need a "
                     "raster yet; the point is the trade-off, not the size.")
        return fig, table, note
    except SpecError as exc:
        return None, pd.DataFrame(), f"**Not yet.** {exc}"
    except Exception:
        detail = traceback.format_exc(limit=4)
        return None, pd.DataFrame(), f"**Rendering failed.**\n\n```\n{detail}\n```"


def spectrogram_view(window: int):
    if not HAVE_AUDIO:
        return None, pd.DataFrame(), "**No audio file on this server.**"
    window = int(window)
    freqs, times, mag = signal.spectrogram(
        AUDIO, fs=SR, window="hann", nperseg=window,
        noverlap=int(window * 0.75), mode="magnitude",
    )
    db = 20 * np.log10(mag + 1e-10)
    keep = freqs <= 5000

    fig = Figure(figsize=(7.8, 3.8), dpi=130)
    ax = fig.subplots()
    mesh = ax.pcolormesh(times, freqs[keep] / 1000, db[keep, :], shading="auto",
                         cmap="magma", vmin=np.percentile(db[keep, :], 5),
                         vmax=np.percentile(db[keep, :], 99.5))
    ax.set_xlabel("time (s)")
    ax.set_ylabel("frequency (kHz)")
    ax.set_title(f"{window}-sample window: {SR / window:.0f} Hz wide, "
                 f"{1000 * window * 0.25 / SR:.1f} ms long",
                 loc="left", fontweight="bold", color=BLUE)
    fig.colorbar(mesh, ax=ax, label="dB", pad=0.01)
    fig.tight_layout()

    table = pd.DataFrame([
        ["window", f"{window} samples"],
        ["frequency step", f"{SR / window:.1f} Hz"],
        ["time step", f"{1000 * window * 0.25 / SR:.1f} ms"],
    ], columns=["metric", "value"])
    return fig, table, "A short window keeps time sharp and smears frequency; a long window does the opposite. Neither is wrong; one is wrong for your claim."


# --------------------------------------------------------------------------
# column discovery and the interface
# --------------------------------------------------------------------------


def refresh_columns(source: str, upload: str | None):
    df, datafile = load_data(source, upload)
    numeric, categorical = column_roles(df)
    all_columns = list(df.columns)
    cat_choices = [NONE] + categorical
    hints = DEFAULTS.get(datafile, {})

    def pick(key: str, pool: list[str], fallback: str) -> str:
        value = hints.get(key)
        return value if value in pool or value == NONE else fallback

    x_default = pick("x", numeric + categorical,
                     (categorical or numeric or all_columns)[0])
    y_default = pick("y", numeric + categorical,
                     (numeric or all_columns)[0])
    colour_default = pick("colour", cat_choices,
                          categorical[0] if categorical else NONE)
    audit_x = pick("audit_x", numeric + categorical,
                   categorical[0] if categorical else x_default)
    audit_y = pick("audit_y", numeric, (numeric or all_columns)[0])
    unit_default = pick("unit", all_columns,
                        guess_unit(df) or all_columns[0])

    return (
        gr.Dropdown(choices=numeric + categorical, value=x_default, label="x"),
        gr.Dropdown(choices=numeric + categorical, value=y_default, label="y"),
        gr.Dropdown(choices=cat_choices, value=colour_default, label="colour"),
        gr.Dropdown(choices=cat_choices, value=NONE, label="facet"),
        gr.Dropdown(choices=cat_choices, value=NONE, label="keep only"),
        gr.Dropdown(choices=[], value=[], label="values", multiselect=True),
        gr.Dropdown(choices=numeric + categorical, value=audit_x,
                    label="x (categorical)"),
        gr.Dropdown(choices=numeric + categorical, value=audit_y,
                    label="y (numeric)"),
        gr.Dropdown(choices=all_columns, value=unit_default,
                    label="unit (subject / speaker / item)"),
        gr.Dropdown(choices=numeric + categorical, value=x_default,
                    label="x (numeric)"),
        gr.Dropdown(choices=numeric + categorical, value=y_default,
                    label="y (numeric)"),
    )


def refresh_filter_values(source: str, upload: str | None, filter_col: str):
    if filter_col in (None, "", NONE):
        return gr.Dropdown(choices=[], value=[], multiselect=True, label="values")
    df, _ = load_data(source, upload)
    if filter_col not in df.columns:
        return gr.Dropdown(choices=[], value=[], multiselect=True, label="values")
    values = sorted(df[filter_col].dropna().astype(str).unique())[:200]
    return gr.Dropdown(choices=values, value=values[:2], multiselect=True,
                       label="values")


with gr.Blocks(title="Sketch a figure, keep the script") as demo:
    gr.Markdown(
        """
        # Sketch a figure, keep the script

        An **esquisse** for this workshop: point at a table, map the columns,
        pick an engine. The server draws the figure and writes the code that
        reproduces it — in Python for the engine you chose, and in **ggplot2**
        for the reader who will rebuild it.

        A slider demo does not need a server. This does: it reads a file you
        bring, runs pandas, seaborn, plotnine, plotly and Datashader, and hands
        back a script, the data it plotted, and an audit of what the tool
        decided for you.

        **Try:** choose `lexdec`, set x = `Class`, y = `RT_ms`, geom =
        *mean ± 95% CI*, then open **Audit**. The estimate does not move; the
        interval does.
        """
    )

    with gr.Tabs():
        with gr.Tab("Build"):
            with gr.Row():
                source = gr.Dropdown(list(EXAMPLES), value=list(EXAMPLES)[0],
                                     label="dataset", scale=2)
                upload = gr.File(label="or upload a CSV / TSV", scale=2,
                                 file_types=[".csv", ".tsv", ".txt"],
                                 type="filepath")
                engine = gr.Radio(ENGINES, value="seaborn", label="engine")
                geom = gr.Radio(list(GEOMS), value="points", label="geom")

            with gr.Row():
                x = gr.Dropdown(choices=[], label="x")
                y = gr.Dropdown(choices=[], label="y")
                colour = gr.Dropdown(choices=[NONE], value=NONE, label="colour")
                facet = gr.Dropdown(choices=[NONE], value=NONE, label="facet")
                normalise = gr.Checkbox(
                    value=False,
                    label="z-score the axes within the colour/facet group",
                    info="Lobanov normalisation when the groups are speakers",
                )

            with gr.Row():
                filter_col = gr.Dropdown(choices=[NONE], value=NONE,
                                         label="keep only rows where")
                filter_values = gr.Dropdown(choices=[], value=[],
                                            label="values", multiselect=True)

            with gr.Row():
                with gr.Column(scale=3):
                    plot = gr.Plot(label=None, show_label=False)
                    status = gr.Markdown()
                with gr.Column(scale=2):
                    with gr.Tabs():
                        with gr.Tab("Python"):
                            python_code_box = gr.Code(language="python", label=None,
                                              show_label=False, lines=22)
                        with gr.Tab("ggplot2"):
                            r_code_box = gr.Code(language="r", label=None,
                                             show_label=False, lines=22)
                    with gr.Row():
                        dl_py = gr.DownloadButton("Download .py", value=None)
                        dl_r = gr.DownloadButton("Download .R", value=None)
                        dl_csv = gr.DownloadButton("Download the plotted rows",
                                                   value=None)
                    draw = gr.Button("Draw", variant="primary")

        with gr.Tab("Audit") as audit_tab:
            gr.Markdown(
                """
                ### What the interval is over

                The same group means, twice: an interval computed over **rows**
                (trials) and one computed over the **sampling unit** (subjects,
                speakers, items). Tools default to rows because rows are what
                they can see. Readers ask about units.
                """
            )
            with gr.Row():
                audit_x = gr.Dropdown(choices=[], label="x (categorical)")
                audit_y = gr.Dropdown(choices=[], label="y (numeric)")
                audit_unit = gr.Dropdown(choices=[], label="unit")
                audit_button = gr.Button("Audit", variant="primary")
            with gr.Row():
                with gr.Column(scale=3):
                    audit_fig = gr.Plot(show_label=False)
                    audit_md = gr.Markdown()
                with gr.Column(scale=2):
                    audit_table = gr.Dataframe(label="Intervals", wrap=True)
                    audit_code = gr.Code(language="python", label="the fix",
                                         lines=8)

        with gr.Tab("Scale") as scale_tab:
            gr.Markdown(
                """
                ### When the table outgrows the marks

                The same two columns through Datashader: every row is counted
                into a pixel, and the pixel is coloured by the count. Move the
                raster width and watch structure appear and vanish. Below, a
                spectrogram whose window trades time against frequency.
                """
            )
            with gr.Row():
                scale_x = gr.Dropdown(choices=[], label="x (numeric)")
                scale_y = gr.Dropdown(choices=[], label="y (numeric)")
                resolution = gr.Slider(160, 1200, value=400, step=80,
                                       label="raster width (pixels)")
                scale_button = gr.Button("Rasterise", variant="primary")
            with gr.Row():
                with gr.Column(scale=3):
                    scale_fig = gr.Plot(show_label=False)
                    scale_md = gr.Markdown()
                with gr.Column(scale=2):
                    scale_table = gr.Dataframe(label="Rendering", wrap=True)

            gr.Markdown("### A spectrogram")
            with gr.Row():
                window = gr.Radio([128, 256, 512, 1024, 2048], value=256,
                                  label="window length (samples)")
                spec_button = gr.Button("Redraw the spectrogram")
            with gr.Row():
                with gr.Column(scale=3):
                    spec_fig = gr.Plot(show_label=False)
                    spec_md = gr.Markdown()
                with gr.Column(scale=2):
                    spec_table = gr.Dataframe(label="Resolution", wrap=True)

    data_inputs = [source, upload]
    data_outputs = [x, y, colour, facet, filter_col, filter_values, audit_x,
                    audit_y, audit_unit, scale_x, scale_y]
    build_inputs = [source, upload, x, y, colour, facet, geom, engine,
                    normalise, filter_col, filter_values]
    build_outputs = [plot, python_code_box, r_code_box, dl_py, dl_r, dl_csv, status]
    audit_inputs = [source, upload, audit_x, audit_y, audit_unit]
    audit_outputs = [audit_fig, audit_table, audit_md, audit_code]
    scale_inputs = [source, upload, scale_x, scale_y, resolution]
    scale_outputs = [scale_fig, scale_table, scale_md]
    spec_outputs = [spec_fig, spec_table, spec_md]

    def wire_data(trigger) -> None:
        (trigger.change(refresh_columns, data_inputs, data_outputs,
                        concurrency_limit=1)
         .then(build, build_inputs, build_outputs, concurrency_limit=1)
         .then(audit, audit_inputs, audit_outputs, concurrency_limit=1)
         .then(datashade_view, scale_inputs, scale_outputs, concurrency_limit=1)
         .then(spectrogram_view, [window], spec_outputs, concurrency_limit=1))

    wire_data(source)
    wire_data(upload)

    for control in (x, y, colour, facet, geom, engine, normalise):
        control.change(build, build_inputs, build_outputs, concurrency_limit=1)

    filter_col.change(refresh_filter_values, data_inputs + [filter_col],
                      [filter_values], concurrency_limit=1
                      ).then(build, build_inputs, build_outputs,
                             concurrency_limit=1)

    filter_values.change(build, build_inputs, build_outputs, concurrency_limit=1)
    draw.click(build, build_inputs, build_outputs, concurrency_limit=1,
               api_name="build")

    for control in (audit_x, audit_y, audit_unit):
        control.change(audit, audit_inputs, audit_outputs, concurrency_limit=1)
    audit_button.click(audit, audit_inputs, audit_outputs, concurrency_limit=1,
                       api_name="audit")

    for control in (scale_x, scale_y, resolution):
        control.change(datashade_view, scale_inputs, scale_outputs,
                       concurrency_limit=1)
    scale_button.click(datashade_view, scale_inputs, scale_outputs,
                       concurrency_limit=1, api_name="raster")
    window.change(spectrogram_view, [window], spec_outputs, concurrency_limit=1)
    spec_button.click(spectrogram_view, [window], spec_outputs,
                      concurrency_limit=1, api_name="spectrogram")

    demo.load(refresh_columns, data_inputs, data_outputs, concurrency_limit=1
              ).then(build, build_inputs, build_outputs, concurrency_limit=1
                     ).then(audit, audit_inputs, audit_outputs,
                            concurrency_limit=1
                            ).then(datashade_view, scale_inputs, scale_outputs,
                                   concurrency_limit=1
                                   ).then(spectrogram_view, [window],
                                          spec_outputs, concurrency_limit=1)


if __name__ == "__main__":
    # Spaces' proxy does not need Gradio's experimental SSR/Node layer.
    demo.launch(ssr_mode=False)
