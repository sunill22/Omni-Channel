import React, { useState, useEffect } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import API from "../api";

const AddProduct = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const token = localStorage.getItem("token");

  const editProduct = location.state?.editProduct;

  const [formData, setFormData] = useState({
    name: "",
    brand: "",
    category: "",
    price: "",
    stock: "",
    description: ""
  });

  const [image, setImage] = useState(null);
  const [createdProductId, setCreatedProductId] = useState(null);
  const [showVariantForm, setShowVariantForm] = useState(false);
  const [variants, setVariants] = useState([]);
  const [categories, setCategories] = useState([]);

  // ================= FETCH CATEGORIES =================
  const fetchCategories = async () => {
    try {
      const res = await API.get("/categories", {
        headers: { Authorization: `Bearer ${token}` }
      });
      setCategories(res.data);
    } catch (error) {
      console.error("Error fetching categories:", error);
    }
  };

  // ================= LOAD EDIT PRODUCT =================
  useEffect(() => {
    fetchCategories();

    if (editProduct) {
      setFormData({
        name: editProduct.name || "",
        brand: editProduct.brand || "",
        category: editProduct.category || "",
        price: editProduct.price || "",
        stock: editProduct.stock || "",
        description: editProduct.description || ""
      });

      setCreatedProductId(editProduct.id || null);
      setShowVariantForm(true);

      if (editProduct.variants) {
        setVariants(
          editProduct.variants.map((v) => ({
            id: v.id,
            variant_name: v.variant_name || "",
            variant_value: v.variant_value || "",
            price: v.price || 0,
            stock: v.stock || 0,
            image: null,
            old_image: v.image || null
          }))
        );
      }
    }
  }, [editProduct]);

  // ================= INPUT HANDLERS =================
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleFileChange = (e) => {
    setImage(e.target.files[0]);
  };

  // ================= VARIANT FUNCTIONS =================
  const addVariantRow = () => {
    setVariants((prev) => [
      ...prev,
      {
        variant_name: "",
        variant_value: "",
        price: "",
        stock: "",
        image: null
      }
    ]);
  };

  const updateVariant = (index, field, value) => {
    setVariants((prev) => {
      const updated = [...prev];
      updated[index] = { ...updated[index], [field]: value };
      return updated;
    });
  };

  const removeVariant = (index) => {
    setVariants((prev) => prev.filter((_, i) => i !== index));
  };

  // ================= CREATE / UPDATE PRODUCT =================
  const handleSubmitProduct = async (e) => {
    e.preventDefault();

    const data = new FormData();
    data.append("name", formData.name || "");
    data.append("brand", formData.brand || "");
    data.append("category", formData.category || "");
    data.append("price", Number(formData.price) || 0);
    data.append("stock", Number(formData.stock) || 0);
    data.append("description", formData.description || "");

    if (image) data.append("image", image);

    try {
      let response;

      if (editProduct) {
        response = await API.put(`/products/${createdProductId}`, data, {
          headers: {
            Authorization: `Bearer ${token}`,
            "Content-Type": "multipart/form-data"
          }
        });
        alert("✅ Product updated successfully!");
      } else {
        response = await API.post("/products", data, {
          headers: {
            Authorization: `Bearer ${token}`,
            "Content-Type": "multipart/form-data"
          }
        });
        alert("✅ Product created successfully!");
      }

      setCreatedProductId(response.data.id);
      setShowVariantForm(true);

    } catch (err) {
      console.error(err.response || err);
      alert("❌ Error saving product.");
    }
  };

  // ================= VARIANT SUBMIT =================
  const handleSubmitVariants = async () => {
    try {
      if (!createdProductId) {
        alert("❌ Product ID missing");
        return;
      }

      const newVariants = variants.filter(v => !v.id);
      const existingVariants = variants.filter(v => v.id);

      for (let variant of newVariants) {
        const formData = new FormData();

        formData.append("variant_name", variant.variant_name || "");
        formData.append("variant_value", variant.variant_value || "");
        formData.append("price", Number(variant.price) || 0);
        formData.append("stock", Number(variant.stock) || 0);

        if (variant.image) formData.append("image", variant.image);

        await API.post(`/products/${createdProductId}/variants`, formData, {
          headers: {
            Authorization: `Bearer ${token}`,
            "Content-Type": "multipart/form-data"
          }
        });
      }

      if (existingVariants.length > 0) {
        await API.put(
          `/products/${createdProductId}/full-update`,
          {
            variants: existingVariants.map(v => ({
              id: v.id,
              price: Number(v.price) || 0,
              stock: Number(v.stock) || 0
            }))
          },
          {
            headers: {
              Authorization: `Bearer ${token}`,
              "Content-Type": "application/json"
            }
          }
        );
      }

      alert("✅ Variants saved successfully!");
      navigate("/products");

    } catch (err) {
      console.error(err.response || err);
      alert("❌ Error saving variants.");
    }
  };

  // ================= UI =================
  return (
    <div className="container mt-5" style={{ maxWidth: "900px" }}>
      <h2>{editProduct ? "Edit Product" : "Add Product"}</h2>

      {!showVariantForm && (
        <form onSubmit={handleSubmitProduct} className="card p-4">

          <label>Name</label>
          <input name="name" value={formData.name} onChange={handleChange} className="form-control mb-2" required />

          <label>Brand</label>
          <input name="brand" value={formData.brand} onChange={handleChange} className="form-control mb-2" />

          <label>Category</label>
          <select name="category" value={formData.category} onChange={handleChange} className="form-control mb-2">
            <option value="">Select Category</option>
            {categories.map(cat => (
              <option key={cat.id} value={cat.name}>{cat.name}</option>
            ))}
          </select>

          {/* ✅ SHOW ONLY IN EDIT MODE */}
          {editProduct && (
            <>
              <label>Price</label>
              <input type="number" name="price" value={formData.price} onChange={handleChange} className="form-control mb-2" required />

              <label>Stock</label>
              <input type="number" name="stock" value={formData.stock} onChange={handleChange} className="form-control mb-2" required />
            </>
          )}

          <label>Description</label>
          <textarea name="description" value={formData.description} onChange={handleChange} className="form-control mb-2" />

          <label>Product Image</label>
          <input type="file" onChange={handleFileChange} className="form-control mb-2" />

          <button className="btn btn-success">
            {editProduct ? "Update Product" : "Create Product"}
          </button>
        </form>
      )}

      {showVariantForm && (
        <div className="card p-4 mt-4">

          <button onClick={addVariantRow} className="btn btn-primary mb-3">+ Add Variant</button>

          {variants.map((v, i) => (
            <div key={i} className="border p-2 mb-2">

              <label>Variant Name</label>
              <input value={v.variant_name} onChange={(e)=>updateVariant(i,"variant_name",e.target.value)} className="form-control mb-1" />

              <label>Variant Value</label>
              <input value={v.variant_value} onChange={(e)=>updateVariant(i,"variant_value",e.target.value)} className="form-control mb-1" />

              <label>Price</label>
              <input value={v.price} onChange={(e)=>updateVariant(i,"price",e.target.value)} className="form-control mb-1" type="number" />

              <label>Stock</label>
              <input value={v.stock} onChange={(e)=>updateVariant(i,"stock",e.target.value)} className="form-control mb-1" type="number" />

              <label>Image</label>
              <input type="file" onChange={(e)=>updateVariant(i,"image",e.target.files[0])} />

              {v.old_image && !v.image && <img src={v.old_image} height="50" alt="" />}

              <button onClick={()=>removeVariant(i)} className="btn btn-danger btn-sm mt-2">Remove</button>
            </div>
          ))}

          {variants.length > 0 && (
            <button onClick={handleSubmitVariants} className="btn btn-success">
              Save Variants
            </button>
          )}

        </div>
      )}
    </div>
  );
};

export default AddProduct;