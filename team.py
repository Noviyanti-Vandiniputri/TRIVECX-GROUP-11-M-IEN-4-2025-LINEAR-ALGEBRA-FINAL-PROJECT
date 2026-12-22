"""Team profiles can only be saved when the app is bound to localhost."""

from pathlib import Path
from tempfile import NamedTemporaryFile
import json
from html import escape
import base64
import streamlit as st

ROOT = Path(__file__).resolve().parent
PRIVATE = ROOT / ".streamlit" / "team.json"
PUBLIC = ROOT / "team-public.json"


def editable():
    return st.get_option("server.address") in ("127.0.0.1", "::1", "localhost")


PHOTOS = ("garden.webp", "blazer.webp", "crater.jpeg")
ROLES = ("Team Leader", "Member 1", "Member 2")


def clean(data):
    members = data.get("members", []) if isinstance(data, dict) else []

    def field(obj, key):
        return str(obj.get(key, "") or "").strip()[:80] if isinstance(obj, dict) else ""

    return dict(
        group=field(data, "group"),
        class_name=field(data, "class_name") or field(data, "kelas"),
        major=field(data, "major") or "Industrial Engineering",
        batch=field(data, "batch") or "2025",
        members=[
            {
                "photo": field(members[i], "photo")
                if isinstance(members, list)
                and i < len(members)
                and field(members[i], "photo") in PHOTOS
                else PHOTOS[i],
                **{
                    k: field(members[i], k)
                    if isinstance(members, list) and i < len(members)
                    else ""
                    for k in ["name", "id"]
                },
            }
            for i in range(3)
        ],
    )


def load():
    # Existing projects may still use the original filenames.
    paths = [PUBLIC, PUBLIC.with_name("tim-publik.json")]
    if editable():
        paths = [PRIVATE, PRIVATE.with_name("tim.json")] + paths
    path = next((candidate for candidate in paths if candidate.is_file()), PUBLIC)
    if path.exists():
        try:
            return clean(json.loads(path.read_text(encoding="utf-8-sig")))
        except (OSError, ValueError):
            st.warning(
                "Could not read the team profile. Check your backup before saving any changes."
            )
    return clean({})


def store(data):
    if not editable():
        raise PermissionError("Team details can only be edited on the local computer.")
    PRIVATE.parent.mkdir(exist_ok=True)
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=PRIVATE.parent, delete=False
    ) as tmp:
        json.dump(clean(data), tmp, ensure_ascii=False, indent=2)
    Path(tmp.name).replace(PRIVATE)


@st.dialog("Edit team", width="medium")
def edit(data):
    if not editable():
        return
    st.caption(
        "All fields are optional. Changes are saved in this project folder on your computer."
    )
    with st.form("team_form", enter_to_submit=False):
        a, b = st.columns(2)
        out = {
            "group": a.text_input(
                "Group number", data["group"], max_chars=16, placeholder="e.g. 11"
            ),
            "class_name": b.text_input(
                "Class", data["class_name"], max_chars=45, placeholder="e.g. 4"
            ),
            "major": a.text_input("Major", data["major"], max_chars=65),
            "batch": b.text_input("Batch", data["batch"], max_chars=16),
            "members": [],
        }
        for i, m in enumerate(data["members"]):
            a, b = st.columns([0.59, 0.41])
            who = ROLES[i]
            out["members"].append(
                {
                    "photo": m["photo"],
                    "name": a.text_input(
                        f"{who} name",
                        m["name"],
                        max_chars=72,
                        placeholder="Full name",
                    ),
                    "id": b.text_input(
                        f"Student ID ({who.lower()})",
                        m["id"],
                        max_chars=30,
                        placeholder="Student ID",
                    ),
                }
            )
        if st.form_submit_button("Save changes", type="primary", width="stretch"):
            try:
                store(out)
            except OSError:
                st.error(
                    "Cannot save to this folder. Extract the ZIP file to Documents and try again."
                )
            else:
                st.rerun()


def portrait(photo, name):
    """Only use the three bundled photos. Frame them in CSS without editing the files."""
    if photo not in PHOTOS:
        return ""
    path = ROOT / "photos" / photo
    if not path.is_file():
        return '<span class="missing-photo">Photo unavailable</span>'
    mime = "jpeg" if path.suffix == ".jpeg" else "webp"
    raw = base64.b64encode(path.read_bytes()).decode("ascii")
    return f'<div class="portrait {path.stem}"><img alt="{escape(name)}" src="data:image/{mime};base64,{raw}"></div>'


def cards(data):
    people = []
    for role, member in zip(ROLES, data["members"]):
        name = member["name"] or role
        sid = (
            (
                '<div class="student">Student ID &nbsp; '
                + escape(member["id"])
                + "</div>"
            )
            if member["id"]
            else ""
        )
        people.append(f"""
        <article class="member">
          {portrait(member["photo"], name)}
          <strong>{escape(name)}</strong>
          <span class="team-role">{role}</span>{sid}
          <dl class="academic">
            <div><dt>Major</dt><dd>{escape(data["major"])}</dd></div>
            <div><dt>Batch</dt><dd>{escape(data["batch"])}</dd></div>
            <div><dt>Class</dt><dd>{escape(data["class_name"]) or "—"}</dd></div>
          </dl>
        </article>""")
    return '<div class="people">' + "".join(people) + "</div>"


def roster():
    data = load()
    group = "Group " + escape(data["group"]) if data["group"] else ""
    with st.container(key="roster", gap="small"):
        with st.container(
            key="rosterhead",
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ):
            st.html(
                f'<div class="byline"><h2>Project Team</h2><span>{group}</span></div>',
                width="content",
            )
            if editable() and st.button(
                "Edit team", key="editteam", icon=":material/edit:", type="tertiary"
            ):
                edit(data)
        st.html(cards(data))
