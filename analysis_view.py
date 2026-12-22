"""Worked affine transforms and a shared Cartesian view of the image boundary."""

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from charts import BLUE, ORANGE
from geometry import AXES, TRANSFORMS, image_frame

CORNERS = ("A · Top left", "B · Top right", "C · Bottom right", "D · Bottom left")


def fmt(x, digits=3):
    if abs(x) < 0.5 * 10 ** (-digits):
        return "0"
    return f"{x:.{digits}f}".rstrip("0").rstrip(".")


def pair(v):
    return f"({fmt(v[0])}, {fmt(v[1])})"


def params(i, p, q):
    if i == 0:
        return [
            ("Angle θ", f"{p}°"),
            (
                "Direction",
                "Counterclockwise"
                if p > 0
                else "Clockwise"
                if p < 0
                else "No rotation",
            ),
        ]
    if i == 1:
        return [
            ("Horizontal scale sₓ", fmt(p) + "×"),
            ("Vertical scale sᵧ", fmt(q) + "×"),
        ]
    if i == 2:
        return [("Mirror" if p != 4 else "Reflect through", AXES[p])]
    if i == 3:
        return [("Horizontal shear kₓ", fmt(p)), ("Vertical shear kᵧ", fmt(q))]
    return [
        ("Horizontal shift Δx", fmt(p) + " px"),
        ("Vertical shift Δy", fmt(q) + " px"),
    ]


def rule(i, p, q):
    """Return a symbolic rule and its substitution before numerical evaluation."""
    a, b = fmt(p), fmt(q)
    if i == 0:
        return (
            "x′ = x cos θ − y sin θ<br>y′ = x sin θ + y cos θ",
            f"x′ = x cos({a}°) − y sin({a}°)<br>y′ = x sin({a}°) + y cos({a}°)",
        )
    if i == 1:
        return ("(x′, y′) = (sₓ x, sᵧ y)", f"(x′, y′) = ({a}x, {b}y)")
    if i == 2:
        images = ("x, −y", "−x, y", "y, x", "−y, −x", "−x, −y")
        return (
            "For a mirror line through the origin, double the projection onto the line and subtract the original point."
            if p != 4
            else "For reflection through the origin, negate both coordinates.",
            f"{AXES[p]} &nbsp; → &nbsp; (x′, y′) = ({images[p]})",
        )
    if i == 3:
        return ("x′ = x + kₓ y<br>y′ = y + kᵧ x", f"x′ = x + ({a})y<br>y′ = y + ({b})x")
    return ("(x′, y′) = (x + Δx, y + Δy)", f"(x′, y′) = (x + ({a}), y + ({b}))")


def tex_matrix(array):
    rows = r" \\ ".join(" & ".join(fmt(x, 5) for x in row) for row in array)
    return r"\begin{bmatrix}" + rows + r"\end{bmatrix}"


def product(M, source, target):
    lines = []
    for j, label in enumerate(["x′", "y′"]):
        values = [f"({fmt(c, 5)})({fmt(v)})" for c, v in zip(M[j], source)]
        exact = np.allclose(M[j], np.round(M[j], 5), rtol=0, atol=1e-12)
        sign = "=" if exact else "≈"
        result = (
            "=" if exact and abs(target[j] - float(fmt(target[j]))) < 1e-10 else "≈"
        )
        lines.append(
            f"{label} {sign} {' + '.join(values)}<br><b> &nbsp; {result} {fmt(target[j])} px</b>"
        )
    return "<br>".join(lines)


def table(original, mapped, selected):
    rows = []
    for k, label in enumerate(CORNERS):
        css = "picked" if k == selected else ""
        rows.append(
            f'<tr class="{css}"><th scope="row"><b>{label[0]}</b><span>{label[3:]}</span></th><td>{pair(original[:, k])}</td><td>{pair(mapped[:, k])}</td></tr>'
        )
    return (
        '<div class="corner-data"><table aria-label="Image corner coordinates in pixels"><thead><tr><th>Corner</th><th>Original<br>(x, y)</th><th>Transformed<br>(x′, y′)</th></tr></thead><tbody>'
        + "".join(rows)
        + "</tbody></table></div>"
    )


def plane(original, mapped, selected):
    fig = go.Figure()
    for data, label, color, dash, fill, suffix, symbol in [
        (
            original,
            "Original frame",
            BLUE,
            "solid",
            "rgba(40,81,180,.065)",
            "",
            "circle",
        ),
        (
            mapped,
            "Transformed frame",
            ORANGE,
            "dash",
            "rgba(213,70,28,.065)",
            "′",
            "diamond",
        ),
    ]:
        points = data[:, [0, 1, 2, 3, 0]]
        fig.add_trace(
            go.Scatter(
                x=points[0],
                y=points[1],
                mode="lines+markers+text",
                textposition="top center" if suffix else "bottom center",
                textfont=dict(size=13, color=color),
                cliponaxis=False,
                texttemplate=["%{text}" if k == selected else "" for k in range(4)]
                + [""],
                name=label,
                text=[CORNERS[k][0] + suffix for k in (0, 1, 2, 3, 0)],
                hovertemplate="<b>%{text}</b> &nbsp; (%{x:.3f}, %{y:.3f}) px<extra>"
                + label
                + "</extra>",
                marker=dict(
                    size=[13 if k == selected else 8 for k in (0, 1, 2, 3)] + [0],
                    symbol=symbol,
                    color=color,
                    line=dict(color="white", width=1),
                ),
                line=dict(color=color, width=2.5, dash=dash),
                fill="toself",
                fillcolor=fill,
            )
        )
    all_xy = np.column_stack((original[:2], mapped[:2]))
    low, high = all_xy.min(axis=1), all_xy.max(axis=1)
    pad = max(high - low) * 0.115
    axis = dict(
        constrain="domain",
        gridcolor="#eaeae4",
        zeroline=True,
        zerolinecolor="#80827b",
        zerolinewidth=1.4,
        nticks=7,
        showline=False,
        tickfont=dict(size=11),
        automargin=True,
    )
    fig.update_layout(
        template="plotly_white",
        height=400,
        dragmode="pan",
        font=dict(family="TriVecX, Arial, sans-serif", size=13, color="#393a34"),
        margin=dict(l=12, r=14, b=6, t=8),
        xaxis=dict(
            **axis,
            title=dict(text="x (px)", standoff=7),
            range=[low[0] - pad, high[0] + pad],
        ),
        yaxis=dict(
            **axis,
            title=dict(text="y (px)", standoff=7),
            range=[low[1] - pad, high[1] + pad],
            scaleanchor="x",
            scaleratio=1,
        ),
        legend=dict(
            orientation="h",
            y=1.04,
            x=0.5,
            xanchor="center",
            yanchor="bottom",
            font=dict(size=12),
        ),
        hovermode="closest",
        plot_bgcolor="white",
        paper_bgcolor="white",
    )
    return fig


def step(n, title, body):
    st.html(
        f'<div class="math-step"><b>{n}</b><div><strong>{title}</strong><div>{body}</div></div></div>'
    )


def analysis(size, i, p, q, M, heading, hint, key):
    source = image_frame(size)
    result = M @ source
    name = TRANSFORMS[i]
    caption = "All distances are in working-image pixels. The origin is at the image center. Positive x points right and positive y points up."
    left, right = st.columns([0.55, 0.45], gap="medium")
    with left, st.container(key="matrix", border=True):
        heading("matrix", "Transformation matrix")
        st.latex(
            r"\begin{bmatrix} x' \\ y' \\ 1 \end{bmatrix} = "
            + tex_matrix(M)
            + r"\begin{bmatrix} x \\ y \\ 1 \end{bmatrix}"
        )
        hint(caption)
    with right, st.container(key="summary", border=True):
        heading("input", "Parameter summary")
        fields = [("Transformation", name)] + params(i, p, q)
        st.html(
            '<dl class="param-list">'
            + "".join(
                f"<div><dt>{label}</dt><dd>{value}</dd></div>"
                for label, value in fields
            )
            + "</dl>"
        )
    left, right = st.columns([0.5, 0.5], gap="medium")
    with left, st.container(key="calculation", border=True):
        heading("result", "Step-by-step calculation")
        k = st.selectbox(
            "Example corner", range(4), format_func=CORNERS.__getitem__, key=key
        )
        a, b = rule(i, p, q)
        step(1, "Write the transformation rule", a)
        step(2, "Substitute the parameters", b)
        v = source[:, k]
        t = result[:, k]
        step(
            3,
            f"Multiply by the column vector for {CORNERS[k][0]}",
            f"Use {pair(v)} as the input point.",
        )
        st.latex(tex_matrix(M) + tex_matrix(v[:, None]))
        step(4, "Evaluate each row", product(M, v, t) + "<br>1 = 0x + 0y + 1")
        st.html(
            f'<div class="point-result">{CORNERS[k][0]} {pair(v)} &nbsp;→&nbsp; {CORNERS[k][0]}′ {pair(t)}</div>'
        )
        st.caption(
            "Matrix entries show up to five decimal places. Coordinates use the full calculation, rounded to three decimal places for display."
        )
    with right:
        with st.container(key="corners", border=True):
            heading("matrix", "Corner coordinates")
            st.html(table(source, result, k))
            hint(
                f"The frame follows the edges of the {size[0]} × {size[1]} px image. A–D refer to the original corners, even after a flip or rotation."
            )
        with st.container(key="homogeneous", border=True):
            heading("info", "Homogeneous coordinates")
            st.write(
                "Write a 2D point (x, y) as (x, y, 1). The final 1 lets the third column of a 3 × 3 matrix add a shift to each coordinate."
            )
            st.latex(
                r"\begin{bmatrix}1 & 0 & t_x \\0 & 1 & t_y \\0 & 0 & 1\end{bmatrix}\begin{bmatrix}x\\y\\1\end{bmatrix}=\begin{bmatrix}x+t_x\\y+t_y\\1\end{bmatrix}"
            )
            tx, ty = M[:2, 2]
            st.write(
                f"This matrix shifts every point by {pair((tx, ty))} px."
                if tx or ty
                else "In the selected transformation, both shifts are zero. The center stays at (0, 0)."
            )
    with st.container(key="plane", border=True):
        heading("graph", "Coordinate-plane view")
        st.plotly_chart(
            plane(source, result, k),
            width="stretch",
            theme=None,
            config={
                "displaylogo": False,
                "scrollZoom": False,
                "toImageButtonOptions": {"filename": "TriVecX-frame", "scale": 2},
            },
        )
        hint(
            f"Larger markers show {CORNERS[k][0]} and {CORNERS[k][0]}′. Both axes use the same scale. Hover for coordinates or select a legend entry to hide an overlapping frame."
        )
