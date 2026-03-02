# Vehicle Telemetry Monitoring System

## Overview
This project is a vehicle telemetry backend system that collects vehicle data such as speed, temperature, and battery level. The system stores data in a database and provides analytics including alerts and performance monitoring.

## Features
- Store vehicle telemetry data
- Overheating detection
- Low battery alerts
- Average speed calculation
- Battery trend analysis

## Tech Stack
- FastAPI
- SQLite
- SQLAlchemy

## How to Run
pip install -r requirements
python -m uvicorn vehicle:app --reload