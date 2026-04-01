import React, { useEffect, useState } from "react";
import API from "../api";
import "./PublishStatus.css";

const PublishStatus = () => {
  const [data, setData] = useState([]);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    const res = await API.get("/publish-status");
    setData(res.data);
  };

  return (
    <div className="publish-container">
      <h2>📦 Publish Status</h2>

      <table className="publish-table">
        <thead>
          <tr>
            <th>Product</th>
            <th>Platform</th>
            <th>Status</th>
            <th>Platform ID</th>
            <th>Time</th>
          </tr>
        </thead>

        <tbody>
          {data.map((item, i) => (
            <tr key={i}>
              <td>{item.product_name}</td>

              <td>
                <span className="badge platform">
                  {item.platform}
                </span>
              </td>

              <td>
                <span className={`badge ${item.status}`}>
                  {item.status === "synced" ? "Synced ✅" : "Not Synced ❌"}
                </span>
              </td>

              <td>{item.platform_id || "-"}</td>

              <td>
                {new Date(item.time).toLocaleString()}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default PublishStatus;