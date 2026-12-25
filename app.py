"""TriVecX — a linear algebra lab for local use."""

from pathlib import Path
import base64
import streamlit as st
import numpy as np
from team import roster
from analysis_view import analysis
from PIL import Image
from algebra import OPS, SIGNS, solve, num, vec, norm
from charts import build, BLUE, ORANGE
from geometry import TRANSFORMS, AXES, matrix, sample, read_photo, compare, png

st.set_page_config(
    page_title="TriVecX · Linear Algebra",
    page_icon="↗",
    layout="wide",
    initial_sidebar_state="collapsed",
)
root = Path(__file__).parent


def fonts():
    return (
        "@font-face{font-family:Book;src:url(data:font/ttf;base64,"
        + base64.b64encode((root / "italic.ttf").read_bytes()).decode()
        + ") format('truetype');font-style:italic;font-weight:400;}"
        + "".join(
            "@font-face{font-family:TriVecX;src:url(data:font/ttf;base64,"
            + base64.b64encode((root / f"font{w}.ttf").read_bytes()).decode()
            + ") format('truetype');font-weight:"
            + str(w)
            + ";}"
            for w in (400, 700)
        )
    )


st.html(
    "<style>" + fonts() + (root / "style.css").read_text(encoding="utf-8") + "</style>"
)
S = st.session_state
S.setdefault("page", 2)
S.setdefault("file_id", 0)
S.setdefault("epoch", 0)


def wid(name):
    return f"{name}_{S.epoch}"


def go(page):
    S.page = page


def reset():
    prefix = "v_" if S.page == 0 else "t_"
    for key in list(S):
        if key.startswith(prefix):
            del S[key]
    S.epoch += 1
    if S.page:
        S.file_id += 1


def change_op():
    if S[wid("v_op")] == OPS[4]:
        S[wid("v_dim")] = "3D"


def icon(key, sz=20, color=None):
    paths = {
        "input": '<path d="M3 6h5m4 0h9M3 12h11m4 0h3M3 18h3m4 0h11"/><circle cx="10" cy="6" r="2"/><circle cx="16" cy="12" r="2"/><circle cx="8" cy="18" r="2"/>',
        "graph": '<path d="M4 3v17h17M8 14l4-5 3 3 5-7m-5 0h5v5"/>',
        "image": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M3 17l5-5 5 5 3-3 5 5"/><circle cx="15" cy="8" r="2"/>',
        "matrix": '<path d="M7 3H3v18h4M17 3h4v18h-4M8 9h1m6 0h1M8 15h1m6 0h1"/>',
        "arrow": '<path d="M5 19 19 5M6 5h13v13"/>',
        "result": '<path d="m14 3-10 11h7l-1 7 10-12h-7l1-6z"/>',
        "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-9v.1"/>',
    }
    svg = f'<svg aria-hidden="true" width="{sz}" height="{sz}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{paths[key]}</svg>'
    return svg_img(
        svg.replace(
            "currentColor",
            color
            or {"arrow": BLUE, "result": "#087966", "info": "#585956"}.get(
                key, "#C93C14"
            ),
        ),
        sz,
    )


def svg_img(svg, sz):
    data = base64.b64encode(
        svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ').encode()
    ).decode()
    return f'<img alt="" width="{sz}" height="{sz}" src="data:image/svg+xml;base64,{data}">'


def heading(key, title):
    st.html(f'<div class="section">{icon(key)}{title}</div>')


def hint(text):
    st.html(f'<div class="hint">{icon("info", 16)}<span>{text}</span></div>')


@st.dialog("Quick guide")
def guide():
    st.write(
        "On the home page, drag the torus or use the arrow keys to rotate it. Select the circular arrow to reset the view."
    )
    st.markdown("**Vector operations**")
    st.write(
        "Choose an operation and a dimension. Enter each component between −10000 and 10000 and press Enter. Use a decimal point for fractions. The cross product switches to 3D automatically."
    )
    st.write(
        "Drag to pan a 2D plot or rotate a 3D plot. Hover over the plot for zoom controls. Double-click to reset the view."
    )
    st.markdown("**Geometric transformations**")
    st.write(
        "Use the sample image or upload your own. The origin (0, 0) is at the center of the image. Positive x points right and positive y points up. The checkerboard shows transparent areas. Choose an example corner below the images to follow its calculation, table row and position on the coordinate plane."
    )
    st.write(
        "Reset restores the default example on the current page. Download your result before switching images or closing the app."
    )
    st.caption("TriVecX · Linear Algebra Lab")


@st.dialog("Calculation steps")
def explain(i, r, a, b, k):
    st.markdown("**" + OPS[i] + "**")
    st.latex(
        [
            r"A+B=(a_j+b_j)_j",
            r"A-B=(a_j-b_j)_j",
            r"kA=(ka_j)_j",
            r"A\cdot B=\sum_j a_j b_j",
            r"A\times B=\begin{pmatrix}a_y b_z-a_z b_y\\a_z b_x-a_x b_z\\a_x b_y-a_y b_x\end{pmatrix}",
            r"\|A\|=\sqrt{\sum_j a_j^2}",
            r"\theta=\arccos\frac{A\cdot B}{\|A\|\|B\|}",
            r"\mathrm{proj}_{B}A=\frac{A\cdot B}{B\cdot B}B",
        ][i]
    )
    st.write(r.note)
    if r.steps:
        for j, s in enumerate(r.steps, 1):
            st.write(f"**{j}.**  {s}")
        st.caption(
            "The app calculates with full precision and displays up to five significant figures."
        )


with st.container(
    key="topbar", horizontal=True, vertical_alignment="center", gap="small"
):
    mark = (
        '<svg width="42" height="42" viewBox="0 0 42 42">'
        + "".join(
            f'<path d="M21 20 L18 2 L24 2 Z" fill="#E94A1C" transform="rotate({i * 20} 21 21)"/>'
            for i in range(18)
        )
        + "</svg>"
    )
    logo = svg_img(mark, 40)
    st.html(f'<div class="brand">{logo}TriVecX</div>', width="content")
    for j, name in [(2, "Home"), (0, "Vectors"), (1, "Transformations")]:
        st.button(
            name,
            key="nav" + str(j),
            type="primary" if S.page == j else "tertiary",
            on_click=go,
            args=(j,),
        )
    if st.button("Guide", icon=":material/menu_book:", key="guide", type="tertiary"):
        guide()


def home():
    with st.container(key="front"):
        first, second = st.columns(
            [0.47, 0.53], vertical_alignment="center", gap="small"
        )
        with first:
            st.html("""
            <div class="cover">
            <div class="overline"><span></span>FINAL PROJECT</div>
            <h1>Linear<br><em>Algebra</em><b>.</b></h1>
            <p>Explore vectors in 2D and 3D, then see how matrices transform an image.</p>
            </div>""")
            with st.container(key="ctas", horizontal=True, gap="small", wrap=False):
                st.button(
                    "Vector operations & Visualization",
                    icon=":material/arrow_forward:",
                    icon_position="right",
                    type="primary",
                    on_click=go,
                    args=(0,),
                    key="openv",
                )
                st.button(
                    "Geometric Transformations",
                    icon=":material/arrow_forward:",
                    icon_position="right",
                    on_click=go,
                    args=(1,),
                    key="opent",
                )
        with second:
            diagram = (root / "torus.html").read_text(encoding="utf-8")
            if hasattr(st, "iframe"):
                st.iframe(
                    diagram,
                    height="content",
                    alt="Interactive torus in three-dimensional space",
                )
            else:
                import streamlit.components.v1 as components

                components.html(diagram, height=405)
    roster()


def intro(title, desc):
    with st.container(
        key="intro",
        horizontal=True,
        vertical_alignment="center",
        horizontal_alignment="distribute",
    ):
        st.html(
            f'<div class="introtext"><h1>{title}</h1><div>{desc}</div></div>',
            width="content",
        )
        st.button("Reset", icon=":material/restart_alt:", on_click=reset, key="clear")


def components(tag, defaults, n, col):
    st.html(
        f'<div class="vlabel" style="color:{col}">{icon("arrow", 18, col)} Vector {tag}</div>'
    )
    values = []
    with st.container(key="row" + tag, horizontal=True, wrap=False, gap="small"):
        for j in range(n):
            axis = "xyz"[j]
            key = wid(f"v_{tag}{j}")
            with st.container(key="entry" + tag + axis):
                st.html(f'<div class="coord">{axis}</div>')
                values.append(
                    st.number_input(
                        f"{tag} {axis}",
                        -10000.0,
                        10000.0,
                        float(defaults[j]),
                        step=1.0,
                        key=key,
                        format="%g",
                        label_visibility="collapsed",
                    )
                )
    return np.array(values)


def vectors():
    intro(
        "Vector operations",
        "Choose an operation and enter the vector components to see the result.",
    )
    left, right = st.columns([0.385, 0.615], gap="medium")
    with left:
        with st.container(key="settings", border=True):
            heading("input", "Settings")
            op = st.selectbox("Operation", OPS, key=wid("v_op"), on_change=change_op)
            i = OPS.index(op)
            if i == 4 and S.get(wid("v_dim")) != "3D":
                S[wid("v_dim")] = "3D"
            dim = st.segmented_control(
                "Dimension",
                ["2D", "3D"],
                key=wid("v_dim"),
                default="2D" if wid("v_dim") not in S else None,
                required=True,
                disabled=i == 4,
                width="stretch",
            )
            if i == 4:
                st.caption("The cross product requires 3D vectors.")
            n = 3 if dim == "3D" else 2
            a = components("A", [4, 1, 2], n, BLUE)
            b = (
                components("B", [1, 3, 1], n, ORANGE)
                if i not in (2, 5)
                else np.zeros(n)
            )
            k = (
                st.number_input(
                    "Scalar k",
                    -10000.0,
                    10000.0,
                    2.0,
                    step=0.5,
                    key=wid("v_scale"),
                    format="%g",
                )
                if i == 2
                else 2.0
            )
        r = solve(i, a, b, k)
        value = (
            "Undefined"
            if r.value is None
            else vec(r.value)
            if r.is_vector
            else num(r.value) + ("°" if i == 6 else "")
        )
        with st.container(key="answer", border=True, gap="small"):
            st.html(
                f'<div class="answerlabel">{icon("result", 17)} Result</div><div class="value">{SIGNS[i]} = {value}</div>'
            )
            if r.value is None:
                st.write(r.note)
            elif st.button(
                "Show calculation steps",
                icon=":material/arrow_forward:",
                icon_position="right",
                key="steps",
                type="tertiary",
            ):
                explain(i, r, a, b, k)
    with right:
        with st.container(key="graph", border=True):
            with st.container(
                horizontal=True,
                horizontal_alignment="distribute",
                vertical_alignment="center",
            ):
                heading("graph", "Visualization")
                grid = st.toggle("Grid lines", True, key=wid("v_grid"))
            fig, arrows = build(i, a, b, r, grid)
            st.plotly_chart(
                fig,
                theme=None,
                key=wid(f"plot_{n}_{i}"),
                config=dict(
                    displaylogo=False,
                    scrollZoom=False,
                    modeBarButtonsToRemove=["select2d", "lasso2d"],
                    toImageButtonOptions=dict(filename="TriVecX-vectors", scale=2),
                ),
            )
            legend = "".join(
                f'<span><i style="background:{color}"></i>{name} {vec(v)}</span>'
                for name, v, color in arrows
            )
            st.html(f'<div class="leg">{legend}</div>')
            if any(norm(v) == 0 for _, v, _ in arrows):
                hint("A zero vector lies at the origin and has no direction.")
            elif r.is_vector and any(
                abs(abs(float(v @ w)) - norm(v) * norm(w)) < 1e-10 and float(v @ w) > 0
                for j, (_, v, _) in enumerate(arrows)
                for _, w, _ in arrows[:j]
            ):
                hint(
                    "Vectors pointing in the same direction overlap. Compare their components in the legend."
                )
            else:
                hint(
                    "Drag to rotate the 3D view."
                    if n == 3
                    else "Drag to pan. Double-click to reset the view."
                )


def transformations():
    intro(
        "Geometric transformations",
        "See how a matrix changes an image’s position, size, or shape.",
    )
    left, right = st.columns([0.355, 0.645], gap="medium")
    with left:
        with st.container(key="settings", border=True):
            heading("input", "Settings")
            file = st.file_uploader(
                "Upload an image",
                type=["png", "jpg", "jpeg", "webp"],
                key="file" + str(S.file_id),
            )
            if file is None:
                original = sample()
                st.caption("Using the sample image. Upload your own to replace it.")
            else:
                try:
                    original, dims = read_photo(file.getvalue())
                except (ValueError, OSError, Image.DecompressionBombError, SyntaxError):
                    st.error(
                        "The image is unreadable or too large. Choose a PNG, JPEG, or WebP file up to 20 megapixels."
                    )
                    return
                if dims != original.size:
                    st.caption(
                        "The image was resized to fit. Pixel values refer to the resized image."
                    )
            w, h = original.size
            choice = st.selectbox("Transformation", TRANSFORMS, key=wid("t_op"))
            i = TRANSFORMS.index(choice)
            q = 0
            if i == 0:
                p = st.slider("Rotation angle (°)", -180, 180, 30, key=wid("t_angle"))
                note = "Positive angles rotate the image counterclockwise."
            elif i == 1:
                p = st.slider("Horizontal scale", 0.1, 3.0, 1.4, 0.1, key=wid("t_sx"))
                q = (
                    p
                    if st.checkbox("Lock aspect ratio", True, key=wid("t_lock"))
                    else st.slider(
                        "Vertical scale", 0.1, 3.0, 0.8, 0.1, key=wid("t_sy")
                    )
                )
                note = "A scale factor of 1 keeps the original size. A factor of 2 doubles the size along that axis."
            elif i == 2:
                p = AXES.index(st.selectbox("Reflect across", AXES, key=wid("t_axis")))
                note = (
                    "Reflection through the origin maps (x, y) to (−x, −y)."
                    if p == 4
                    else "The image flips across the chosen line. Each point stays the same distance from the line."
                )
            elif i == 3:
                along = st.radio(
                    "Shear direction",
                    ["Horizontal", "Vertical"],
                    horizontal=True,
                    key=wid("t_shear"),
                )
                f = st.slider("Shear factor", -2.0, 2.0, 0.5, 0.05, key=wid("t_k"))
                p, q = (f, 0) if along == "Horizontal" else (0, f)
                note = "A horizontal shear shifts x in proportion to y. A vertical shear shifts y in proportion to x."
            else:
                p = st.slider("Horizontal shift (px)", -w, w, w // 4, key=wid("t_tx"))
                q = st.slider("Vertical shift (px)", -h, h, h // 5, key=wid("t_ty"))
                note = "Positive values move the image right along x and up along y."
            hint(note)
    M = matrix(i, p, q)
    before, after = compare(original, M)
    binary = png(after)
    with right:
        with st.container(key="graph", border=True):
            heading("image", "Image comparison")
            cells = st.columns(2)
            for cell, label, data in zip(
                cells, ["Original image", "Transformed image"], [png(before), binary]
            ):
                with cell:
                    txt = base64.b64encode(data).decode()
                    st.html(
                        f'<div class="photo"><div class="board"><img alt="{label}" src="data:image/png;base64,{txt}"></div><div class="piclabel">{label}</div></div>'
                    )
            st.caption(
                f"Working image {w} × {h} px · Shared canvas {after.width} × {after.height} px"
            )
            st.download_button(
                "Download PNG",
                binary,
                "trivecx-" + choice.lower() + ".png",
                "image/png",
                icon=":material/download:",
                type="primary",
                on_click="ignore",
            )
    analysis(original.size, i, p, q, M, heading, hint, wid("t_corner"))


if S.page == 2:
    home()
elif S.page == 0:
    vectors()
else:
    transformations()
