# ☕ Starbucks Smart Sales Analytics & Automation System

A visually rich, interactive analytics dashboard built for Starbucks sales data using **Streamlit**, **Plotly**, **SQLite**, and **OpenWeatherMap API**.

This project was developed as part of the *Coding for Business* course (Group 7) and implements the full system described in the report — KPI automation, database management, API integration, and interactive visual dashboards.

---

## 📁 Project Structure

```
starbucks_analytics/
├── app.py               # Main Streamlit dashboard application
├── database.py           # SQLite DB creation, Excel data loader
├── kpi.py                # KPI calculations & analytics functions
├── weather_api.py         # OpenWeatherMap API + mock fallback
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── starbucks.db           # Auto-generated SQLite database (on first run)
└── ../Dataset.xlsx         # Source dataset (read from parent directory)
```

---

## 🚀 How to Run

### 1. Prerequisites
- Python 3.10+
- The `Dataset.xlsx` file must be in the parent directory (`../Dataset.xlsx` relative to the project)

### 2. Install Dependencies
```bash
cd starbucks_analytics
pip install -r requirements.txt
```

### 3. Launch the Dashboard
```bash
streamlit run app.py
```

The app opens at **http://localhost:8501** in your browser.

---

## 🧠 What It Does

### KPI Cards (Header)
- **Total Revenue** — sum of all sales ($259.90 in sample data)
- **Average Order Value** — revenue ÷ number of orders ($13.00)
- **Customer Retention Rate** — % of returning customers (11.11%)
- **Sales Growth Rate** — period-over-period comparison (+15.51%)

### Secondary Metrics
- Total products, stores, customers, and inventory turnover ratio

### Interactive Tabs

| Tab | Content |
|-----|---------|
| 📊 **Sales Trends** | Daily revenue area chart, category pie chart, payment method & weather impact bar charts |
| 🏪 **Store & Product** | Revenue by store, orders by store, horizontal product performance bar chart |
| 👥 **Customers** | Purchase frequency histogram, top customers by spend, retention metrics |
| 📋 **Raw Data** | Filterable data table with CSV download |

### Sidebar Filters
- Store location, product category, weather condition, and date range

### Weather API Integration
- Enter an **OpenWeatherMap API key** (free at openweathermap.org) to fetch live weather
- Without a key, mock data is used with sample temperatures/conditions
- Generates business insights like "Hot weather → promote cold beverages"

---

## 🛠 Customization

### Use Your Own Dataset
Edit `database.py` — modify `load_data_from_excel()` to point to your Excel file path and adjust column mappings.

### Add New KPIs
Open `kpi.py` and add calculation functions. Update `calculate_all_kpis()` dict, then add card rendering in `app.py`.

### Style Changes
Edit the CSS color variables at the top of `app.py`:
```python
STARBUCKS_GREEN = "#006241"
STARBUCKS_ACCENT = "#D4A843"
BG_DARK = "#1E1E1E"
```

### Weather API
Get a free key from https://openweathermap.org/api and enter it in the dashboard sidebar.
Without a key, the app falls back to realistic mock data for Seoul, Busan, Incheon, and Daegu.

---

## 📊 Key Calculations

| KPI | Formula | Sample Value |
|-----|---------|-------------|
| Average Order Value | Total Sales ÷ Total Orders | $13.00 |
| Customer Retention Rate | (Returning ÷ Total Customers) × 100 | 11.11% |
| Inventory Turnover | Units Sold ÷ Avg Inventory | 7.0x |
| Sales Growth Rate | ((Current - Previous) ÷ Previous) × 100 | +15.51% |

---

## 🔧 Tech Stack

- **Streamlit** — web-based dashboard framework
- **Plotly** — interactive charts (area, bar, pie, histogram)
- **SQLite** — lightweight relational database
- **Pandas** — data processing & analysis
- **OpenWeatherMap API** — external weather data integration
- **OpenPyXL** — Excel file reading

---

## 👥 Group 7

- Neelam Kumari Sunar (Team Leader) — 2317245
- Gurung Aashish — 2317199
- Dhiraj Rai — 2317215
- Neupane Raj — 2317203
- Dahal Sagar — 2317207

*Coding for Business · Prof. Richard · May 2026*
