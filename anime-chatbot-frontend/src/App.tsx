import { useState, useEffect } from "react";
import axios from "axios";
import socket from "./socket"; // Import the WebSocket instance

export default function App() {
  type MessageType = { text: string; type: "user" | "bot" };
  const [messages, setMessages] = useState<MessageType[]>([]);
  const [input, setInput] = useState("");
  const [image, setImage] = useState<File | null>(null);
  const [modifiedImage, setModifiedImage] = useState<string | null>(null);

  useEffect(() => {
    const handleMessage = (data: { message: string }) => {
      setMessages((prev) => [...prev, { text: data.message, type: "bot" }]);
    };

    socket.on("message", handleMessage);

    return () => {
      socket.off("message", handleMessage);
    };
  }, []);

  const sendMessage = () => {
    if (input.trim()) {
      setMessages([...messages, { text: input, type: "user" }]);
      socket.emit("message", input);
      setInput("");
    }
  };

  const handleImageUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    if (event.target.files && event.target.files.length > 0) {
      setImage(event.target.files[0]);
    }
  };

  const modifyImage = async () => {
    if (!image) return alert("Please upload an image.");

    const formData = new FormData();
    formData.append("file", image);
    formData.append("prompt", input);

    try {
      const response = await axios.post("http://127.0.0.1:8000/modify-image", formData);
      setModifiedImage(`data:image/png;base64,${response.data.modified_image}`);
    } catch (error) {
      alert("Image modification failed.");
    }
  };

  return (
    <div className="flex flex-col items-center p-6 bg-gray-900 text-white min-h-screen">
      <h1 className="text-2xl font-bold mb-4">Anime Image Chatbot</h1>
      <div className="w-full max-w-md bg-gray-800 p-4 rounded shadow">
        <div className="h-60 overflow-y-auto border-b border-gray-700 mb-4">
          {messages.map((msg, index) => (
            <p key={index} className={msg.type === "user" ? "text-right text-blue-400" : "text-left text-green-400"}>{msg.text}</p>
          ))}
        </div>
        <input className="w-full p-2 text-black" value={input} onChange={(e) => setInput(e.target.value)} placeholder="Type your request..." />
        <button className="w-full mt-2 bg-blue-500 p-2" onClick={sendMessage}>Send</button>
        <input type="file" className="mt-4" onChange={handleImageUpload} />
        <button className="w-full mt-2 bg-green-500 p-2" onClick={modifyImage}>Modify Image</button>
        {modifiedImage && <img className="mt-4 border rounded" src={modifiedImage} alt="Modified" />}
      </div>
    </div>
  );
}
