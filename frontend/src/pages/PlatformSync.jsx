import React, { useState, useEffect } from "react";
import API from "../api";
import "./PlatformSync.css";

const PlatformSync = () => {
  const token = localStorage.getItem("token");

  const [platforms, setPlatforms] = useState([]);
  const [search, setSearch] = useState("");
  const [results, setResults] = useState([]);
  const [suggestions, setSuggestions] = useState([]); // ✅ NEW
  const [selectedProducts, setSelectedProducts] = useState([]);
  const [loading, setLoading] = useState(false);

  // =========================
  // ✅ LIVE SEARCH (DEBOUNCE)
  // =========================
  useEffect(() => {
    const delayDebounce = setTimeout(async () => {
      if (search.length < 2) {
        setSuggestions([]);
        return;
      }

      try {
        const res = await API.get(`/products?search=${search}`);
        setSuggestions(res.data);
      } catch (err) {
        console.error(err);
      }
    }, 400);

    return () => clearTimeout(delayDebounce);
  }, [search]);

  const handlePlatformChange = (e) => {
    const value = e.target.value;

    setPlatforms((prev) =>
      prev.includes(value)
        ? prev.filter((p) => p !== value)
        : [...prev, value]
    );
  };

  const handleSearch = async () => {
    try {
      if (!search) {
        alert("Enter search text");
        return;
      }

      const res = await API.get(`/products?search=${search}`);
      setResults(res.data);
      setSuggestions([]); // hide dropdown
    } catch (err) {
      console.error(err);
      alert("Error fetching products");
    }
  };

  const refreshProducts = async () => {
    try {
      if (!search) return;

      const res = await API.get(`/products?search=${search}`);
      setResults(res.data);

    } catch (err) {
      console.error(err);
    }
  };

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

  // =========================
  // ✅ CLICK SUGGESTION
  // =========================
  const handleSelectSuggestion = (product) => {
    setSearch(product.name);
    setSuggestions([]);
    setResults([product]);
  };

  // =========================
  // ✅ BULK PUSH
  // =========================
  const handleBulkPush = async () => {
    try {

      if (
        !platforms.includes("shopify") &&
        !platforms.includes("telegram") &&
        !platforms.includes("facebook") &&
        !platforms.includes("WhatsApp") &&
        !platforms.includes("lazada")
      ) {
        alert("Select at least one platform");
        return;
      }

      if (selectedProducts.length === 0) {
        alert("Select at least one product");
        return;
      }

      setLoading(true);

      const product_ids = selectedProducts.map((p) => p.id);

      // =========================
      // SHOPIFY
      // =========================
      if (platforms.includes("shopify")) {

        for (let p of selectedProducts) {

          await API.post(
            `/shopify/push/${p.id}`,
            {},
            {
              headers: {
                Authorization: `Bearer ${token}`,
              },
            }
          );
        }
      }

      // =========================
      // TELEGRAM
      // =========================
      if (platforms.includes("telegram")) {

        await API.post(
          "/telegram/push-to-telegram",
          product_ids,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );
      }

      // =========================
      // FACEBOOK
      // =========================
      
      if (platforms.includes("facebook")) {
        await API.post("/facebook/push-multiple", { product_ids }, {
          headers: { Authorization: `Bearer ${token}` }
        });
      }

      alert("✅ Bulk push successful");

      await refreshProducts();

    } catch (err) {
      console.error(err);
      alert("❌ Bulk push failed");
    } finally {
      setLoading(false);
    }
  };

  // =========================
  // ✅ BULK UPDATE
  // =========================
  const handleBulkUpdate = async () => {
    try {

      if (!selectedProducts.length) {
        alert("Select at least one product");
        return;
      }

      setLoading(true);

      const product_ids = selectedProducts.map((p) => p.id);

      // =========================
      // SHOPIFY
      // =========================
      if (platforms.includes("shopify")) {

        await API.put(
          "/shopify/update",
          { product_ids },
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );
      }

      // =========================
      // TELEGRAM
      // =========================
      if (platforms.includes("telegram")) {

        for (let id of product_ids) {

          await API.put(
            `/telegram/update-to-telegram/${id}`,
            {},
            {
              headers: {
                Authorization: `Bearer ${token}`,
              },
            }
          );
        }
      }

      // =========================
      // FACEBOOK
      // =========================
      if (platforms.includes("facebook")) {
        await API.put("/facebook/bulk-update", { product_ids }, {
          headers: { Authorization: `Bearer ${token}` }
        });
      }

      alert("✅ Bulk update successful");

      await refreshProducts();

    } catch (err) {
      console.error(err);
      alert("❌ Bulk update failed");
    } finally {
      setLoading(false);
    }
  };

  // =========================
  // ✅ BULK DELETE
  // =========================
  const handleBulkDelete = async () => {
    try {

      if (!selectedProducts.length) {
        alert("Select at least one product");
        return;
      }

      setLoading(true);

      const product_ids = selectedProducts.map((p) => p.id);

      // =========================
      // TELEGRAM
      // =========================
      if (platforms.includes("telegram")) {

        await API.post(
          "/telegram/bulk-delete",
          { product_ids }
        );
      }

      // =========================
      // SHOPIFY
      // =========================
      if (platforms.includes("shopify")) {

        await API.delete(
          "/shopify/delete",
          {
            data: { product_ids }
          }
        );
      }

      // =========================
      // FACEBOOK
      // =========================
      if (platforms.includes("facebook")) {
        await API.post("/facebook/bulk-delete", { product_ids }, {
          headers: { Authorization: `Bearer ${token}` }
        });
      }

      setSelectedProducts([]);

      alert("✅ Deleted from selected platforms only");

      await refreshProducts();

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

      <div className="platform-box">

        {["shopify", "telegram", "WhatsApp", "facebook", "lazada"].map((p) => (

          <label key={p}>

            <input
              type="checkbox"
              value={p}
              checked={platforms.includes(p)}
              onChange={handlePlatformChange}
            />

            {p}

          </label>
        ))}

      </div>

      {/* =========================
          🔍 SEARCH WITH DROPDOWN
      ========================= */}
      <div className="search-box" style={{ position: "relative" }}>

        <input
          type="text"
          placeholder="Type product name..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />

        <button onClick={handleSearch}>
          Search
        </button>

        {/* ✅ DROPDOWN */}
        {suggestions.length > 0 && (

          <div className="autocomplete-box">

            {suggestions.map((p) => (

              <div
                key={p.id}
                className="autocomplete-item"
                onClick={() => handleSelectSuggestion(p)}
              >
                {p.name}
              </div>

            ))}

          </div>
        )}

      </div>

      {/* =========================
          SELECTED PRODUCTS
      ========================= */}
      {selectedProducts.length > 0 && (

        <div className="selected-box">

          <h4>
            Selected Products ({selectedProducts.length})
          </h4>

          <div className="selected-list">

            {selectedProducts.map((p) => {

              const image =
                p?.image_url?.startsWith("http")
                  ? p.image_url
                  : p?.image_url
                  ? `http://127.0.0.1:8000/${p.image_url.replace(/^\/+/, "")}`
                  : "https://via.placeholder.com/50";

              return (

                <div key={p.id} className="selected-card">

                  <img src={image} alt={p.name} />

                  <div className="selected-info">
                    <strong>{p.name}</strong>
                  </div>

                  <button onClick={() => toggleSelect(p)}>
                    ✖
                  </button>

                </div>
              );
            })}

          </div>

        </div>
      )}

      {/* =========================
          ACTION BUTTONS
      ========================= */}
      <div className="action-buttons">

        <button
          className="blue"
          onClick={handleBulkPush}
          disabled={loading}
        >
          {loading ? "Processing..." : "Bulk Upload"}
        </button>

        <button
          className="green"
          onClick={handleBulkUpdate}
          disabled={loading}
        >
          {loading ? "Processing..." : "Bulk Update"}
        </button>

        <button
          className="red"
          onClick={handleBulkDelete}
          disabled={loading}
        >
          {loading ? "Processing..." : "Bulk Delete"}
        </button>

      </div>

      {/* =========================
          RESULTS
      ========================= */}
      {results.length > 0 && (

        <div className="results-box">

          {results.map((p) => (

            <div key={p.id} className="product-row">

              <input
                type="checkbox"
                checked={selectedProducts.some((sp) => sp.id === p.id)}
                onChange={() => toggleSelect(p)}
              />

              {/* ✅ IMAGE FIX */}
              <img
                src={
                  p?.image_url?.startsWith("http")
                    ? p.image_url
                    : p?.image_url
                    ? `http://127.0.0.1:8000/${p.image_url.replace(/^\/+/, "")}`
                    : "https://via.placeholder.com/50"
                }
                alt={p.name}
                style={{
                  width: 50,
                  height: 50,
                  marginRight: 10,
                  objectFit: "cover",
                }}
              />

              <div style={{ flex: 1 }}>

                <strong>{p.name}</strong>

                <div style={{ fontSize: "12px", color: "gray" }}>
                  Status: {p.sync_status || "Not Synced"}
                </div>

                <div style={{ fontSize: "12px", color: "gray" }}>
                  Last Sync: {p.last_synced_at || "--"}
                </div>

              </div>

            </div>

          ))}

        </div>
      )}

    </div>
  );
};

export default PlatformSync;