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
      const response = await axios.post(
        "http://127.0.0.1:5002/predict",
        formData
      );
      setResult(response.data);
    } catch (error) {
      console.error(error);

      if (error.response && error.response.data) {
        setResult(error.response.data);
      } else {
        setResult({
          prediction: "Backend Error",
          message: "Server not reachable",
        });
      }
    } finally {
      setLoading(false);
    }
  };

  const isAttack =
    result && result.prediction && result.prediction.includes("ATTACK");

  const isInvalid =
    result && result.prediction && result.prediction === "INVALID INPUT";

  return (
    <div className="w-full">
      <h2 className="text-2xl font-bold mb-6 text-green-400 text-center">
        Network Data Input
      </h2>

      {/* FORM */}
      <form
        onSubmit={handleSubmit}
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

      {/* RESULT BOX */}
      {result && (
        <div
          className={`mt-10 w-full text-center p-6 rounded-xl border ${
            isAttack || isInvalid
              ? "bg-red-900/30 border-red-600"
              : "bg-green-900/20 border-green-600"
          }`}
        >
          <h2 className="text-xl font-semibold text-green-400 mb-3">
            Prediction Result
          </h2>

          {/* INVALID INPUT */}
          {isInvalid ? (
            <p className="text-red-400 text-lg font-semibold">
              ⚠️ {result.message}
            </p>
          ) : result.prediction === "Backend Error" ? (
            <p className="text-red-400 text-lg font-semibold">
              ⚠️ {result.message}
            </p>
          ) : (
            <>
              <p className="text-lg mb-2">
                <strong>Prediction:</strong>{" "}
                <span
                  className={`font-semibold ${
                    isAttack || isInvalid ? "text-red-400" : "text-green-400"
                  }`}
                >
                  {result.prediction}
                </span>
              </p>

              {result.attack_type && result.attack_type !== "None" && (
                <p className="text-gray-300 mb-2">
                  <strong>Attack Type:</strong> {result.attack_type}
                </p>
              )}

              {result.severity && result.severity !== "None" && (
                <p className="text-gray-300 mb-2">
                  <strong>Severity:</strong> {result.severity}
                </p>
              )}

              {result.confidence !== undefined && (
                <p className="text-gray-300">
                  <strong>Confidence:</strong> {result.confidence}
                </p>
              )}
            </>
          )}
        </div>
      )}
    </div>
  );
};

export default InputForm;
