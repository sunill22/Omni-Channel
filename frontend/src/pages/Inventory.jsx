import React, { useEffect, useState } from "react";
import API from "../api";

const Inventory = () => {
  const [data, setData] = useState([]);
  const [search, setSearch] = useState("");

  // ================= FETCH PRODUCTS =================
  const fetchInventory = async () => {
    try {
      const res = await API.get("/products");
      setData(res.data);
    } catch (err) {
      console.error(err);
      alert("Failed to load inventory");
    }
  };

  useEffect(() => {
    fetchInventory();
  }, []);

  // ================= FILTER =================
  const filtered = data.filter((p) =>
    p.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div>
      <h2 style={{ marginBottom: "20px" }}>Inventory Management</h2>

      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          marginBottom: "20px",
        }}
      >
        <div>
          <button className="btn btn-primary">+ Add Inventory</button>
          <button className="btn btn-light" style={{ marginLeft: "10px" }}>
            Filter Stock
          </button>
        </div>

        <input
          type="text"
          placeholder="Search..."
          className="form-control"
          style={{ width: "250px" }}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      <div
        style={{
          background: "#fff",
          borderRadius: "10px",
          padding: "20px",
          boxShadow: "0 2px 10px rgba(0,0,0,0.05)",
        }}
      >
        <table className="table">
          <thead>
            <tr>
              <th>Product</th>
              <th>Variant</th>
              <th>Stock</th>
              <th>Price</th>
              <th>Platforms</th>
              <th>Updated</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            {filtered.map((p) =>
              p.variants?.map((v) => (
                <tr key={v.id}>
                  
                  {/* ✅ PRODUCT IMAGE + NAME */}
                  <td style={{ display: "flex", alignItems: "center", gap: "10px" }}>
                    <img
                      src={p.image_url || "https://via.placeholder.com/40"}
                      alt="product"
                      style={{
                        width: "40px",
                        height: "40px",
                        borderRadius: "6px",
                        objectFit: "cover",
                      }}
                    />
                    {p.name}
                  </td>

                  {/* VARIANT */}
                  <td>
                    {v.variant_name}: {v.variant_value}
                  </td>

                  {/* STOCK */}
                  <td>{v.stock}</td>

                  {/* PRICE */}
                  <td>₹ {v.price}</td>

                  {/* ✅ PLATFORMS FIX */}
                  <td>
                    {p.shopify_product_id && (
                      <span
                        style={{
                          background: "green",
                          color: "#fff",
                          padding: "4px 8px",
                          borderRadius: "5px",
                          marginRight: "5px",
                        }}
                      >
                        Shopify
                      </span>
                    )}

                    {p.telegram_message_id && (
                      <span
                        style={{
                          background: "#0088cc",
                          color: "#fff",
                          padding: "4px 8px",
                          borderRadius: "5px",
                          marginRight: "5px",
                        }}
                      >
                        Telegram
                      </span>
                    )}

                    {!p.shopify_product_id &&
                      !p.telegram_message_id && (
                        <span style={{ color: "red" }}>
                          ❌ Not Synced
                        </span>
                      )}
                  </td>

                  {/* ✅ UPDATED FIX */}
                  <td>
                    {p.updated_at
                      ? new Date(p.updated_at).toLocaleString()
                      : "--"}
                  </td>

                  {/* ACTION */}
                  <td>
                    <button className="btn btn-sm btn-outline-primary">
                      Edit
                    </button>
                  </td>

                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Inventory;