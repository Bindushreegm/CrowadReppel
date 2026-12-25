# CrowdRipple
### Predictive Analysis and Intervention Simulation for Bus Crowding and Delay Propagation

## 1. Project Overview

CrowdRipple is a smart public transport analysis and decision-support application focused on Ballari city, Karnataka.

It analyses passenger occupancy, bus crowding and delay propagation to help understand transport service conditions.

The application also simulates possible interventions to compare their estimated impact on delays.

## 2. Problem Statement

Bus delays can increase passenger waiting times and crowding at subsequent stops.

Without proper analysis, transport authorities may find it difficult to understand how delays spread across a route.

CrowdRipple aims to provide a simple analytical platform to study these problems.

## 3. Project Objectives

- Analyse passenger occupancy.
- Identify crowded buses and stops.
- Estimate passenger-service-related delays.
- Study delay propagation across stops.
- Compare baseline and intervention scenarios.
- Provide useful information through passenger and authority interfaces.

## 4. Main Modules

### Module 1: Transport Data Collection & Validation
Collects and organises geographical transport information and validates datasets.

### Module 2: Occupancy & Crowding Analysis
Calculates passenger occupancy and classifies crowding levels.

### Module 3: Delay Propagation & Intervention Simulation
Estimates additional delays and compares baseline and intervention scenarios.

### Module 4: Passenger Portal
Provides a passenger-facing interface for exploring available transport information.

### Module 5: Authority Dashboard & Integration
Combines project modules and displays analytical results through an interactive dashboard.

## 5. Technology Stack

- Programming Language: Python
- Data Analysis: Pandas
- Application Framework: Streamlit
- Data Visualisation: Plotly
- Data Storage: CSV files
- Version Control: Git and GitHub
- Geographical Data Source: OpenStreetMap

## 6. Project Structure

```text
CrowdRipple/
│
├── app.py
├── pages/
│   ├── authority.py
│   └── passenger.py
│
├── data/
│   ├── stops.csv
│   ├── routes.csv
│   ├── route_stops.csv
│   ├── passenger_counts.csv
│   └── bus_events.csv
│
├── src/
│   ├── data_loader.py
│   ├── data_validation.py
│   ├── occupancy.py
│   ├── crowding.py
│   ├── delay_analysis.py
│   ├── propagation.py
│   ├── interventions.py
│   └── crowd_delay.py
│
├── tests/
└── README.md
```

*The structure above represents the intended project organisation; update it if the final repository differs.*

## 7. Data Accuracy and Limitations

- Mapped geographical information is not proof of an active bus service.
- Simulated passenger counts are not actual field observations.
- Estimated delays and intervention results depend on model assumptions.
- The application should distinguish verified, unverified and simulated information.

## 8. Expected Outcome

An interactive application demonstrating transport data analysis, crowding identification, delay propagation and intervention comparison for the Ballari public transport context.

## 9. Project Scope

Academic BTech project – Computer Science and Engineering (Data Science).

**Location:** Ballari, Karnataka, India.

**Project Name:** CrowdRipple
