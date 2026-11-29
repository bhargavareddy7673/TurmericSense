"""
TurmericSense - Digital Twin Subsystem
Industry 4.0 Virtual Field Representation & Bi-Directional Synchronization
"""

import os
import json
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
from src.database import (
    get_digital_twin_state,
    update_digital_twin_state,
    get_zones,
    get_sensor_nodes
)

class AgriculturalDigitalTwin:
    """
    Simulation-based Digital Twin prototype representing the 3 agricultural zones:
    Zone A (North Ridge), Zone B (Center Canal), and Zone C (South Terrace).
    Synchronizes virtual state with SQLite database and generates interactive 2D/3D visualizations.
    """
    
    ZONE_COORDINATES = {
        "Zone A (North Ridge)": {"x": 2.5, "y": 7.5, "z": 45.0, "color": "#1b5e20"},
        "Zone B (Center Canal)": {"x": 5.0, "y": 5.0, "z": 22.0, "color": "#2e7d32"},
        "Zone C (South Terrace)": {"x": 7.5, "y": 2.5, "z": 12.0, "color": "#8d6e63"}
    }
    
    def __init__(self, db_path=None):
        self.db_path = db_path

    def get_synchronized_state(self):
        """Fetches the latest digital twin state from SQLite database."""
        return get_digital_twin_state(db_path=self.db_path)

    def sync_from_telemetry(self, telemetry_data, active_pumps=None):
        """
        Synchronizes digital twin telemetry from simulated IoT nodes and pump states.
        """
        active_pumps = active_pumps or {}
        for node_id, data in telemetry_data.items():
            zone = data["zone"]
            temp = data.get("temperature", 28.0)
            hum = data.get("humidity", 70.0)
            moist = data.get("soil_moisture", 65.0)
            sensor_status = data.get("status", "ONLINE")
            pump_on = active_pumps.get(zone, False)
            
            # Compute composite risk and health index
            risk = "LOW"
            health_idx = 95.0
            health_desc = "Optimal Vegetative Canopy"
            
            if moist < 45.0 or temp > 34.0:
                risk = "HIGH"
                health_idx = max(40.0, moist * 1.2)
                health_desc = "Severe Moisture / Thermal Stress"
            elif hum > 85.0:
                risk = "MEDIUM"
                health_idx = 75.0
                health_desc = "Elevated Fungal Humidity Risk"
            elif moist > 78.0:
                risk = "MEDIUM"
                health_idx = 70.0
                health_desc = "High Moisture / Waterlogging Alert"
                
            updates = {
                "temperature": temp,
                "humidity": hum,
                "soil_moisture": moist,
                "sensor_status": sensor_status,
                "pump_status": "ON" if pump_on else "OFF",
                "disease_risk": risk,
                "health_index": round(health_idx, 1),
                "crop_health": health_desc
            }
            update_digital_twin_state(zone, updates, db_path=self.db_path)

    def create_interactive_2d_map(self):
        """
        Renders an interactive 2D spatial farm layout with status badges,
        zones, irrigation lines, and IoT nodes using Plotly.
        """
        states = {s["zone_name"]: s for s in self.get_synchronized_state()}
        fig = go.Figure()

        # Zone boundaries as shapes
        zone_polys = [
            # Zone A: North Ridge (top)
            {
                "name": "Zone A (North Ridge)",
                "x": [1, 5, 5, 1, 1],
                "y": [6, 6, 9.5, 9.5, 6],
                "color": "rgba(46, 125, 50, 0.25)",
                "border": "#2e7d32",
                "center": (3, 7.8)
            },
            # Zone B: Center Canal (middle)
            {
                "name": "Zone B (Center Canal)",
                "x": [1, 9, 9, 1, 1],
                "y": [3.5, 3.5, 5.5, 5.5, 3.5],
                "color": "rgba(33, 150, 243, 0.20)",
                "border": "#1976d2",
                "center": (5, 4.5)
            },
            # Zone C: South Terrace (bottom)
            {
                "name": "Zone C (South Terrace)",
                "x": [5, 9, 9, 5, 5],
                "y": [0.5, 0.5, 3.0, 3.0, 0.5],
                "color": "rgba(255, 152, 0, 0.25)",
                "border": "#f57c00",
                "center": (7, 1.8)
            }
        ]

        for poly in zone_polys:
            z_name = poly["name"]
            st_data = states.get(z_name, {})
            risk = st_data.get("disease_risk", "LOW")
            moist = st_data.get("soil_moisture", 65.0)
            pump = st_data.get("pump_status", "OFF")
            
            # Dynamic border color based on status
            border_c = poly["border"]
            if risk == "CRITICAL" or moist < 40.0:
                border_c = "#d32f2f"  # Red
            elif risk == "HIGH":
                border_c = "#f57c00"  # Amber
            elif pump == "ON":
                border_c = "#00bcd4"  # Cyan irrigating

            fig.add_trace(go.Scatter(
                x=poly["x"],
                y=poly["y"],
                fill="toself",
                fillcolor=poly["color"],
                line=dict(color=border_c, width=3),
                mode="lines",
                name=z_name,
                hoverinfo="text",
                text=f"<b>{z_name}</b><br>Health: {st_data.get('crop_health', 'N/A')}<br>Moisture: {moist}%<br>Pump: {pump}"
            ))

            # Center annotation marker
            cx, cy = poly["center"]
            status_icon = "🟢" if risk == "LOW" else ("🟡" if risk == "MEDIUM" else "🔴")
            fig.add_annotation(
                x=cx, y=cy,
                text=f"<b>{status_icon} {z_name.split(' ')[0]}</b><br>💧 {moist}% | 🌡️ {st_data.get('temperature', 28)}°C<br>Pump: <b>{pump}</b>",
                showarrow=False,
                bgcolor="rgba(255, 255, 255, 0.85)",
                bordercolor=border_c,
                borderwidth=2,
                font=dict(size=12, color="#212121")
            )

        # Canal waterway line
        fig.add_trace(go.Scatter(
            x=[0.5, 9.5], y=[4.5, 4.5],
            mode="lines",
            line=dict(color="#0288d1", width=4, dash="dot"),
            name="Main Canal Waterway",
            hoverinfo="text",
            text="Primary Irrigation Canal Flow"
        ))

        fig.update_layout(
            title="<b>Digital Twin: 2D Interactive Agricultural Spatial Model</b>",
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 10]),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 10]),
            height=440,
            margin=dict(l=20, r=20, t=50, b=20),
            plot_bgcolor="#f9fbe7",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        return fig

    def create_interactive_3d_terrain(self):
        """
        Renders an interactive 3D virtual terrain model showing topographical elevation
        and microclimate canopy thermal gradient.
        """
        states = {s["zone_name"]: s for s in self.get_synchronized_state()}
        
        # Terrain grid
        x = np.linspace(0, 10, 30)
        y = np.linspace(0, 10, 30)
        X, Y = np.meshgrid(x, y)
        
        # Elevation: North Ridge (high Y) is elevated (Z=30-45), Center Canal (Y=5) is depression (Z=15), South Terrace (low Y) is tiered steps (Z=20)
        Z = 20 + 20 * (Y / 10.0)**1.5 - 10 * np.exp(-((Y - 5.0)**2) / 1.5)
        
        # Color surface by temperature/moisture gradient
        z_a = states.get("Zone A (North Ridge)", {}).get("soil_moisture", 65.0)
        z_b = states.get("Zone B (Center Canal)", {}).get("soil_moisture", 70.0)
        z_c = states.get("Zone C (South Terrace)", {}).get("soil_moisture", 42.0)
        
        surface_color = (
            z_a * (Y >= 6.0) +
            z_b * ((Y >= 3.5) & (Y < 6.0)) +
            z_c * (Y < 3.5)
        )

        fig = go.Figure(data=[
            go.Surface(
                z=Z, x=X, y=Y,
                surfacecolor=surface_color,
                colorscale="Viridis",
                colorbar=dict(title="Soil Moisture %", len=0.7),
                showscale=True,
                lighting=dict(ambient=0.6, diffuse=0.8, roughness=0.5)
            )
        ])

        # Zone Markers
        for z_name, coord in self.ZONE_COORDINATES.items():
            st_data = states.get(z_name, {})
            fig.add_trace(go.Scatter3d(
                x=[coord["x"]],
                y=[coord["y"]],
                z=[coord["z"] + 5],
                mode="markers+text",
                text=[f"<b>{z_name.split(' ')[0]}</b> ({st_data.get('soil_moisture', 60)}%)"],
                textposition="top center",
                marker=dict(size=8, color="#ff5722", symbol="diamond"),
                name=z_name
            ))

        fig.update_layout(
            title="<b>Digital Twin: 3D Topographical Microclimate Model</b>",
            scene=dict(
                xaxis_title="Eastings (X)",
                yaxis_title="Northings (Y)",
                zaxis_title="Elevation (m)",
                camera=dict(eye=dict(x=1.5, y=-1.8, z=1.2))
            ),
            height=460,
            margin=dict(l=20, r=20, t=50, b=20)
        )
        return fig
