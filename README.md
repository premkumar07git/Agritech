# 🌱 AgriTech AI + IoT + LLM Advisory Platform

## 🚀 Overview
AgriTech is a full‑stack AI + IoT platform that empowers farmers with **data‑driven agricultural decisions**. It integrates **five machine learning, deep learning, and computer vision models** with **IoT sensors** and an **LLM/RAG advisory layer** to deliver actionable, farmer‑friendly guidance.

---

## 🧠 Core Features
- **Crop Recommendation (ML, .pkl)** → Suggests best crop based on NPK, pH, rainfall, humidity.
- **Yield Prediction (ML, .pkl)** → Estimates expected yield (tons/ha).
- **Soil Classification (DL, .h5)** → Identifies soil type from images.
- **Plant Disease Detection (DL, .h5)** → Detects crop leaf diseases.
- **Pest Detection (YOLOv8, .pt)** → Identifies pests using computer vision.
- **IoT Sensor Integration** → Real‑time soil moisture, pH, NPK, temperature, humidity.
- **LLM/RAG Advisory** → Converts raw predictions into enhanced farmer guidance with ICAR/FAO knowledge base.
- **Interactive Q&A** → Farmers can ask questions and receive contextual answers in Tamil/Hindi/English.

---

## 🏗️ System Flow
1. **Sensors + Farmer Input** → Soil data, crop info, images.
2. **Models Predict** → Crop, yield, soil type, disease, pest.
3. **Fusion Layer** → Collects outputs into structured JSON.
4. **LLM/RAG Advisory** → Enhances predictions with guidelines.
5. **Farmer Dashboard** → Displays results, charts, and advisory.
6. **Interactive Q&A** → Farmers ask questions, system replies with context‑aware advice.

---

## 🔐 Authentication
- Secure login/signup with hashed passwords.
- JWT‑based authentication for protected routes.

---

## 📡 API Endpoints
- `POST /signup` → Register user  
- `POST /login` → Authenticate user  
- `POST /predict/crop` → Crop recommendation  
- `POST /predict/yield` → Yield prediction  
- `POST /predict/soil` → Soil classification  
- `POST /predict/disease` → Plant disease detection  
- `POST /predict/pest` → Pest detection  

---

## ⚡ Unique Value
- **Multi‑Model Fusion** → ML + DL + CV + IoT in one platform.  
- **LLM/RAG Advisory** → Predictions enhanced into farmer‑friendly guidance.  
- **Interactive Q&A** → Farmers can ask questions beyond predictions.  
- **Regional Language Support** → Advice delivered in Tamil/Hindi.  
- **Judge‑Ready** → End‑to‑end system, not just isolated models.  

---

## 🎯 Vision
AgriTech is more than a prediction engine. It is a **decision‑making assistant for farmers**, combining soil sensors, datasets, pest/disease detection, and an LLM advisory layer. From **what crop to grow, expected yield, and how to protect crops**, the system delivers **end‑to‑end agricultural intelligence** in a single platform.

---

## 🛠️ Tech Stack
- **Frontend:** HTML, CSS, JavaScript  
- **Backend:** FastAPI  
- **Database:** SQLite  
- **Models:** Scikit‑Learn, TensorFlow/Keras, YOLOv8  
- **LLM/RAG:** Hugging Face, LangChain  
- **IoT:** ESP32, Soil Moisture, pH, NPK, DHT22 sensors  

---

## 📌 Future Enhancements
- Deploy on Render/AWS/Railway.  
- Add prediction history with charts.  
- Expand advisory with multilingual support.  
- Integrate weather APIs for rainfall forecasting.  

---

## 👨‍💻 Author
**Premkumar**  
Passionate about building judge‑friendly, modular AI systems that bridge **technical depth with farmer‑centric clarity**.
