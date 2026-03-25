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

  // ================= PLATFORM SELECT HANDLER =================
  const handlePlatformChange = (e) => {
    const value = e.target.value;

    setPlatforms((prev) =>
      prev.includes(value)
        ? prev.filter((p) => p !== value)
        : [...prev, value]
    );
  };

  // ================= SEARCH PRODUCTS =================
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
    const exists = selectedProducts.find(p => p.id === product.id);

    if (exists) {
      setSelectedProducts(selectedProducts.filter(p => p.id !== product.id));
    } else {
      setSelectedProducts([...selectedProducts, product]);
    }
  };

  // ================= PUSH SINGLE =================
  const handlePush = async () => {
    try {
      if (!platforms.includes("shopify")) {
        alert("Select Shopify platform");
        return;
      }

      if (selectedProducts.length === 0) {
        alert("Select at least one product");
        return;
      }

      setLoading(true);

      for (let p of selectedProducts) {
        await API.post(
          `/shopify/push/${p.id}`,
          {},
          {
            headers: { Authorization: `Bearer ${token}` }
          }
        );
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
      if (!platforms.includes("shopify")) {
        alert("Select Shopify platform");
        return;
      }

      if (selectedProducts.length === 0) {
        alert("Select at least one product");
        return;
      }

      setLoading(true);

      const product_ids = selectedProducts.map(p => p.id);

      await API.post(
        "/shopify/push-multiple",
        { product_ids },
        {
          headers: { Authorization: `Bearer ${token}` }
        }
      );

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
    if (!selectedProducts || selectedProducts.length === 0) {
      alert("Select at least one product");
      return;
    }

    setLoading(true);

    const productIds = selectedProducts.map(p => p.id);

    const payload = {
      product_ids: productIds
    };

    await API.put("/shopify/update", payload, {
      headers: { Authorization: `Bearer ${token}` }
    });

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
    if (selectedProducts.length === 0) {
      alert("Select at least one product");
      return;
    }

    setLoading(true);

    const ids = selectedProducts.map(p => Number(p.id));

    const res = await API.post("/products/bulk-delete", { ids });

    const { deleted, failed } = res.data;

    if (failed && failed.length > 0) {
      alert(`⚠️ Some products failed (${failed.length})`);
    } else {
      alert("✅ Products deleted successfully");
    }

    setResults(prev => prev.filter(p => !deleted.includes(p.id)));
    setSelectedProducts([]);

  } catch (err) {
    console.error(err);
    alert("❌ Bulk delete failed");
  } finally {
    setLoading(false);
  }
};
  return (
    <div className="platform-sync-container">

      <h2>Platform Sync</h2>

      {/* ================= PLATFORM SELECT ================= */}
      <div className="mb-3">
        <label>
          <input
            type="checkbox"
            value="shopify"
            checked={platforms.includes("shopify")}
            onChange={handlePlatformChange}
          />
          Shopify
        </label>

        <br />

        <label>
          <input
            type="checkbox"
            value="amazon"
            checked={platforms.includes("amazon")}
            onChange={handlePlatformChange}
          />
          Amazon
        </label>

        <br />

        <label>
          <input
            type="checkbox"
            value="facebook"
            checked={platforms.includes("facebook")}
            onChange={handlePlatformChange}
          />
          Facebook
        </label>

        <br />

        <label>
          <input
            type="checkbox"
            value="lazada"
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
          placeholder="Search product..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <button onClick={handleSearch}>Search</button>
      </div>

      {/* ================= RESULTS ================= */}
      {results.length > 0 && (
        <div className="results">
          {results.map((p) => (
            <div key={p.id} className="product-item">
              <input
                type="checkbox"
                onChange={() => toggleSelect(p)}
              />
              {p.name}
            </div>
          ))}
        </div>
      )}

      {/* ================= ACTIONS ================= */}
      {selectedProducts.length > 0 && (
        <div className="actions">
          <button onClick={handlePush} disabled={loading}>
            {loading ? "Pushing..." : "Push Selected"}
          </button>

          <button onClick={handleBulkPush} disabled={loading}>
            {loading ? "Processing..." : "Bulk Push"}
          </button>

          <button onClick={handleBulkUpdate} disabled={loading}>
            {loading ? "Updating..." : "Bulk Update"}
          </button>

          <button onClick={handleBulkDelete} disabled={loading}>
            {loading ? "Deleting..." : "Bulk Delete"}
          </button>
        </div>
      )}

    </div>
  );
};

export default PlatformSync;