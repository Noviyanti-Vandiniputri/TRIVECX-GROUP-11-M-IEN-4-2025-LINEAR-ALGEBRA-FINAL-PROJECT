TRIVECX  /  Linear Algebra
English edition for Windows 10 and 11

QUICK START

1. If the old app is running, press Ctrl+C in its terminal.
2. Right-click the ZIP file, select Extract All, and choose a new folder
   where you can save files, such as Documents\TriVecX-English.
3. Open the extracted TriVecX folder and double-click START.bat.
   Keep the terminal open. The first run creates a local .venv folder
   and downloads the packages listed in requirements.txt.
4. If your browser does not open, use the 127.0.0.1 address printed in
   the terminal. If an optional email prompt appears, press Enter to skip it.
5. Press Ctrl+C in the terminal to stop the app. If asked, press Y and
   Enter. Double-click START.bat to start it again.

The launcher keeps the app on this computer. You do not need an account.
The app processes uploaded images in memory. Download your PNG before
changing pages, reloading the app, or closing your browser.

INSTALL PYTHON IF NEEDED

If you already use Python 3.12, you can skip this section. Otherwise,
install Python Install Manager from https://www.python.org/downloads/
and open a new PowerShell window. Run these commands one at a time.

    pymanager install 3.12
    py -3.12 --version

Once the second command displays Python 3.12.x, run START.bat.

HOME AND TEAM DETAILS

On Home, drag the torus or use the arrow keys to rotate it. Click the
circular arrow or press Home while the torus has focus to reset the view.
Select Vector operations or Transformations to open a workspace.

The Project Team section reads Group 11 from team-public.json. The three
entries are ordered by role. The original photographs are in photos/.

    Team Leader    Noviyanti Vandiniputri    garden.webp
    Member 1       Halim                     blazer.webp
    Member 2       Yasif Maulana Nasrullah   crater.jpeg

The three cards show Industrial Engineering, batch 2025 and class 4.
Student IDs are optional. Empty IDs are hidden. The browser clips each
photo to a circle. The complete uploaded image remains in the project
and is available to visitors. Check permission before publishing.

Edit team appears when you use START.bat on your computer. Local changes
are saved to .streamlit/team.json and take priority over the public file.
Git ignores this local file. If an old profile is overriding Group 11,
use a freshly extracted folder or move the old .streamlit/team.json and
.streamlit/tim.json to a backup folder outside the repository.

UPDATING YOUR DEPLOYMENT

This archive contains a complete project. Review local changes before
replacing files in an existing Git repository. Keep the current location
of app.py. Copy the contents of TriVecX into that location, including
photos/, team-public.json, analysis_view.py, torus.html, the three fonts
and .streamlit/config.toml. Keep your .git directory intact. Leave the
.venv folder, caches, secrets and private team files out of the commit.

Use team-public.json to update the profile visitors see. Check all three
names, photo filenames and any IDs before pushing to the branch used by
Streamlit. Open the deployed app to verify Group 11 and each photo.

READING THE TRANSFORMATION RESULTS

The matrix, parameters, calculation, corner table and graph follow the
current settings. Example corner selects A, B, C or D. Its row is shaded
in the table and its markers are larger on the graph. Compare the solid
blue original with the dashed orange result. For an exact overlap, click
one legend entry to hide that outline and click again to restore it.

Coordinates describe the image edges. A starts at the top left and B,
C and D follow clockwise. If the image width or height is odd, its edge
coordinates include half pixels. Transparent padding in a downloaded PNG
does not change the working coordinate system.

TRY THESE EXAMPLES

- Vectors > Vector addition. A = (4, 1) and B = (1, 3) give (5, 4).
  Select Show calculation steps. Change the x component of A to 3.5
  and press Enter. The sum becomes (4.5, 4).
- Click Reset, then choose Cross product. The app switches to 3D.
  A = (4, 1, 2) and B = (1, 3, 1) give (-5, -2, 11). Drag to rotate.
- Choose Angle between vectors and switch to 2D. The angle between
  (1, 0) and (0, 1) is 90 degrees.
- Choose Projection of A onto B. Set B to zero to see why the
  projection is undefined.
- Transformations > Rotation. Set the angle to 90 degrees. The white
  arrow in the sample image now points left.
- Upload a PNG, JPEG, or WebP image. Try Scaling, Reflection, Shearing,
  and Translation. A translation of (0, 0) leaves the image unchanged.
  Click Download PNG to save the result.

RUN FROM VS CODE

Select File > Open Folder and choose the folder containing app.py.
Open Terminal > New Terminal. In PowerShell, run the following commands
one at a time. The first two are only needed during setup.

    py -3 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1 --browser.serverAddress=127.0.0.1

Use these commands if Windows blocks batch files. If package installation
fails, check your internet connection and try again. If you moved the
project directory, rename .venv to .venv-old and run START.bat to create
a fresh environment. For 3D graphs, use a browser with WebGL enabled.

PROJECT FILES

START.bat          Windows setup and startup
local.py           Starts the local server and opens a browser
app.py             Home page, navigation, and Streamlit controls
team.py            Team editor, profile storage and cards
team-public.json   Group 11 profile for the public homepage
photos/            Three original photographs
analysis_view.py   Calculations, coordinates and the Cartesian plot
test_analysis.py   Coordinate, table and graph tests
torus.html         Interactive 3D torus on the home page
algebra.py         Eight vector operations and worked calculations
charts.py          Interactive 2D and 3D plots
geometry.py        Matrices, sample image, and image transformations
style.css          Typography and layout
.streamlit         Configuration and optional local profile
requirements.txt   Python package requirements
font*.ttf          DM Sans, licensed under FONT-LICENSE.txt
italic.ttf         Fraunces Italic, licensed under FRAUNCES-LICENSE.txt
test_trivecx.py    Vector, chart, and image tests
test_team.py       Local, public, and legacy profile tests

To run the tests from the project folder in PowerShell, use

    .\.venv\Scripts\python.exe -m unittest discover -v

MATH AND IMAGE NOTES

Vector components range from -100 to 100. Use a decimal point. Calculations
use full precision. Results show up to five significant figures. Angles
are in degrees. The projection operation projects A onto B. The dotted
guides in the dot product plot show the projection when B is nonzero.

Each 3 by 3 matrix acts on the homogeneous column vector (x, y, 1).
The origin is at the image center. Positive x points right and positive
y points up. The displayed matrix maps source points to their new
positions. Pillow uses the inverse matrix to find the source pixel for
each output pixel. The exported image includes transparent space so
translations remain visible. Each operation starts from the original.

Uploads are limited to 10 MB and 20 megapixels. The longest side of the
working image is at most 1,600 pixels. The shared canvas is limited to
2,400 pixels on its longest side.
