import React, { useState } from "react";
import API from "../api";
import "./PlatformSync.css";

const PlatformSync = () => {
  const token = localStorage.getItem("token");

  const [platforms, setPlatforms] = useState([]);
  const [search, setSearch] = useState("");
  const [results, setResults] = useState([]);
  const [selectedProducts, setSelectedProducts] = useState([]);
  const [loading, setLoading] = useState(false);

  // ================= PLATFORM SELECT =================
  const handlePlatformChange = (e) => {
    const value = e.target.value;

    setPlatforms((prev) =>
      prev.includes(value)
        ? prev.filter((p) => p !== value)
        : [...prev, value]
    );
  };

  // ================= SEARCH =================
  const handleSearch = async () => {
    try {
      if (!search) {
        alert("Enter search text");
        return;
      }

      const res = await API.get(`/products?search=${search}`);
      setResults(res.data);
    } catch (err) {
      console.error(err);
      alert("Error fetching products");
    }
  };

  // ================= SELECT PRODUCT =================
  const toggleSelect = (product) => {
    const exists = selectedProducts.find((p) => p.id === product.id);

    if (exists) {
      setSelectedProducts(
        selectedProducts.filter((p) => p.id !== product.id)
      );
    } else {
      setSelectedProducts([...selectedProducts, product]);
    }
  };

  // ================= PUSH =================
  const handlePush = async () => {
    try {
      if (!platforms.includes("shopify") && !platforms.includes("telegram")) {
        alert("Select at least one platform");
        return;
      }

      if (selectedProducts.length === 0) {
        alert("Select at least one product");
        return;
      }

      setLoading(true);

      // ✅ SHOPIFY PUSH
      if (platforms.includes("shopify")) {
        for (let p of selectedProducts) {
          await API.post(`/shopify/push/${p.id}`, {}, {
            headers: { Authorization: `Bearer ${token}` }
          });
        }
      }

      // ✅ TELEGRAM PUSH (🔥 NEW)
      if (platforms.includes("telegram")) {
        const product_ids = selectedProducts.map(p => p.id);

        await API.post(`/telegram/push-to-telegram`, product_ids, {
          headers: { Authorization: `Bearer ${token}` }
        });
      }

      alert("✅ Products pushed successfully");

    } catch (err) {
      console.error(err);
      alert("❌ Push failed");
    } finally {
      setLoading(false);
    }
  };

  // ================= BULK PUSH =================
  const handleBulkPush = async () => {
    try {
      if (!platforms.includes("shopify") && !platforms.includes("telegram")) {
        alert("Select at least one platform");
        return;
      }

      if (selectedProducts.length === 0) {
        alert("Select at least one product");
        return;
      }

      setLoading(true);

      const product_ids = selectedProducts.map(p => p.id);

      // ✅ SHOPIFY BULK
      if (platforms.includes("shopify")) {
        await API.post("/shopify/push-multiple", { product_ids }, {
          headers: { Authorization: `Bearer ${token}` }
        });
      }

      // ✅ TELEGRAM BULK (🔥 NEW)
      if (platforms.includes("telegram")) {
        await API.post("/telegram/push-to-telegram", product_ids, {
          headers: { Authorization: `Bearer ${token}` }
        });
      }

      alert("✅ Bulk push successful");

    } catch (err) {
      console.error(err);
      alert("❌ Bulk push failed");
    } finally {
      setLoading(false);
    }
  };

  // ================= BULK UPDATE =================
  const handleBulkUpdate = async () => {
    try {
      if (!selectedProducts.length) {
        alert("Select at least one product");
        return;
      }

      setLoading(true);

      const product_ids = selectedProducts.map(p => p.id);

      // ✅ SHOPIFY UPDATE
      if (platforms.includes("shopify")) {
        await API.put("/shopify/update", { product_ids }, {
          headers: { Authorization: `Bearer ${token}` }
        });
      }

      // ✅ TELEGRAM UPDATE (🔥 NEW)
      if (platforms.includes("telegram")) {
        for (let id of product_ids) {
          await API.put(`/telegram/update-to-telegram/${id}`, {}, {
            headers: { Authorization: `Bearer ${token}` }
          });
        }
      }

      alert("✅ Bulk update successful");

    } catch (err) {
      console.error(err);
      alert("❌ Bulk update failed");
    } finally {
      setLoading(false);
    }
  };

  // ================= BULK DELETE =================
  const handleBulkDelete = async () => {
  try {
    if (!selectedProducts.length) {
      alert("Select at least one product");
      return;
    }

    setLoading(true);

    const product_ids = selectedProducts.map(p => p.id);

    // ================= TELEGRAM DELETE =================
    if (platforms.includes("telegram")) {
      for (let id of product_ids) {
        await API.delete(`/delete-from-telegram/${id}`);
      }
    }

    // ================= SHOPIFY DELETE (🔥 FIXED) =================
    if (platforms.includes("shopify")) {
      await API.delete("/shopify/delete", {
        data: { product_ids }
      });
    }

    // ✅ DO NOT REMOVE FROM DB/UI
    setSelectedProducts([]);

    alert("✅ Deleted from selected platforms only");

  } catch (err) {
    console.error(err);
    alert("❌ Delete failed");
  } finally {
    setLoading(false);
  }
};

  return (
    <div className="platform-container">

      <h2>Bulk Product Upload</h2>

      {/* ================= PLATFORM ================= */}
      <div className="platform-box">
        <label>
          <input type="checkbox" value="shopify"
            checked={platforms.includes("shopify")}
            onChange={handlePlatformChange}
          />
          Shopify
        </label>

        {/* ✅ TELEGRAM ADDED */}
        <label>
          <input type="checkbox" value="telegram"
            checked={platforms.includes("telegram")}
            onChange={handlePlatformChange}
          />
          Telegram
        </label>

        <label>
          <input type="checkbox" value="amazon"
            checked={platforms.includes("amazon")}
            onChange={handlePlatformChange}
          />
          Amazon
        </label>

        <label>
          <input type="checkbox" value="facebook"
            checked={platforms.includes("facebook")}
            onChange={handlePlatformChange}
          />
          Facebook
        </label>

        <label>
          <input type="checkbox" value="lazada"
            checked={platforms.includes("lazada")}
            onChange={handlePlatformChange}
          />
          Lazada
        </label>
      </div>

      {/* ================= SEARCH ================= */}
      <div className="search-box">
        <input
          type="text"
          placeholder="Type product name..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <button onClick={handleSearch}>Search</button>
      </div>
      
      {/* ================= SELECTED PRODUCTS ================= */}
      {selectedProducts.length > 0 && (
        <div className="selected-box">
          <h4>Selected Products ({selectedProducts.length})</h4>

          <div className="selected-list">
            {selectedProducts.map((p) => {

              const image =
                p?.image_url && p.image_url.startsWith("http")
                  ? p.image_url
                  : p?.image_url
                  ? `http://127.0.0.1:8000/${p.image_url.replace(/^\/+/, "")}`
                  : "https://via.placeholder.com/50";
              const sku = p?.sku || "N/A";

              return (
                <div key={p.id} className="selected-card">
                  <img src={image} alt={p.name} />

                  <div className="selected-info">
                    <strong>{p.name}</strong>
                    <small>SKU: {sku}</small>
                  </div>

                  <button onClick={() => toggleSelect(p)}>✖</button>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ================= ACTION BUTTONS ================= */}
      <div className="action-buttons">
        <button className="blue" onClick={handleBulkPush}>
          Bulk Upload
        </button>

        <button className="green" onClick={handleBulkUpdate}>
          Bulk Update
        </button>

        <button className="red" onClick={handleBulkDelete}>
          Bulk Delete
        </button>
      </div>

      {/* ================= RESULTS ================= */}
      {results.length > 0 && (
        <div className="results-box">
          {results.map((p) => (
            <div key={p.id} className="product-row">
              <input
                type="checkbox"
                checked={selectedProducts.some(sp => sp.id === p.id)}
                onChange={() => toggleSelect(p)}
              />
              <span>{p.name}</span>
            </div>
          ))}
        </div>
      )}

    </div>
  );
};

export default PlatformSync;