import React from "react";
import InputForm from "./components/InputForm";

export default function App() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gradient-to-br from-gray-900 via-black to-gray-800 text-gray-100 px-4">
      {/* Header */}
      <div className="text-center mb-10">
        <h1 className="text-4xl font-bold text-green-400 mb-2">
          Cyber Threat Detection
        </h1>
        <p className="text-gray-400 text-lg">
          Detect the threat, defeat the attack.
        </p>
      </div>

      {/* Centered Card Section */}
      <div className="w-full max-w-5xl flex justify-center">
        <div className="card w-full md:w-4/5 lg:w-3/4">
          <InputForm />
        </div>
      </div>
    </div>
  );
}
