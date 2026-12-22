import json
import math
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components


# ---------------------------------------------------------------------
# SKYNOVAX | Environmental Intelligence Dashboard
# Upgraded: adjustable backend refresh, sensor monitoring, alert history,
# daily analytics, and data-reliability checks.
# ---------------------------------------------------------------------

st.set_page_config(
    page_title="SKYNOVAX | Environmental Intelligence",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

FILE = Path(__file__).with_name("SkynovaX_Baseline.csv")

st.markdown(
    """
    <style>
    html, body, [data-testid="stAppViewContainer"] {
        background: #080b14 !important;
        color: #edf2fa !important;
    }
    header, footer, [data-testid="stHeader"],
    [data-testid="stToolbar"], [data-testid="stDecoration"] {
        display: none !important;
    }
    .block-container {
        max-width: 100% !important;
        padding: 7px 12px 0 12px !important;
    }
    iframe { border: 0 !important; }
    [data-testid="stSelectbox"] label {
        color: #a8b6c9 !important;
        font-size: 11px !important;
    }
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        background: #101a29 !important;
        border: 1px solid #304158 !important;
        color: #edf2fa !important;
        min-height: 38px !important;
    }
    [data-testid="stSelectbox"] svg { fill: #a8b6c9 !important; }
    [data-testid="stMarkdownContainer"] p {
        color: #91a0b5;
        font-size: 11px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def _normalise_timestamp(series):
    parsed = pd.to_datetime(series, errors="coerce")
    try:
        if parsed.dt.tz is not None:
            parsed = parsed.dt.tz_localize(None)
    except (AttributeError, TypeError):
        pass
    return parsed


def load_sensor_data(refresh_seconds):
    """Load raw CSV rows, validate sensor values, and calculate health."""
    required = [
        "Timestamp",
        "External Temperature",
        "External Humidity",
        "Internal Temperature",
        "Internal Humidity",
    ]
    numeric_columns = required[1:]

    if not FILE.exists():
        raise FileNotFoundError(
            "SkynovaX_Baseline.csv was not found beside this dashboard file."
        )

    raw = pd.read_csv(FILE)
    missing = [column for column in required if column not in raw.columns]
    if missing:
        raise ValueError(
            "Your CSV is missing these required columns: " + ", ".join(missing)
        )

    raw = raw[required].copy()
    raw["Timestamp"] = _normalise_timestamp(raw["Timestamp"])

    for column in numeric_columns:
        raw[column] = pd.to_numeric(raw[column], errors="coerce")

    raw = raw.dropna(subset=["Timestamp"]).sort_values("Timestamp").reset_index(drop=True)
    if raw.empty:
        raise ValueError("The CSV does not contain any readable timestamps.")

    latest_raw = raw.iloc[-1]
    now = pd.Timestamp.now()
    latest_timestamp = latest_raw["Timestamp"]
    age_seconds = max(0.0, (now - latest_timestamp).total_seconds())

    # DHT22 operating ranges used as basic plausibility checks.
    ext_temp_valid = (
        pd.notna(latest_raw["External Temperature"])
        and -40 <= float(latest_raw["External Temperature"]) <= 80
    )
    ext_hum_valid = (
        pd.notna(latest_raw["External Humidity"])
        and 0 <= float(latest_raw["External Humidity"]) <= 100
    )
    int_temp_valid = (
        pd.notna(latest_raw["Internal Temperature"])
        and -40 <= float(latest_raw["Internal Temperature"]) <= 80
    )
    int_hum_valid = (
        pd.notna(latest_raw["Internal Humidity"])
        and 0 <= float(latest_raw["Internal Humidity"]) <= 100
    )

    stale_after = max(12.0, refresh_seconds * 3.0 + 3.0)
    data_is_stale = age_seconds > stale_after

    def sensor_state(temp_valid, humidity_valid):
        if data_is_stale:
            return "OFFLINE"
        if not temp_valid or not humidity_valid:
            return "INVALID"
        return "ONLINE"

    external_state = sensor_state(ext_temp_valid, ext_hum_valid)
    internal_state = sensor_state(int_temp_valid, int_hum_valid)

    # Keep complete, plausible rows for charts and numerical analysis.
    valid_mask = (
        raw["External Temperature"].between(-40, 80)
        & raw["Internal Temperature"].between(-40, 80)
        & raw["External Humidity"].between(0, 100)
        & raw["Internal Humidity"].between(0, 100)
        & raw[numeric_columns].notna().all(axis=1)
    )
    valid = raw.loc[valid_mask].copy().reset_index(drop=True)

    if valid.empty:
        raise ValueError(
            "No complete, valid sensor rows are available yet. "
            "Check the ESP32, DHT22 wiring, and CSV logger."
        )

    # Reliability indicators.
    raw_count = len(raw)
    valid_count = int(valid_mask.sum())
    invalid_count = raw_count - valid_count
    completeness = (valid_count / raw_count * 100.0) if raw_count else 0.0
    duplicate_count = int(raw["Timestamp"].duplicated().sum())

    timestamp_diffs = raw["Timestamp"].diff().dt.total_seconds().dropna()
    expected_gap = max(10.0, refresh_seconds * 3.0 + 3.0)
    gap_count = int((timestamp_diffs > expected_gap).sum())

    monitor = {
        "external_state": external_state,
        "internal_state": internal_state,
        "data_stale": data_is_stale,
        "age_seconds": round(age_seconds, 1),
        "stale_after": round(stale_after, 1),
        "latest_raw_time": latest_timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "raw_count": raw_count,
        "valid_count": valid_count,
        "invalid_count": invalid_count,
        "completeness": round(completeness, 1),
        "duplicate_count": duplicate_count,
        "gap_count": gap_count,
        "expected_gap": round(expected_gap, 1),
        "refresh_seconds": refresh_seconds,
    }

    return valid, monitor


def dashboard(df, monitor):
    latest = df.iloc[-1]

    records = []
    for _, row in df.iterrows():
        records.append(
            {
                "time": row["Timestamp"].strftime("%Y-%m-%d %H:%M:%S"),
                "et": round(float(row["External Temperature"]), 2),
                "eh": round(float(row["External Humidity"]), 2),
                "it": round(float(row["Internal Temperature"]), 2),
                "ih": round(float(row["Internal Humidity"]), 2),
            }
        )

    data_json = json.dumps(records, separators=(",", ":")).replace("</", "<\\/")
    monitor_json = json.dumps(monitor, separators=(",", ":")).replace("</", "<\\/")

    ext_t = float(latest["External Temperature"])
    ext_h = float(latest["External Humidity"])
    int_t = float(latest["Internal Temperature"])
    int_h = float(latest["Internal Humidity"])

    html = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box}
body{margin:0;background:#080b14;color:#edf2fa;font-family:Inter,Arial,sans-serif}
.dashboard{display:grid;grid-template-columns:225px minmax(0,1fr);min-height:100vh;background:#080b14}
.sidebar{background:#101725;border-right:1px solid #253146;padding:24px 17px;display:flex;flex-direction:column}
.brand{display:flex;gap:11px;align-items:center;padding-bottom:23px;border-bottom:1px solid #29364a}
.brand-icon{width:39px;height:39px;border-radius:10px;background:linear-gradient(140deg,#9bd5ff,#3988ff);display:grid;place-items:center;color:#092449;font-size:23px;font-weight:800}
.brand-name{font-size:17px;font-weight:700}
.brand-sub{font-size:10px;color:#8e9db2;margin-top:4px}
.nav-title{font-size:10px;color:#62738d;letter-spacing:2px;margin:27px 8px 12px}
.nav-item{padding:12px;border-radius:10px;margin-bottom:5px;color:#9aa9bd;font-size:12px;cursor:pointer;transition:.2s;display:flex;gap:12px}
.nav-item:hover{background:#19283d;color:white}
.nav-item.active{background:#1a3966;color:white;border:1px solid #31568b}
.sidebar-bottom{margin-top:auto;color:#8191a6;font-size:10px;border-top:1px solid #29364a;padding-top:17px}
.main{min-width:0;padding:23px 25px}
.header{display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;gap:12px}
.heading{font-size:23px;font-weight:600}
.subtitle{font-size:11px;color:#8e9cb0;margin-top:5px}
.live{color:#39dba0;background:#102b29;border:1px solid #1d594a;border-radius:20px;padding:8px 12px;font-size:9px;font-weight:700;letter-spacing:1px;white-space:nowrap}
.live.warning{color:#ffcc72;background:#332817;border-color:#715322}
.section{color:#8f9eb3;font-size:10px;letter-spacing:1.7px;font-weight:700;margin:21px 0 11px}
.metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.metric,.panel{background:#0d1421;border:1px solid #202e42;border-radius:16px;padding:16px;min-width:0}
.metric{min-height:135px}
.metric-label{font-size:11px;color:#9aa9bd}
.metric-value{font-size:29px;font-weight:650;margin-top:20px;overflow-wrap:anywhere}
.unit{font-size:14px;color:#9caec3}
.metric-note{font-size:10px;color:#8292a8;margin-top:9px}
.middle{display:grid;grid-template-columns:minmax(0,2fr) minmax(240px,1fr);gap:13px}
.bottom{display:grid;grid-template-columns:1fr 1fr 1fr;gap:13px}
.panel-heading{font-size:14px;font-weight:600;margin-bottom:13px}
.chart-main{height:270px}
.chart-small{height:200px}
canvas{width:100%;height:100%;display:block}
.alert{display:flex;gap:10px;padding:12px;background:#101a29;border:1px solid #25364c;border-radius:11px;margin-bottom:9px}
.alert-icon{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;flex-shrink:0}
.blue{background:#173e70;color:#83bdff}
.green{background:#124737;color:#62e4b0}
.amber{background:#493719;color:#ffcc72}
.red{background:#4a2028;color:#ff8794}
.alert-name{font-size:11px;font-weight:600}
.alert-desc{font-size:10px;color:#91a0b5;margin-top:5px;line-height:1.5}
.alert-time{font-size:9px;color:#70829b;margin-top:4px}
.device{display:flex;justify-content:space-between;gap:8px;padding:13px 0;border-bottom:1px solid #253247}
.device-name{font-size:11px}
.device-desc{font-size:9px;color:#8c9bb0;margin-top:4px}
.device-state{font-size:10px;font-weight:600;text-align:right}
.online{color:#42dba2}.offline{color:#ff8794}.invalid{color:#ffcc72}
.page{display:none}.page.active{display:block}
.footer{text-align:center;padding:22px 0;color:#5c6f87;font-size:9px;letter-spacing:2px;margin-top:15px}
button{background:#1a3966;color:#edf2fa;border:1px solid #31568b;padding:10px 15px;border-radius:8px;cursor:pointer;font-size:11px;margin:3px}
button:hover{background:#24518c}
input,select{background:#101a29;color:#edf2fa;border:1px solid #304158;padding:10px;border-radius:8px;font-size:12px;width:100%;margin:7px 0 15px}
label{font-size:11px;color:#a8b6c9}
.settings-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.setting-card{background:#101a29;border:1px solid #26364b;border-radius:12px;padding:17px}
table{width:100%;border-collapse:collapse;font-size:11px}
th,td{text-align:left;padding:11px;border-bottom:1px solid #253247;white-space:nowrap}
th{color:#91a4bd}td{color:#d5deeb}
.table-wrap{overflow-x:auto}
.stat-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.stat{background:#101a29;padding:16px;border-radius:12px;border:1px solid #253247;min-width:0}
.stat-title{font-size:10px;color:#92a4ba;line-height:1.5}
.stat-value{font-size:23px;margin-top:10px;overflow-wrap:anywhere}
.notice{font-size:10px;color:#8fa1b8;line-height:1.6}
.good-text{color:#42dba2}.warn-text{color:#ffcc72}.bad-text{color:#ff8794}
.history-item{display:grid;grid-template-columns:90px minmax(0,1fr) auto;gap:10px;align-items:start;padding:12px 4px;border-bottom:1px solid #253247}
.history-status{font-size:9px;font-weight:700;letter-spacing:.7px}
.history-title{font-size:11px;font-weight:600}
.history-desc{font-size:10px;color:#91a0b5;margin-top:4px}
.history-time{font-size:9px;color:#70829b;text-align:right}
.pill{display:inline-block;padding:4px 7px;border-radius:12px;font-size:9px;background:#17283d;color:#9fc9ff}
@media(max-width:1000px){.dashboard{grid-template-columns:180px minmax(0,1fr)}.metrics{grid-template-columns:repeat(2,1fr)}.bottom{grid-template-columns:repeat(2,1fr)}}
@media(max-width:700px){.dashboard{grid-template-columns:1fr}.sidebar{display:none}.middle,.bottom,.settings-grid{grid-template-columns:1fr}.main{padding:15px}.metrics{grid-template-columns:repeat(2,1fr)}.header .live{display:none}.stat-grid{grid-template-columns:repeat(2,1fr)}.history-item{grid-template-columns:75px minmax(0,1fr)}.history-time{grid-column:2;text-align:left}}
</style>
</head>
<body>
<div class="dashboard">
<aside class="sidebar">
 <div class="brand"><div class="brand-icon">⌁</div><div><div class="brand-name">SkynovaX</div><div class="brand-sub">Environmental Intelligence</div></div></div>
 <div class="nav-title">WORKSPACE</div>
 <div class="nav-item active" data-page="overview">▦ &nbsp; Overview</div>
 <div class="nav-item" data-page="sensors">⌁ &nbsp; Sensors</div>
 <div class="nav-item" data-page="alerts">⚠ &nbsp; Alerts</div>
 <div class="nav-item" data-page="analytics">⌗ &nbsp; Analytics</div>
 <div class="nav-item" data-page="reports">▤ &nbsp; Reports</div>
 <div class="nav-title">CONFIGURATION</div>
 <div class="nav-item" data-page="settings">⚙ &nbsp; System Settings</div>
 <div class="sidebar-bottom">◉ &nbsp; Environmental monitoring<br><br>SKYNOVAX SYSTEM · V2.2</div>
</aside>

<main class="main">
<div class="header">
 <div><div class="heading" id="pageTitle">Overview</div><div class="subtitle">Environmental Intelligence · Adaptive Building Skin</div></div>
 <div class="live" id="liveBadge">● LIVE MONITORING</div>
</div>

<section class="page active" id="overview">
 <div class="metrics">
  <div class="metric"><div class="metric-label">External Temperature</div><div class="metric-value"><span class="temperature-value" data-celsius="__ET__"></span><span class="unit temperature-unit">°C</span></div><div class="metric-note">Outside conditions</div></div>
  <div class="metric"><div class="metric-label">External Humidity</div><div class="metric-value">__EH__<span class="unit"> %</span></div><div class="metric-note">Outside moisture</div></div>
  <div class="metric"><div class="metric-label">Internal Temperature</div><div class="metric-value"><span class="temperature-value" data-celsius="__IT__"></span><span class="unit temperature-unit">°C</span></div><div class="metric-note">Inside conditions</div></div>
  <div class="metric"><div class="metric-label">Internal Humidity</div><div class="metric-value">__IH__<span class="unit"> %</span></div><div class="metric-note">Inside moisture</div></div>
 </div>
 <div class="section">SYSTEM PERFORMANCE</div>
 <div class="middle">
  <div class="panel"><div class="panel-heading">Temperature Performance</div><div class="chart-main"><canvas id="temperature"></canvas></div></div>
  <div class="panel"><div class="panel-heading">Recent Observations</div><div id="overviewAlerts"></div></div>
 </div>
 <div class="section">ENVIRONMENTAL ANALYTICS</div>
 <div class="bottom">
  <div class="panel"><div class="panel-heading">Temperature History</div><div class="chart-small"><canvas id="tempSmall"></canvas></div></div>
  <div class="panel"><div class="panel-heading">Humidity History</div><div class="chart-small"><canvas id="humidity"></canvas></div></div>
  <div class="panel"><div class="panel-heading">Device Status</div><div id="deviceStatus"></div></div>
 </div>
</section>

<section class="page" id="sensors">
 <div class="section">CONNECTED SENSOR NETWORK</div>
 <div class="metrics">
  <div class="metric"><div class="metric-label">External Temperature</div><div class="metric-value"><span class="temperature-value" data-celsius="__ET__"></span><span class="unit temperature-unit">°C</span></div><div class="metric-note">DHT22 · GPIO 4</div></div>
  <div class="metric"><div class="metric-label">External Humidity</div><div class="metric-value">__EH__ %</div><div class="metric-note">DHT22 · GPIO 4</div></div>
  <div class="metric"><div class="metric-label">Internal Temperature</div><div class="metric-value"><span class="temperature-value" data-celsius="__IT__"></span><span class="unit temperature-unit">°C</span></div><div class="metric-note">DHT22 · GPIO 5</div></div>
  <div class="metric"><div class="metric-label">Internal Humidity</div><div class="metric-value">__IH__ %</div><div class="metric-note">DHT22 · GPIO 5</div></div>
 </div>
 <div class="section">LIVE SENSOR HEALTH</div><div class="panel" id="sensorHealth"></div>
 <div class="section">SENSOR HISTORY · LAST 30 VALID READINGS</div>
 <div class="panel table-wrap"><table><thead><tr><th>Timestamp</th><th>External °</th><th>External RH</th><th>Internal °</th><th>Internal RH</th></tr></thead><tbody id="sensorTable"></tbody></table></div>
 <p class="notice">DHT22 sensors measure temperature and relative humidity only. Sensor health is inferred from valid readings and timestamp freshness; it is not a direct electrical continuity test.</p>
</section>

<section class="page" id="alerts">
 <div class="section">ENVIRONMENTAL ALERT CENTRE</div>
 <div class="panel"><div class="panel-heading">Current conditions</div><div id="allAlerts"></div></div>
 <div class="section">ALERT HISTORY</div>
 <div class="panel"><div class="panel-heading">Recorded alert events</div><div id="alertHistory"></div><p class="notice">Alert history is stored in this browser. Clearing browser site data may erase it.</p><button onclick="downloadAlertHistory()">↓ &nbsp; Export Alert History</button><button onclick="clearAlertHistory()">Clear History</button></div>
 <div class="section">ALERT CONFIGURATION</div>
 <div class="panel"><p class="notice">Change temperature and humidity limits in System Settings. Temperature limits are configured in Celsius, regardless of the display unit. Alerts are generated when a condition begins and recorded again when it clears.</p></div>
</section>

<section class="page" id="analytics">
 <div class="section">ENVIRONMENTAL ANALYSIS</div>
 <div class="stat-grid">
  <div class="stat"><div class="stat-title">AVERAGE EXTERNAL TEMPERATURE</div><div class="stat-value" id="avgET">--</div></div>
  <div class="stat"><div class="stat-title">AVERAGE INTERNAL TEMPERATURE</div><div class="stat-value" id="avgIT">--</div></div>
  <div class="stat"><div class="stat-title">AVERAGE TEMPERATURE DIFFERENCE</div><div class="stat-value" id="avgDiff">--</div></div>
  <div class="stat"><div class="stat-title">AVERAGE EXTERNAL HUMIDITY</div><div class="stat-value" id="avgEH">--</div></div>
  <div class="stat"><div class="stat-title">AVERAGE INTERNAL HUMIDITY</div><div class="stat-value" id="avgIH">--</div></div>
  <div class="stat"><div class="stat-title">VALID RECORDS</div><div class="stat-value" id="recordCount">--</div></div>
 </div>
 <div class="section">MINIMUM / MAXIMUM READINGS</div>
 <div class="panel table-wrap"><table><thead><tr><th>Measurement</th><th>Minimum</th><th>Maximum</th><th>Average</th></tr></thead><tbody id="extremaTable"></tbody></table></div>
 <div class="section">DAILY ENVIRONMENTAL SUMMARY · LAST 14 DAYS</div>
 <div class="panel table-wrap"><table><thead><tr><th>Date</th><th>Inside Temp Avg</th><th>Inside Temp Min</th><th>Inside Temp Max</th><th>Inside RH Avg</th><th>Outside Temp Avg</th></tr></thead><tbody id="dailyTable"></tbody></table></div>
 <div class="section">TREND VISUALISATION</div>
 <div class="bottom">
  <div class="panel"><div class="panel-heading">Temperature Trend</div><div class="chart-small"><canvas id="analyticsTemp"></canvas></div></div>
  <div class="panel"><div class="panel-heading">Humidity Trend</div><div class="chart-small"><canvas id="analyticsHumidity"></canvas></div></div>
  <div class="panel"><div class="panel-heading">Thermal Comparison</div><div class="chart-small"><canvas id="analyticsDiff"></canvas></div></div>
 </div>
</section>

<section class="page" id="reports">
 <div class="section">DATA AND REPORT MANAGEMENT</div>
 <div class="panel"><div class="panel-heading">Export Sensor Data</div><p class="notice">Download all complete, valid sensor measurements as a CSV file for spreadsheets, research and project documentation.</p><button onclick="downloadCSV()">↓ &nbsp; Download Complete CSV</button><button onclick="downloadSummary()">↓ &nbsp; Download Summary</button></div>
 <div class="section">RECORDING INFORMATION</div>
 <div class="stat-grid">
  <div class="stat"><div class="stat-title">VALID READINGS LOADED</div><div class="stat-value" id="reportCount">--</div></div>
  <div class="stat"><div class="stat-title">FIRST VALID RECORD</div><div class="stat-value" id="firstRecord">--</div></div>
  <div class="stat"><div class="stat-title">LATEST VALID RECORD</div><div class="stat-value" id="lastRecord">--</div></div>
 </div>
 <div class="section">DATA RELIABILITY CHECKS</div>
 <div class="stat-grid">
  <div class="stat"><div class="stat-title">DATA COMPLETENESS</div><div class="stat-value" id="qualityPercent">--</div></div>
  <div class="stat"><div class="stat-title">INVALID ROWS</div><div class="stat-value" id="invalidRows">--</div></div>
  <div class="stat"><div class="stat-title">DUPLICATE TIMESTAMPS</div><div class="stat-value" id="duplicateRows">--</div></div>
  <div class="stat"><div class="stat-title">LARGE DATA GAPS</div><div class="stat-value" id="gapRows">--</div></div>
  <div class="stat"><div class="stat-title">LATEST DATA AGE</div><div class="stat-value" id="dataAge">--</div></div>
  <div class="stat"><div class="stat-title">MONITORING HEALTH</div><div class="stat-value" id="monitorHealth">--</div></div>
 </div>
 <p class="notice" id="reliabilityNote"></p>
</section>

<section class="page" id="settings">
 <div class="section">SYSTEM CONFIGURATION</div>
 <div class="settings-grid">
  <div class="setting-card"><div class="panel-heading">Temperature Limits</div><label>Maximum indoor temperature (°C)</label><input id="maxTemp" type="number" step="0.5"><label>Minimum indoor temperature (°C)</label><input id="minTemp" type="number" step="0.5"></div>
  <div class="setting-card"><div class="panel-heading">Humidity Limits</div><label>Maximum indoor humidity (%)</label><input id="maxHum" type="number" min="0" max="100"><label>Minimum indoor humidity (%)</label><input id="minHum" type="number" min="0" max="100"></div>
  <div class="setting-card"><div class="panel-heading">Display Preferences</div><label>Chart history</label><select id="chartRange"><option value="30">Last 30 readings</option><option value="60">Last 60 readings</option><option value="120">Last 120 readings</option><option value="500">Last 500 readings</option></select><label>Temperature display</label><select id="tempUnit"><option value="C">Celsius (°C)</option><option value="F">Fahrenheit (°F)</option></select></div>
  <div class="setting-card"><div class="panel-heading">System Information</div><p class="notice">Backend refresh: every __REFRESH__ seconds<br>Sensor type: DHT22<br>Data source: SkynovaX_Baseline.csv<br>Dashboard: Streamlit + custom HTML<br>Alert history: Browser storage<br>Monitoring: Timestamp + reading validation</p></div>
 </div>
 <div style="margin-top:15px"><button onclick="saveSettings()">Save Settings</button><button onclick="resetSettings()">Restore Defaults</button><span id="saveMessage" class="notice"></span></div>
</section>

<div class="footer">SKYNOVAX · ADAPTIVE BUILDING SKIN · ENVIRONMENTAL INTELLIGENCE</div>
</main>
</div>

<script>
const readings = __DATA__;
const monitor = __MONITOR__;
const latest = readings[readings.length-1];

const defaults = {maxTemp:30,minTemp:16,maxHum:70,minHum:30,chartRange:120,tempUnit:"C"};
let settings = {...defaults};
try {
 const saved = localStorage.getItem("skynovax_settings");
 if(saved) settings = {...defaults,...JSON.parse(saved)};
} catch(e) {}

function loadSettings(){
 Object.keys(settings).forEach(k=>{
  const el=document.getElementById(k);
  if(el) el.value=settings[k];
 });
}

function saveSettings(){
 const next={
  maxTemp:Number(document.getElementById("maxTemp").value),
  minTemp:Number(document.getElementById("minTemp").value),
  maxHum:Number(document.getElementById("maxHum").value),
  minHum:Number(document.getElementById("minHum").value),
  chartRange:Number(document.getElementById("chartRange").value),
  tempUnit:document.getElementById("tempUnit").value
 };
 const numbers=[next.maxTemp,next.minTemp,next.maxHum,next.minHum];
 if(numbers.some(v=>!Number.isFinite(v)) || next.minTemp>=next.maxTemp ||
    next.minHum>=next.maxHum || next.minHum<0 || next.maxHum>100){
  document.getElementById("saveMessage").textContent=" Please check your limits.";
  return;
 }
 settings=next;
 try {localStorage.setItem("skynovax_settings",JSON.stringify(settings));}
 catch(e){document.getElementById("saveMessage").textContent=" Browser storage unavailable.";return;}
 document.getElementById("saveMessage").textContent=" Settings saved.";
 renderAll();
}

function resetSettings(){
 settings={...defaults};
 try {localStorage.removeItem("skynovax_settings");} catch(e) {}
 loadSettings();
 document.getElementById("saveMessage").textContent=" Defaults restored.";
 renderAll();
}

function temperature(v){return settings.tempUnit==="F" ? v*9/5+32 : v;}
function unit(){return settings.tempUnit==="F" ? "°F" : "°C";}
function fmt(v){return temperature(v).toFixed(1);}
function avg(key){return readings.reduce((s,r)=>s+r[key],0)/readings.length;}
function minVal(key){return Math.min(...readings.map(r=>r[key]));}
function maxVal(key){return Math.max(...readings.map(r=>r[key]));}
function dew(t,h){
 if(h<=0 || h>100) return null;
 const a=17.62,b=243.12;
 const g=Math.log(h/100)+a*t/(b+t);
 return b*g/(a-g);
}
function renderTemperatures(){
 document.querySelectorAll(".temperature-value").forEach(el=>{el.textContent=fmt(Number(el.dataset.celsius));});
 document.querySelectorAll(".temperature-unit").forEach(el=>{el.textContent=unit();});
}

function currentConditions(){
 const r=latest, a=[];
 if(r.it>settings.maxTemp)a.push({key:"high_temp",kind:"amber",icon:"!",title:"High indoor temperature",desc:"Indoor temperature has exceeded your configured limit."});
 if(r.it<settings.minTemp)a.push({key:"low_temp",kind:"amber",icon:"!",title:"Low indoor temperature",desc:"Indoor temperature is below your configured limit."});
 if(r.ih>settings.maxHum)a.push({key:"high_humidity",kind:"amber",icon:"!",title:"High indoor humidity",desc:"Indoor humidity has exceeded your configured limit."});
 if(r.ih<settings.minHum)a.push({key:"low_humidity",kind:"amber",icon:"!",title:"Low indoor humidity",desc:"Indoor humidity is below your configured limit."});
 if(Math.abs(r.it-r.et)>2)a.push({key:"temperature_difference",kind:"blue",icon:"↕",title:"Temperature difference",desc:"Indoor and outdoor readings differ by more than 2 °C."});
 if(monitor.external_state!=="ONLINE")a.push({key:"external_sensor",kind:"red",icon:"!",title:"External sensor "+monitor.external_state.toLowerCase(),desc:"The latest external sensor sample is invalid or the data has become stale."});
 if(monitor.internal_state!=="ONLINE")a.push({key:"internal_sensor",kind:"red",icon:"!",title:"Internal sensor "+monitor.internal_state.toLowerCase(),desc:"The latest internal sensor sample is invalid or the data has become stale."});
 if(monitor.data_stale)a.push({key:"stale_data",kind:"red",icon:"!",title:"Sensor data is not updating",desc:"The newest CSV timestamp is older than the permitted monitoring window."});
 if(monitor.completeness<95)a.push({key:"data_quality",kind:"amber",icon:"!",title:"Data quality needs attention",desc:"Some CSV rows contain missing or implausible readings."});
 return a;
}

function readHistory(){
 try {
  const saved=JSON.parse(localStorage.getItem("skynovax_alert_history")||'{"active":{},"events":[]}');
  return {active:saved.active||{},events:saved.events||[]};
 } catch(e){return {active:{},events:[]};}
}
function updateAlertHistory(conditions){
 const history=readHistory();
 const now=new Date().toLocaleString();
 const current={};
 conditions.forEach(c=>{current[c.key]=c;});
 Object.keys(current).forEach(key=>{
  if(!history.active[key]){
   history.events.push({status:"TRIGGERED",key,title:current[key].title,description:current[key].desc,time:now});
  }
  history.active[key]={title:current[key].title,description:current[key].desc};
 });
 Object.keys(history.active).forEach(key=>{
  if(!current[key]){
   const old=history.active[key];
   history.events.push({status:"CLEARED",key,title:old.title,description:"Condition returned within the configured range.",time:now});
   delete history.active[key];
  }
 });
 history.events=history.events.slice(-250);
 try {localStorage.setItem("skynovax_alert_history",JSON.stringify(history));} catch(e) {}
 return history;
}
let alertHistory=updateAlertHistory(currentConditions());

function alertsHTML(conditions){
 if(!conditions.length)return '<div class="alert"><div class="alert-icon green">✓</div><div><div class="alert-name">No active alerts</div><div class="alert-desc">Current readings are within your selected limits and sensor checks are passing.</div></div></div>';
 return conditions.map(x=>`<div class="alert"><div class="alert-icon ${x.kind}">${x.icon}</div><div><div class="alert-name">${x.title}</div><div class="alert-desc">${x.desc}</div><div class="alert-time">${latest.time}</div></div></div>`).join("");
}
function renderAlertHistory(){
 const target=document.getElementById("alertHistory");
 const events=alertHistory.events.slice().reverse().slice(0,30);
 if(!events.length){target.innerHTML='<p class="notice">No alert events have been recorded yet.</p>';return;}
 target.innerHTML=events.map(e=>`
  <div class="history-item">
   <div class="history-status ${e.status==="TRIGGERED"?"bad-text":"good-text"}">${e.status}</div>
   <div><div class="history-title">${e.title}</div><div class="history-desc">${e.description}</div></div>
   <div class="history-time">${e.time}</div>
  </div>`).join("");
}
function downloadAlertHistory(){
 const rows=[["Event","Alert","Description","Time"],...alertHistory.events.map(e=>[e.status,e.title,e.description,e.time])];
 const csv=rows.map(row=>row.map(csvCell).join(",")).join("\r\n");
 downloadFile("\uFEFF"+csv,"SkynovaX_Alert_History.csv","text/csv;charset=utf-8");
}
function clearAlertHistory(){
 if(!confirm("Clear the saved alert history on this browser?"))return;
 alertHistory={active:{},events:[]};
 try{localStorage.setItem("skynovax_alert_history",JSON.stringify(alertHistory));}catch(e){}
 renderAlertHistory();
}

function stateClass(state){return state==="ONLINE"?"online":state==="OFFLINE"?"offline":"invalid";}
function statusHTML(){
 const dp=dew(latest.et,latest.eh);
 const gap=dp===null?null:latest.it-dp;
 const dewOn=gap!==null&&gap<=0;
 const dewText=dp===null?"N/A":fmt(dp)+" "+unit();
 const age=monitor.age_seconds<60?monitor.age_seconds.toFixed(0)+" sec":(monitor.age_seconds/60).toFixed(1)+" min";
 return `
 <div class="device"><div><div class="device-name">External DHT22</div><div class="device-desc">GPIO 4 · Temperature / Humidity</div></div><div class="device-state ${stateClass(monitor.external_state)}">${monitor.external_state}</div></div>
 <div class="device"><div><div class="device-name">Internal DHT22</div><div class="device-desc">GPIO 5 · Temperature / Humidity</div></div><div class="device-state ${stateClass(monitor.internal_state)}">${monitor.internal_state}</div></div>
 <div class="device"><div><div class="device-name">Latest data age</div><div class="device-desc">Last timestamp: ${monitor.latest_raw_time}</div></div><div class="device-state ${monitor.data_stale?"offline":"online"}">${age}</div></div>
 <div class="device"><div><div class="device-name">Valid records</div><div class="device-desc">Of ${monitor.raw_count} CSV rows</div></div><div class="device-state">${monitor.valid_count}</div></div>
 <div class="device"><div><div class="device-name">Dew point (outside air)</div><div class="device-desc">Magnus formula</div></div><div class="device-state">${dewText}</div></div>
 <div class="device"><div><div class="device-name">Surface minus dew point</div><div class="device-desc">Internal sensor = cooled surface</div></div><div class="device-state">${gap===null?"N/A":(gap>0?"+":"")+gap.toFixed(1)+" °C"}</div></div>
 <div class="device"><div><div class="device-name">Dew collection mode</div><div class="device-desc">ON when surface ≤ dew point</div></div><div class="device-state ${dewOn?"online":"invalid"}">${dewOn?"ACTIVE":"STANDBY"}</div></div>`;
}
function renderSensorHealth(){
 const age=monitor.age_seconds<60?monitor.age_seconds.toFixed(0)+" seconds":(monitor.age_seconds/60).toFixed(1)+" minutes";
 document.getElementById("sensorHealth").innerHTML=`
 <div class="device"><div><div class="device-name">External DHT22 · GPIO 4</div><div class="device-desc">Latest reading validation</div></div><div class="device-state ${stateClass(monitor.external_state)}">${monitor.external_state}</div></div>
 <div class="device"><div><div class="device-name">Internal DHT22 · GPIO 5</div><div class="device-desc">Latest reading validation</div></div><div class="device-state ${stateClass(monitor.internal_state)}">${monitor.internal_state}</div></div>
 <div class="device"><div><div class="device-name">CSV data freshness</div><div class="device-desc">Allowed age: ${monitor.stale_after.toFixed(0)} seconds</div></div><div class="device-state ${monitor.data_stale?"offline":"online"}">${age}</div></div>
 <p class="notice">ONLINE means the latest row contains plausible readings and is recent. OFFLINE means data is stale. INVALID means the latest sample is missing or outside the basic sensor range.</p>`;
}
function renderTable(){
 const rows=readings.slice(-30).reverse();
 document.getElementById("sensorTable").innerHTML=rows.map(r=>`<tr><td>${r.time}</td><td>${fmt(r.et)} ${unit()}</td><td>${r.eh.toFixed(1)}%</td><td>${fmt(r.it)} ${unit()}</td><td>${r.ih.toFixed(1)}%</td></tr>`).join("");
}

function drawChart(id,key1,key2,fill=true){
 const canvas=document.getElementById(id);if(!canvas)return;
 const w=canvas.clientWidth,h=canvas.clientHeight;if(w<10||h<10)return;
 const ctx=canvas.getContext("2d");
 const rows=readings.slice(-settings.chartRange);if(!rows.length)return;
 const ratio=window.devicePixelRatio||1;canvas.width=w*ratio;canvas.height=h*ratio;ctx.setTransform(ratio,0,0,ratio,0,0);
 const left=42,right=10,top=14,bottom=27,cw=w-left-right,ch=h-top-bottom;
 const vals=rows.flatMap(r=>[r[key1],r[key2]]);
 let min=Math.min(...vals),max=Math.max(...vals);const pad=Math.max((max-min)*.2,2);min-=pad;max+=pad;
 const y=v=>top+(1-(v-min)/(max-min))*ch;const x=i=>left+(i/(rows.length-1||1))*cw;
 ctx.font="10px Arial";ctx.fillStyle="#8292a8";ctx.strokeStyle="#263247";ctx.setLineDash([3,4]);
 for(let i=0;i<5;i++){
  const yy=top+i*ch/4;ctx.beginPath();ctx.moveTo(left,yy);ctx.lineTo(w-right,yy);ctx.stroke();
  const val=max-i*(max-min)/4;const isTemp=key1==="et"||key1==="it";ctx.fillText(isTemp?temperature(val).toFixed(0):val.toFixed(0),3,yy+3);
 }
 ctx.setLineDash([]);
 function line(key,color,area){
  ctx.beginPath();rows.forEach((r,i)=>{if(i===0)ctx.moveTo(x(i),y(r[key]));else ctx.lineTo(x(i),y(r[key]));});
  if(area){ctx.lineTo(x(rows.length-1),top+ch);ctx.lineTo(x(0),top+ch);ctx.closePath();ctx.fillStyle="rgba(57,136,255,.12)";ctx.fill();}
  ctx.beginPath();rows.forEach((r,i)=>{if(i===0)ctx.moveTo(x(i),y(r[key]));else ctx.lineTo(x(i),y(r[key]));});
  ctx.strokeStyle=color;ctx.lineWidth=2.2;ctx.stroke();
 }
 line(key1,"#3988ff",fill);line(key2,"#8c68ff",false);
 ctx.fillStyle="#8292a8";ctx.textAlign="center";
 [0,.25,.5,.75,1].forEach(p=>{const i=Math.round(p*(rows.length-1));ctx.fillText(rows[i].time.slice(11,16),x(i),h-7);});
}

function dailyGroups(){
 const groups={};
 readings.forEach(r=>{
  const day=r.time.slice(0,10);if(!groups[day])groups[day]=[];
  groups[day].push(r);
 });
 return Object.keys(groups).sort().slice(-14).reverse().map(day=>({day,rows:groups[day]}));
}
function renderAnalytics(){
 document.getElementById("avgET").textContent=fmt(avg("et"))+" "+unit();
 document.getElementById("avgIT").textContent=fmt(avg("it"))+" "+unit();
 document.getElementById("avgDiff").textContent=(temperature(avg("it")-avg("et"))-temperature(0)).toFixed(1)+" "+unit();
 document.getElementById("avgEH").textContent=avg("eh").toFixed(1)+"%";
 document.getElementById("avgIH").textContent=avg("ih").toFixed(1)+"%";
 document.getElementById("recordCount").textContent=readings.length.toLocaleString();
 document.getElementById("reportCount").textContent=readings.length.toLocaleString();
 document.getElementById("firstRecord").textContent=readings[0].time.slice(0,10);
 document.getElementById("lastRecord").textContent=latest.time.slice(0,10);

 const specs=[["External temperature","et"],["Internal temperature","it"],["External humidity","eh"],["Internal humidity","ih"]];
 document.getElementById("extremaTable").innerHTML=specs.map(([name,key])=>{
  const isTemp=key==="et"||key==="it";const suffix=isTemp?" "+unit():"%";
  return `<tr><td>${name}</td><td>${isTemp?fmt(minVal(key)):minVal(key).toFixed(1)}${suffix}</td><td>${isTemp?fmt(maxVal(key)):maxVal(key).toFixed(1)}${suffix}</td><td>${isTemp?fmt(avg(key)):avg(key).toFixed(1)}${suffix}</td></tr>`;
 }).join("");

 document.getElementById("dailyTable").innerHTML=dailyGroups().map(g=>{
  const mean=k=>g.rows.reduce((s,r)=>s+r[k],0)/g.rows.length;
  const mn=k=>Math.min(...g.rows.map(r=>r[k]));
  const mx=k=>Math.max(...g.rows.map(r=>r[k]));
  return `<tr><td>${g.day}</td><td>${fmt(mean("it"))} ${unit()}</td><td>${fmt(mn("it"))} ${unit()}</td><td>${fmt(mx("it"))} ${unit()}</td><td>${mean("ih").toFixed(1)}%</td><td>${fmt(mean("et"))} ${unit()}</td></tr>`;
 }).join("");

 document.getElementById("qualityPercent").textContent=monitor.completeness.toFixed(1)+"%";
 document.getElementById("invalidRows").textContent=monitor.invalid_count;
 document.getElementById("duplicateRows").textContent=monitor.duplicate_count;
 document.getElementById("gapRows").textContent=monitor.gap_count;
 document.getElementById("dataAge").textContent=monitor.age_seconds<60?monitor.age_seconds.toFixed(0)+" sec":(monitor.age_seconds/60).toFixed(1)+" min";
 const healthy=monitor.external_state==="ONLINE"&&monitor.internal_state==="ONLINE"&&!monitor.data_stale&&monitor.completeness>=95&&monitor.duplicate_count===0;
 const health=document.getElementById("monitorHealth");
 health.textContent=healthy?"HEALTHY":"CHECK";
 health.className="stat-value "+(healthy?"good-text":"warn-text");
 document.getElementById("reliabilityNote").textContent=
  `Checks use ${monitor.raw_count} raw rows and ${monitor.valid_count} complete valid rows. A large gap is a timestamp interval greater than ${monitor.expected_gap.toFixed(0)} seconds. Data completeness is the share of rows with plausible values for all four measurements.`;
}

function renderAll(){
 const conditions=currentConditions();
 alertHistory=updateAlertHistory(conditions);
 renderTemperatures();
 document.getElementById("overviewAlerts").innerHTML=alertsHTML(conditions);
 document.getElementById("allAlerts").innerHTML=alertsHTML(conditions);
 document.getElementById("deviceStatus").innerHTML=statusHTML();
 document.getElementById("liveBadge").textContent=
  monitor.external_state==="ONLINE"&&monitor.internal_state==="ONLINE"&&!monitor.data_stale
  ?"● LIVE MONITORING":"● CHECK SENSOR STATUS";
 document.getElementById("liveBadge").classList.toggle("warning",monitor.external_state!=="ONLINE"||monitor.internal_state!=="ONLINE"||monitor.data_stale);
 renderSensorHealth();renderAlertHistory();renderTable();renderAnalytics();
 drawChart("temperature","et","it");drawChart("tempSmall","et","it");drawChart("humidity","eh","ih");
 drawChart("analyticsTemp","et","it");drawChart("analyticsHumidity","eh","ih");drawChart("analyticsDiff","et","it");
}

document.querySelectorAll(".nav-item[data-page]").forEach(item=>{
 item.addEventListener("click",()=>{
  document.querySelectorAll(".nav-item").forEach(x=>x.classList.remove("active"));
  document.querySelectorAll(".page").forEach(x=>x.classList.remove("active"));
  item.classList.add("active");const page=item.dataset.page;
  document.getElementById(page).classList.add("active");
  document.getElementById("pageTitle").textContent=page==="settings"?"System Settings":page.charAt(0).toUpperCase()+page.slice(1);
  renderAll();
 });
});

function downloadFile(content,name,type){
 const blob=new Blob([content],{type});const url=URL.createObjectURL(blob);
 const a=document.createElement("a");a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(url),1000);
}
function csvCell(value){const text=String(value);return '"'+text.replace(/"/g,'""')+'"';}
function downloadCSV(){
 const headers=["Timestamp","External Temperature (°C)","External Humidity (%)","Internal Temperature (°C)","Internal Humidity (%)"];
 const rows=readings.map(r=>[r.time,r.et,r.eh,r.it,r.ih]);
 const csv=[headers,...rows].map(row=>row.map(csvCell).join(",")).join("\r\n");
 downloadFile("\uFEFF"+csv,"SkynovaX_Data.csv","text/csv;charset=utf-8");
}
function downloadSummary(){
 const summary=[
  ["SkynovaX Environmental Summary"],["Temperature display unit",unit()],["Valid readings",readings.length],
  ["Average external temperature",fmt(avg("et"))+" "+unit()],["Minimum external temperature",fmt(minVal("et"))+" "+unit()],["Maximum external temperature",fmt(maxVal("et"))+" "+unit()],
  ["Average internal temperature",fmt(avg("it"))+" "+unit()],["Minimum internal temperature",fmt(minVal("it"))+" "+unit()],["Maximum internal temperature",fmt(maxVal("it"))+" "+unit()],
  ["Average external humidity",avg("eh").toFixed(2)+"%"],["Average internal humidity",avg("ih").toFixed(2)+"%"],
  ["Data completeness",monitor.completeness+"%"],["Invalid rows",monitor.invalid_count],["Duplicate timestamps",monitor.duplicate_count],["Large data gaps",monitor.gap_count],
  ["External sensor state",monitor.external_state],["Internal sensor state",monitor.internal_state],["First valid record",readings[0].time],["Latest valid record",latest.time]
 ];
 const csv=summary.map(row=>row.map(csvCell).join(",")).join("\r\n");
 downloadFile("\uFEFF"+csv,"SkynovaX_Summary.csv","text/csv;charset=utf-8");
}

loadSettings();
renderAll();
window.addEventListener("resize",()=>renderAll());
</script>
</body>
</html>
"""

    replacements = {
        "__DATA__": data_json,
        "__MONITOR__": monitor_json,
        "__ET__": f"{ext_t:.2f}",
        "__EH__": f"{ext_h:.2f}",
        "__IT__": f"{int_t:.2f}",
        "__IH__": f"{int_h:.2f}",
        "__REFRESH__": str(monitor["refresh_seconds"]),
    }
    for key, value in replacements.items():
        html = html.replace(key, str(value))

    components.html(html, height=1450, scrolling=True)


# The selector is a Streamlit control because the refresh interval must reach
# Python's CSV-reading loop. This makes the selected value control real backend
# polling, rather than only changing a label or a browser-side timer.
control_col, info_col = st.columns([1.2, 5.8], vertical_alignment="center")
with control_col:
    refresh_seconds = st.selectbox(
        "LIVE DATA REFRESH",
        options=[2, 3, 5, 10],
        index=1,
        key="skynovax_refresh_interval",
    )
with info_col:
    st.markdown(
        f"<div style='padding-top:23px;color:#8191a6;font-size:11px;'>"
        f"Backend polling is set to every <b style='color:#9fc9ff'>{refresh_seconds} seconds</b>. "
        "This controls how often the CSV is read for new sensor data.</div>",
        unsafe_allow_html=True,
    )


@st.fragment(run_every=refresh_seconds)
def live_dashboard():
    try:
        df, monitor = load_sensor_data(refresh_seconds)
        dashboard(df, monitor)
    except FileNotFoundError as error:
        st.error(str(error))
        st.info(
            "Place SkynovaX_Baseline.csv in the same folder as this dashboard file."
        )
    except ValueError as error:
        st.warning(str(error))
    except Exception as error:
        st.error(f"Dashboard error: {error}")


live_dashboard()
