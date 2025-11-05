import React, { useState } from "react";
import axios from "axios";

const InputForm = () => {
  const [formData, setFormData] = useState({
    packet_length: "",
    duration: "",
    source_port: "",
    destination_port: "",
    bytes_sent: "",
    bytes_received: "",
    flow_packets: "",
    total_forward_packets: "",
    total_backward_packets: "",
    sub_flow_forward_bytes: "",
    sub_flow_backward_bytes: "",
  });

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      const response = await axios.post("http://127.0.0.1:5002/predict", formData);
      setResult(response.data);
    } catch (error) {
      console.error(error);
      setResult({ prediction: "Error", probability: "N/A" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full">
      <h2 className="text-2xl font-bold mb-6 text-green-400 text-center">
        Network Data Input
      </h2>

      {/* Form Grid */}
      <form
        onSubmit={handleSubmit}
        id="model-input-form"
        className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-6"
      >
        {[
          { label: "Packet Length", name: "packet_length" },
          { label: "Duration", name: "duration" },
          { label: "Source Port", name: "source_port" },
          { label: "Destination Port", name: "destination_port" },
          { label: "Bytes Sent", name: "bytes_sent" },
          { label: "Bytes Received", name: "bytes_received" },
          { label: "Flow Packets/s", name: "flow_packets" },
          { label: "Total Forward Packets", name: "total_forward_packets" },
          { label: "Total Backward Packets", name: "total_backward_packets" },
          { label: "Sub Flow Forward Bytes", name: "sub_flow_forward_bytes" },
          { label: "Sub Flow Backward Bytes", name: "sub_flow_backward_bytes" },
        ].map((field) => (
          <div key={field.name} className="w-full">
            <label className="block text-sm font-medium text-gray-300 mb-1">
              {field.label}
            </label>
            <input
              type="number"
              name={field.name}
              value={formData[field.name]}
              onChange={handleChange}
              required
              className="input text-center"
              placeholder={`Enter ${field.label}`}
            />
          </div>
        ))}

        <div className="col-span-full flex justify-center mt-8">
          <button
            type="submit"
            className="btn text-lg px-10 py-3 shadow-md shadow-green-500/30 bg-green-600 hover:bg-green-700 text-white rounded-xl"
          >
            {loading ? "Loading..." : "Predict Threat"}
          </button>
        </div>
      </form>

      {/* Prediction Result */}
      {result && (
        <div className="mt-10 w-full text-center p-6 bg-gray-800 border border-gray-700 rounded-xl">
          <h2 className="text-xl font-semibold text-green-400 mb-3">
            Prediction Result
          </h2>
          {result.error ? (
            <p className="text-red-400">{result.error}</p>
          ) : (
            <p className="text-gray-200 text-lg">
              <strong>Prediction:</strong>{" "}
              <span className="text-green-400 font-semibold">
                {result.prediction}
              </span>
            </p>
          )}
        </div>
      )}
    </div>
  );
};

export default InputForm;
