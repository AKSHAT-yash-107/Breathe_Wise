# 🌍 BreatheWise — Urban Air Quality Assistant

**Understand the air around you. Make healthier decisions.**

BreatheWise is an urban air quality assistant that helps users understand current air pollution conditions, explore hourly air quality trends, and receive lifestyle-aware recommendations based on their location and household profile.

Built with **React, TypeScript, FastAPI, Open-Meteo, and Google Gemini**, the application combines real-time environmental data with AI-powered insights to make air quality information more practical and accessible.

---

## 📸 Application Screenshots

<!-- Add your screenshots to the screenshots/ directory -->

### Dashboard
![BreatheWise Dashboard](Screenshots/Dashboard.png)



### Health Insights
![BreatheWise Health Insights](Screenshots/HealthInsights.png)

---

## 🎯 Problem Statement

Air quality information is often presented through technical pollutant measurements and numerical indices that are difficult for everyday users to interpret.

Knowing that the Air Quality Index is high is useful, but people also need to understand:

- What does the current air quality mean?
- How might pollution levels change throughout the day?
- What precautions should they take?
- How should recommendations differ based on their lifestyle and household?

BreatheWise addresses this gap by transforming environmental data into understandable insights and actionable recommendations.

---

## ✨ Key Features

- **Location-Based Air Quality:** Retrieve air quality information for a selected city.
- **Pollutant Monitoring:** View important air quality indicators, including PM2.5 and PM10.
- **Hourly Forecast:** Explore hourly AQI trends to understand how conditions change throughout the day.
- **Personalized Insights:** Generate recommendations based on lifestyle and household information.
- **AI-Powered Analysis:** Integrate Google Gemini to enhance the recommendation experience.
- **City Comparison:** Compare air quality across locations.
- **Responsive Dashboard:** Access air quality information through a modern React-based interface.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User] --> B[React + TypeScript Frontend]
    B --> C[FastAPI Backend]

    C --> D[Geocoding / Location Resolution]
    C --> E[Open-Meteo Air Quality API]
    C --> F[Google Gemini]

    D --> E
    E --> G[Environmental Data Processing]
    G --> H[Air Quality Analysis]
    H --> F
    F --> I[Personalized Recommendations]

    H --> J[API Response]
    I --> J
    J --> B
```

### Data Flow

1. The user selects a city and provides lifestyle and household information.
2. The frontend sends a request to the FastAPI backend.
3. The backend retrieves the relevant location and air quality data.
4. Environmental measurements are processed into a structured response.
5. The analysis and recommendation layer generates relevant insights.
6. The frontend presents the results through the dashboard and visualizations.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS, shadcn/ui |
| Data Visualization | Recharts |
| Backend | Python, FastAPI |
| Environmental Data | Open-Meteo Air Quality API |
| AI Integration | Google Gemini |
| API Communication | HTTP / REST |

---

## 🔌 API Endpoints

The backend exposes the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check backend health |
| GET | `/api/analyze` | Retrieve and analyze air quality for a city |
| GET | `/api/compare` | Compare air quality across locations |

### Analyze Endpoint

```http
GET /api/analyze?city=Bhubaneswar&lifestyle=active&household=family
```

The response includes:

- `location` — Resolved location information.
- `current` — Current air quality measurements.
- `hourly` — Hourly AQI, PM2.5, and PM10 data.
- `profile` — User profile information.
- `trend` — Air quality trend information.
- `advice` — Generated recommendations.
- `ai_used` — Indicates whether AI was used.
- `source` — Data source information.

---

## 🚀 Getting Started

### Prerequisites

Make sure you have installed:

- Python 3.10+
- Node.js and npm
- Git
- A Google Gemini API key (if using Gemini-powered functionality)

### 1. Clone the Repository

```bash
git clone https://github.com/AKSHAT-yash-107/Breathe_Wise.git

cd Breathe_Wise
```

### 2. Set Up the Backend

```bash
cd backend

python -m venv .venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables in your backend environment file. For example:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Start the FastAPI application using the module containing your FastAPI `app` instance:

```bash
uvicorn <module_name>:app --reload
```

Replace `<module_name>` with the actual Python module name in your backend.

### 3. Set Up the Frontend

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

Open the local URL displayed by Vite in your terminal.

---

## 📁 Project Structure

```text
Breathe_Wise/
│
├── backend/
│   ├── ...
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── ...
│   │   └── App.tsx
│   ├── package.json
│   └── ...
│
├── screenshots/
│   ├── dashboard.png
│   ├── forecast.png
│   └── health-insights.png
│
├── .gitignore
└── README.md
```

---

## 🌐 Data Source

BreatheWise uses the **Open-Meteo Air Quality API** to retrieve environmental data.

- Air quality measurements
- Pollutant concentration data
- Hourly forecast information

Data availability and forecast coverage depend on the external API.

---

## 🔮 Future Improvements

- Interactive historical air quality analysis.
- More detailed pollutant-level health insights.
- Improved AI-generated recommendations with clearer explanations.
- Additional location comparison and discovery capabilities.
- Notifications for significant changes in air quality.
- Expanded environmental data sources.

---

## 👨‍💻 Author

**Akshat Shrivastav**

B.Tech Computer Science and Engineering

GitHub: [AKSHAT-yash-107](https://github.com/AKSHAT-yash-107)

---

## 📄 License

This project is intended for educational and portfolio purposes. 

---

**BreatheWise — Turning air quality data into informed everyday decisions.**
