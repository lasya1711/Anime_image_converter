import { io } from "socket.io-client";

const socket = io("http://127.0.0.1:8000", {
  transports: ["websocket", "polling"],  // Ensure correct transport
  withCredentials: false,  // Avoid CORS issues
  path: "/socket.io/",
  reconnection: true,
  reconnectionAttempts: 5,
  reconnectionDelay: 2000,
});

socket.on("connect", () => {
  console.log("✅ Connected to WebSocket server");
});

socket.on("disconnect", () => {
  console.log("❌ Disconnected from WebSocket server");
});

export default socket;
