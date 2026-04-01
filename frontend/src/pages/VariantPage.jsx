import React, { useState } from "react";
import API from "../api";

const VariantPage = ({ productId }) => {

  const [form, setForm] = useState({
    variant_name: "",
    variant_value: "",
    description: "",
    price: "",
    stock: "",              // ✅ FIX: added
    image: ""
  });

  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async () => {
    await API.post("/variants", {
      ...form,
      price: Number(form.price) || 0,   // ✅ FIX
      stock: Number(form.stock) || 0,   // ✅ FIX
      product_id: productId
    });

    alert("Variant Added Successfully");
  };

  return (
    <div className="variant-container">
      <h2>Add Variant</h2>

      <label>Variant Name</label>
      <input name="variant_name" placeholder="Size / Color" onChange={handleChange}/>

      <label>Variant Value</label>
      <input name="variant_value" placeholder="M / L / Red" onChange={handleChange}/>

      <label>Description</label>
      <input name="description" placeholder="Description" onChange={handleChange}/>

      <label>Price</label>
      <input name="price" type="number" placeholder="Price" onChange={handleChange}/>

      {/* ✅ FIX ADDED */}
      <label>Stock</label>
      <input name="stock" type="number" placeholder="Stock" onChange={handleChange}/>

      <label>Image URL</label>
      <input name="image" placeholder="Image URL" onChange={handleChange}/>

      <button onClick={handleSubmit}>Save Variant</button>
    </div>
  );
};

export default VariantPage;