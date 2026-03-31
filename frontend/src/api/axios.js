import axios from "axios";

const API = axios.create({
  baseURL: "http://127.0.0.1:8001", // auth service
});

export const resumeAPI = axios.create({
  baseURL: "http://127.0.0.1:8002", // resume service
});

// Attach token automatically
resumeAPI.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default API;