import os

# URL for Uplift image assets
ASSET_BASE_URL = "https://appdev-upload.nyc3.cdn.digitaloceanspaces.com/uplift"

# Base URL for Cornell Recreation Website
BASE_URL = "https://scl.cornell.edu/recreation/"

# The path for Helen Newman bowling center hours
BOWLING_HOURS_URL = "https://scl.cornell.edu/recreation/bowling"

# The old path for capacities
C2C_URL = "https://connect2concepts.com/connect2/?type=bar&key=355de24d-d0e4-4262-ae97-bc0c78b92839&loc_status=false"
# The new path for capacities
CRC_URL_NEW = "https://goboardapi.azurewebsites.net/api/FacilityCount/GetCountsByAccount?AccountAPIKey=355de24d-d0e4-4262-ae97-bc0c78b92839"

# The marker for counts in the HTML
CAPACITY_MARKER_COUNTS = "Last Count: "

# The marker for each facility name in the HTML
CAPACITY_MARKER_NAMES = {
    "Helen Newman Fitness Center": "HNH Fitness Center",
    "Noyes Fitness Center": "Noyes Fitness Center",
    "Teagle Down Fitness Center": "Teagle Down Fitness Center",
    "Teagle Up Fitness Center": "Teagle Up Fitness Center",
    "Toni Morrison Fitness Center": "Morrison Fitness Center",
    "HNH Court 1 Basketball": "HNH Court 1",
    "HNH Court 2 Volleyball/Badminton": "HNH Court 2",
    "Noyes Court Basketball": "Noyes Court",
}

# The marker for percent in the HTML
CAPACITY_MARKER_PERCENT = "%"

# The marker for missing percent in the HTML
CAPACITY_MARKER_PERCENT_NA = "NA"

# The marker for last updated in the HTML
CAPACITY_MARKER_UPDATED = "Updated: "

# The path for group classes
CLASSES_PATH = "/fitness-centers/group-fitness-classes?&page="

# Days of the week used in the spreadsheet
DAYS_OF_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Eastern Timezone
EASTERN_TIMEZONE = "America/New_York"

# Google Workspace hosted domain allowed to sign in
GOOGLE_ALLOWED_HOSTED_DOMAIN = "cornell.edu"

# The list of gyms
GYMS = ["Helen Newman", "Toni Morrison", "Noyes", "Teagle"]

# The path for general gym hours
GYM_HOUR_BASE_URL = "https://scl.cornell.edu/recreation/cornell-fitness-centers"

# The path for Helen Newman Fitness Center details
HNH_DETAILS = "https://scl.cornell.edu/recreation/facility/helen-newman-fitness-center"

# The path for Helen Newman Hall building hours
HNH_BUILDING_URL = "https://scl.cornell.edu/recreation/facility/helen-newman-hall"

# JWT secret key
JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]

# Marker in sheets for alternating between badminton and volleyball (HNH Fridays)
MARKER_ALT = "(ALT)"

# Marker in sheets for badminton court
MARKER_BADMINTON = "(BAD)"

# Marker in sheets for basketball court
MARKER_BASKETBALL = "(BAS)"

# Marker in sheets for Bowling type
MARKER_BOWLING = "B"

# Marker in sheets for closed hours (closed for the day)
MARKER_CLOSED = "Closed"

# Marker in sheets for Court type
MARKER_COURT = "C"

# Marker in sheets for Fitness Center type
MARKER_FITNESS = "FC"

# Marker in sheets for gear type
MARKER_GEAR = "(G)"

# Marker in sheets for Pool type
MARKER_POOL = "P"

# Marker in sheets to delimit multiple pricing options
MARKER_PRICE_DELIMITER = "\n"

# Marker in sheets for price type
MARKER_RATE = "(R)"

# Marker in sheets for shallow pool
MARKER_SHALLOW = "(S)"

# Marker in sheets to delimit multiple hours (time blocks)
MARKER_TIME_DELIMITER = "\n"

# Marker in sheets for volleyball court
MARKER_VOLLEYBALL = "(VOL)"

# Marker in sheets for women pool
MARKER_WOMEN = "(W)"

# The path for Morrison Fitness Center details
MORRISON_DETAILS = "https://scl.cornell.edu/recreation/facility/toni-morrison-fitness-center"

# The path for Noyes Fitness Center details
NOYES_DETAILS = "https://scl.cornell.edu/recreation/facility/noyes-fitness-center"

# The path for Noyes Recreation Center building hours
NOYES_BUILDING_URL = "https://scl.cornell.edu/recreation/facility/noyes-recreation-center"

# The number of seconds in a day
SECONDS_IN_DAY = 86400

# Path to service account key for scraping sheets
SERVICE_ACCOUNT_PATH = os.environ["GOOGLE_SERVICE_ACCOUNT_PATH"]

# Worksheet name for capacities
SHEET_CAPACITIES = "Capacities"

# Identifier for the Google Sheet
if os.environ["FLASK_ENV"] == "production":
    SHEET_KEY = "1jhNvSxUuHZuNr3mjvlRTbosFkSE4RiaBRDbi4bcdssY"
else:
    SHEET_KEY = "1PKBoOl4UvnjcV1MVihIQl4PklHNO9K8haiQQ_s--NGI"

# Worksheet name for activities
SHEET_ACTIVITY = "Activities"

# Worksheet name for regular building hours
SHEET_REG_BUILDING = "[REG] Building Hours"

# Worksheet name for regular facility hours
SHEET_REG_FACILITY = "[REG] Facility Hours"

# Worksheet name for reports
SHEET_REPORTS = "Reports"

# Worksheet name for special facility hours
SHEET_SP_FACILITY = "[SP] Facility Hours"

# The path for Teagle Hall building hours
TEAGLE_BUILDING_URL = "https://scl.cornell.edu/recreation/facility/teagle-hall"

# The path for Teagle Down Fitness Center details
TEAGLE_DOWN_DETAILS = "https://scl.cornell.edu/recreation/facility/teagle-downstairs"

# The path for Teagle Up Fitness Center details
TEAGLE_UP_DETAILS = "https://scl.cornell.edu/recreation/facility/teagle-upstairs"


# MARK: - Website hours scraping

# Values for HOURS_SOURCE
HOURS_SOURCE_SHEET = "sheet"
HOURS_SOURCE_WEB = "web"

# Where fitness center, building, and bowling hours come from: "web" scrapes the
# Cornell Recreation website and falls back to the sheet for anything it can't
# parse; "sheet" uses only the Google Sheet. Courts and pools always use the sheet.
HOURS_SOURCE = os.environ.get("HOURS_SOURCE", HOURS_SOURCE_WEB).strip().lower()

# Seconds to wait for a Cornell Recreation page before giving up
HOURS_REQUEST_TIMEOUT_SECONDS = 15

# Hours that end later than this hour the next morning are treated as typos
# (ex: "11:30pm - 5:30pm" written instead of "11:30am - 5:30pm")
HOURS_LATEST_CLOSING_HOUR = 3

# The longest a facility is expected to stay open in one stretch
HOURS_MAX_OPEN_HOURS = 20

# Column names in the hours worksheets
SHEET_COLUMN_DATE_RANGE = "Date Range"
SHEET_COLUMN_NAME = "Name"
SHEET_COLUMN_TYPE = "Type"

# Date format in the special hours worksheet's Date Range column (ex: `12/27/23`)
SHEET_DATE_FORMAT = "%m/%d/%y"

# Fitness center links on GYM_HOUR_BASE_URL, mapped to facility names
WEB_FITNESS_CENTER_URLS = {
    HNH_DETAILS: "HNH Fitness Center",
    MORRISON_DETAILS: "Morrison Fitness Center",
    NOYES_DETAILS: "Noyes Fitness Center",
    TEAGLE_DOWN_DETAILS: "Teagle Down Fitness Center",
    TEAGLE_UP_DETAILS: "Teagle Up Fitness Center",
}

# Lowercase fitness center labels on GYM_HOUR_BASE_URL, for rows without a link
WEB_FITNESS_CENTER_LABELS = {
    "helen newman": "HNH Fitness Center",
    "toni morrison": "Morrison Fitness Center",
    "noyes": "Noyes Fitness Center",
    "teagle downstairs": "Teagle Down Fitness Center",
    "teagle upstairs": "Teagle Up Fitness Center",
}

# Building hours pages as (URL, gym name, lowercase text in the hours row label)
WEB_BUILDING_PAGES = [
    (HNH_BUILDING_URL, "Helen Newman", "helen newman"),
    (NOYES_BUILDING_URL, "Noyes", "noyes"),
    (TEAGLE_BUILDING_URL, "Teagle", "teagle"),
]

# Lowercase heading above the hours tables on building pages
WEB_BUILDING_HEADING = "building hours"

# Facility whose hours are on BOWLING_HOURS_URL
WEB_BOWLING_FACILITY = "HNH Bowling"

# Words in an hours table caption that mark it as regular (not special) hours
WEB_REGULAR_CAPTION_WORDS = ("regular", "academic")


def get_digital_ocean_s3_endpoint_url():
    """
    DIGITAL_OCEAN_URL for boto3. Strips whitespace and surrounding quotes that
    often appear when the value is copied into .env or secret managers with quotes.
    """
    raw = os.getenv("DIGITAL_OCEAN_URL")
    if not raw:
        return None
    u = raw.strip().strip("\"'")
    return u or None
